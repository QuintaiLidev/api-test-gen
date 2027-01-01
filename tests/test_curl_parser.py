"""Verify V0.2 cURL input is parsed, never executed."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from api_test_gen.generator.assertion_generator import generate_assertion_doc
from api_test_gen.models import EndpointSpec
from api_test_gen.orchestrator import generate_from_curl, generate_from_json
from api_test_gen.parser.curl_parser import parse_curl

ROOT = Path(__file__).resolve().parents[1]


def test_multiline_curl_and_json_reuse_identical_assets(tmp_path):
    curl = r"""curl --request POST 'http://127.0.0.1:1/users?tag=x&tag=y' \
      -H 'Content-Type: application/json' \
      -H 'Authorization: Bearer ${token}' \
      --data-raw '{"name":"O\u0027Neil","age":21}'"""
    spec = parse_curl(curl, name="create_user", expected_status=201)
    assert spec.method == "POST"
    assert spec.url.endswith("?tag=x&tag=y")
    assert spec.auth_type == "bearer"
    assert spec.json_body == {"name": "O'Neil", "age": 21}
    assert spec.has_json_body
    data = {"name": spec.name, "method": spec.method, "url": spec.url,
            "headers": spec.headers, "json": spec.json_body, "expected": {"status_code": 201}}
    path = tmp_path / "endpoint.json"
    path.write_text(json.dumps(data))
    curl_paths = generate_from_curl(curl, tmp_path / "curl",
                                    name="create_user", expected_status=201)
    json_paths = generate_from_json(path, tmp_path / "json")
    assert len(curl_paths) == len(json_paths) == 5
    for left, right in zip(curl_paths, json_paths, strict=True):
        assert Path(left).read_bytes() == Path(right).read_bytes()


def test_method_inference_json_flag_and_empty_json_body():
    spec = parse_curl("curl --json '{}' 'http://127.0.0.1:1/users'", name="a")
    assert spec.method == "POST" and spec.has_json_body and spec.json_body == {}
    assert spec.headers == {"Content-Type": "application/json", "Accept": "application/json"}
    assert spec.expected_status is None
    plain = parse_curl("curl 'http://127.0.0.1:1/users'", name="b")
    assert plain.method == "GET" and not plain.has_json_body


@pytest.mark.parametrize("command", [
    "curl https://example.invalid -L",
    "curl https://example.invalid --insecure",
    "curl https://example.invalid --data-binary @file",
    "curl https://example.invalid --data foo=x",
    "curl https://example.invalid --data-raw '{}'",
    "curl https://example.invalid --json []",
    "curl https://example.invalid --json '{bad json}'",
    "curl https://example.invalid --json '{}' --json '{}'",
    "curl https://example.invalid --header 'X-Test:a' --header 'x-test:b'",
    "curl https://example.invalid https://example.invalid",
    "curl https://example.invalid ; echo no",
    "curl 'https://example.invalid/$(echo bad)'",
    "curl https://example.invalid -u 'user:pass'",
    "curl https://example.invalid -H 'Authorization: Bearer synthetic-not-placeholder'",
    "curl https://example.invalid -H 'Cookie: foo=synthetic-not-placeholder'",
    "curl https://example.invalid -H",
    "curl 'https://example.invalid",
    "wget https://example.invalid",
])
def test_unsupported_inputs_fail_before_any_generation(command, tmp_path):
    root = tmp_path / "out"
    with pytest.raises(ValueError):
        generate_from_curl(command, root, name="safe_name")
    assert not root.exists()


def test_cli_curl_file_and_mutually_exclusive_inputs(tmp_path):
    p = tmp_path / "curl.txt"
    p.write_text("curl --request=GET --url='http://127.0.0.1:1/items?x=1&x=2'")
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    args = [sys.executable, "-m", "api_test_gen.cli", "generate"]
    out = tmp_path / "out"
    result = subprocess.run(args + ["--curl-file", str(p), "--name", "list_items",
                                     "--expected-status", "200", "--output", str(out)],
                            cwd=ROOT, env=env, text=True, capture_output=True, timeout=20,
                            check=False)
    assert result.returncode == 0, result.stderr
    assert len([x for x in (out / "list_items").rglob("*") if x.is_file()]) == 5
    y = yaml.safe_load((out / "list_items/data/list_items.yaml").read_text())
    assert y["expected"]["status_code"] == 200 and y["json"] is None
    reject = subprocess.run(args + ["--curl-file", str(p), "--curl", "curl http://127.0.0.1:1",
                                     "--name", "list_items", "--output", str(tmp_path / "other")],
                            cwd=ROOT, env=env, text=True, capture_output=True, timeout=20,
                            check=False)
    assert reject.returncode != 0 and not (tmp_path / "other").exists()


def test_response_shape_hints_derive_types_and_pointer_paths():
    model = EndpointSpec(name="shape", method="GET", url="http://127.0.0.1:1",
                         expected_status=200, has_expected_json=True,
                         expected_json={"a/b~c": [True, 1, None, "word", 1.5]})
    doc = generate_assertion_doc(model)
    assert '"/a~1b~0c/0": boolean' in doc
    assert '"/a~1b~0c/1": integer' in doc
    assert '"/a~1b~0c/2": null' in doc
    assert '"/a~1b~0c/3": string' in doc
    assert '"/a~1b~0c/4": number' in doc
