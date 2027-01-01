"""pytest generator 的基础测试。

这里不验证生成代码能真实请求接口，只验证生成器能产出包含关键信息的字符串。
"""

from api_test_gen.generator.pytest_generator import generate_pytest_case
from api_test_gen.models import EndpointSpec


def test_generate_pytest_case_contains_endpoint_name_and_url() -> None:
    # generator 依赖 EndpointSpec，而不是直接依赖原始 JSON 输入。
    spec = EndpointSpec(
        name="create_user",
        method="POST",
        url="https://api.example.com/users",
        expected_status=201,
    )

    content = generate_pytest_case(spec)

    assert isinstance(content, str)
    assert "test_create_user" in content
    assert "https://api.example.com/users" in content
    assert "response.status_code == 201" in content
    assert "API_TEST_GEN_RUN" in content
