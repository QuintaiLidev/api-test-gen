"""生成可执行的 pytest HTTP 契约测试；默认不发网络请求。"""

from api_test_gen.models import EndpointSpec


def generate_pytest_case(spec: EndpointSpec) -> str:
    """生成安全的 Python 字面量，不从 URL 拼接 Python 代码。"""
    assertions = [
        f"    assert response.status_code == {spec.expected_status}",
    ]
    if spec.expected_content_type is not None:
        assertions += [
            '    media_type = response.headers.get("Content-Type", "").partition(";")[0]',
            f"    assert media_type.strip().lower() == {spec.expected_content_type!r}",
        ]
    if spec.has_expected_json:
        # JSON 序列化比较保留类型差异：True 和 1 在 Python == 中相等，
        # 但在 JSON 契约中不是同一种值。
        assertions += [
            "    response_body = response.json()",
            f"    expected_body = {spec.expected_json!r}",
            "    assert json.dumps(response_body, sort_keys=True, allow_nan=False) == (",
            "        json.dumps(expected_body, sort_keys=True, allow_nan=False)",
            "    )",
        ]
    import_json = "import json\n" if spec.has_expected_json else ""
    assertion_code = "\n".join(assertions) if spec.expected_status is not None else (
        "    pytest.fail('Missing explicit expected.status_code; fill the endpoint contract.')"
    )
    # 缺少 status 或未开启执行的模板不会意外调用真实环境。
    request_code = ""
    request_import = "import requests\n" if spec.expected_status is not None else ""
    if spec.expected_status is not None:
        request_code = f'''
    headers = {spec.headers!r}
    params = {spec.params!r}
    json_body = {(spec.json_body if spec.has_json_body or spec.json_body else None)!r}
    if "${{" in repr((headers, params, json_body, {spec.url!r})):
        pytest.fail("Unresolved placeholder; edit the test input before running.")
    transport = os.environ.get("API_TEST_GEN_TRANSPORT", "standalone")
    if transport == "standalone":
        send = requests.request
    elif transport == "framework":
        send = request.getfixturevalue("api_test_gen_request")
    else:
        pytest.fail("Unknown API_TEST_GEN_TRANSPORT.")
    response = send(
        method={spec.method!r},
        url={spec.url!r},
        headers=headers,
        params=params,
        json=json_body,
        timeout=10,
        allow_redirects=False,
    )
'''
    return f'''"""Generated pytest scaffold for {spec.name}.

只验证输入中明确声明的 HTTP 响应契约；不代表业务或落库验证。
只能在有权限的测试环境显式启用 API_TEST_GEN_RUN=1。
"""
{import_json}import os

import pytest
{request_import}

def test_{spec.name}(request):
    if os.environ.get("API_TEST_GEN_RUN") != "1":
        pytest.skip("Set API_TEST_GEN_RUN=1 only for an authorized test endpoint.")
{request_code}
{assertion_code}

    # TODO: 补充未声明的业务断言、业务副作用、数据库一致性校验。
'''
