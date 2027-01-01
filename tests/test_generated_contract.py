"""验收 CLI 产物，而非只检查模板字符串；网络仅使用临时 loopback 服务。"""

import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

from api_test_gen.orchestrator import generate_from_json
from api_test_gen.parser.json_parser import parse_json_file

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def endpoint():
    requests_seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            requests_seen.append(("POST", self.path, self.rfile.read(
                int(self.headers.get("Content-Length", 0)))))
            self.send_response(201)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(b'{"created":true,"id":73}')

        def do_GET(self):
            requests_seen.append(("GET", self.path, self.headers.get("Content-Length")))
            self.send_response(302)
            self.send_header("Location", "/should-not-follow")
            self.end_headers()

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", requests_seen
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def _write_spec(tmp, url, expected, /, **more):
    tmp.mkdir(parents=True, exist_ok=True)
    data = {"name": "create_user", "method": "POST", "url": url, "json": {"name": "fixture"}}
    if expected is not None:
        data["expected"] = expected
    data.update(more)
    p = tmp / "endpoint.json"
    p.write_text(json.dumps(data, ensure_ascii=False))
    return p


def _cli_generate(path, destination):
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    result = subprocess.run(
        [sys.executable, "-m", "api_test_gen.cli", "generate", "--input", str(path),
         "--output", str(destination)],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=20, check=False,
    )
    assert result.returncode == 0, result.stderr
    generated = destination / "create_user/tests/test_create_user.py"
    compile(generated.read_text(), str(generated), "exec")
    return generated


def _run_generated(generated, enable=True):
    env = dict(os.environ)
    env["API_TEST_GEN_RUN"] = "1" if enable else "0"
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:html", str(generated)],
        cwd=generated.parent, env=env, capture_output=True, text=True, timeout=20, check=False,
    )


@pytest.mark.parametrize("contract,exit_code", [
    ({"status_code": 201, "content_type": "application/json",
      "json": {"id": 73, "created": True}}, 0),
    ({"status_code": 200}, 1),
    ({"status_code": 201, "content_type": "text/plain"}, 1),
    ({"status_code": 201, "json": {"id": 73, "created": 1}}, 1),
])
def test_actual_generated_contract(tmp_path, endpoint, contract, exit_code):
    url, seen = endpoint
    spec = _write_spec(tmp_path, url + "/users", contract)
    target = _cli_generate(spec, tmp_path / "out")
    result = _run_generated(target)
    assert result.returncode == exit_code, result.stdout + result.stderr
    assert len(seen) == 1
    assert json.loads(seen[0][2]) == {"name": "fixture"}
    expected = yaml.safe_load(
        (tmp_path / "out/create_user/data/create_user.yaml").read_text()
    )["expected"]
    for key, value in contract.items():
        assert expected[key] == value


def test_no_default_run_and_missing_expectation_fails_closed(tmp_path, endpoint):
    url, seen = endpoint
    path = _write_spec(tmp_path, url + "/users", None)
    target = _cli_generate(path, tmp_path / "out")
    result = _run_generated(target, enable=False)
    assert result.returncode == 0 and "1 skipped" in result.stdout
    result = _run_generated(target)
    assert result.returncode == 1 and "Missing explicit expected.status_code" in result.stdout
    assert seen == []
    expected = yaml.safe_load(
        (tmp_path / "out/create_user/data/create_user.yaml").read_text()
    )["expected"]
    assert expected["status_code"] is None


def test_unresolved_placeholders_fail_without_request(tmp_path, endpoint):
    url, seen = endpoint
    spec = _write_spec(tmp_path, url + "/users", {"status_code": 201},
                       headers={"Authorization": "Bearer ${token}"})
    result = _run_generated(_cli_generate(spec, tmp_path / "out"))
    assert result.returncode == 1 and "Unresolved placeholder" in result.stdout
    assert seen == []


def test_redirect_checked_at_original_endpoint(tmp_path, endpoint):
    url, seen = endpoint
    path = _write_spec(tmp_path, url + '/a"b', {"status_code": 302}, method="GET")
    # A GET description that has no json field does not introduce a request body.
    payload = json.loads(path.read_text())
    payload.pop("json")
    path.write_text(json.dumps(payload))
    result = _run_generated(_cli_generate(path, tmp_path / "out"))
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(seen) == 1 and seen[0][1].startswith("/a")
    assert seen[0][2] is None


@pytest.mark.parametrize("extra", [
    {"name": "../escape"}, {"name": "x\nprint(1)"}, {"method": "POST\n"},
    {"url": "file:///tmp/test"}, {"url": "http://u:p@localhost/x"},
    {"expected": {"status_code": True}}, {"expected": {"status_code": 600}},
    {"expected": {"status_code": "200"}}, {"expected": {"json": None}},
    {"expected": {"status": 201}},
])
def test_invalid_input_never_writes_assets(tmp_path, extra):
    path = _write_spec(tmp_path, "http://127.0.0.1:1/users", {"status_code": 201}, **extra)
    output = tmp_path / "out"
    with pytest.raises(ValueError):
        generate_from_json(path, output)
    assert not output.exists()


def test_existing_symlink_does_not_redirect_output(tmp_path):
    path = _write_spec(tmp_path, "http://127.0.0.1:1/users", {"status_code": 201})
    escaped = tmp_path / "outside"
    escaped.mkdir()
    output = tmp_path / "out"
    (output / "create_user").mkdir(parents=True)
    (output / "create_user/tests").symlink_to(escaped, target_is_directory=True)
    with pytest.raises(ValueError, match="inside"):
        generate_from_json(path, output)
    assert list(escaped.iterdir()) == []


def test_explicit_json_null_is_not_omission(tmp_path):
    spec = parse_json_file(_write_spec(
        tmp_path, "http://127.0.0.1:1/users", {"status_code": 201, "json": None}
    ))
    assert spec.has_expected_json and spec.expected_json is None


@pytest.mark.parametrize("expected_status,exit_code", [(201, 0), (200, 1)])
def test_curl_generated_pytest_hits_loopback(tmp_path, endpoint, expected_status, exit_code):
    url, seen = endpoint
    command = f"""curl --json '{{"name":"curl-fixture"}}' '{url}/users'"""
    out = tmp_path / "out"
    result = subprocess.run(
        [sys.executable, "-m", "api_test_gen.cli", "generate",
         "--curl", command, "--name", "create_user",
         "--expected-status", str(expected_status), "--output", str(out)],
        cwd=ROOT, env=dict(os.environ, PYTHONPATH=str(ROOT / "src")),
        text=True, capture_output=True, timeout=20, check=False,
    )
    assert result.returncode == 0, result.stderr
    generated = out / "create_user/tests/test_create_user.py"
    assert seen == []  # generator itself never sends the request
    result = _run_generated(generated)
    assert result.returncode == exit_code, result.stdout + result.stderr
    assert len(seen) == 1 and json.loads(seen[0][2]) == {"name": "curl-fixture"}


@pytest.mark.parametrize("transport", ["framework", "unknown"])
def test_explicit_transport_never_silently_falls_back(tmp_path, endpoint, monkeypatch, transport):
    url, seen = endpoint
    monkeypatch.setenv("API_TEST_GEN_TRANSPORT", transport)
    spec = _write_spec(tmp_path, url + "/users", {"status_code": 201})
    result = _run_generated(_cli_generate(spec, tmp_path / "out"))
    assert result.returncode == 1, result.stdout
    assert seen == []


@pytest.mark.parametrize("header", ["Authorization", "cOoKiE", "X-API-Key",
                                     "proxy-authorization", "x-auth-token", "token"])
def test_json_rejects_literal_common_credentials(tmp_path, endpoint, header):
    url, seen = endpoint
    path = _write_spec(tmp_path, url + "/users", {"status_code": 201},
                       headers={header: "synthetic-not-placeholder"})
    with pytest.raises(ValueError, match="credential header"):
        generate_from_json(path, tmp_path / "out")
    assert not (tmp_path / "out").exists()
    assert seen == []
