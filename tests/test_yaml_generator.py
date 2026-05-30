"""YAML generator 的基础测试。

YAML 输出用于承载接口测试数据，因此至少要包含 method 和 url 等核心字段。
"""

from api_test_gen.generator.yaml_generator import generate_yaml_case
from api_test_gen.models import EndpointSpec


def test_generate_yaml_case_contains_method_and_url() -> None:
    # 这里只检查最小输出契约，避免 V0.1 测试过早绑定复杂模板细节。
    spec = EndpointSpec(
        name="create_user",
        method="POST",
        url="https://api.example.com/users",
    )

    content = generate_yaml_case(spec)

    assert isinstance(content, str)
    assert "case_name: create_user" in content
    assert "method: POST" in content
    assert "url: https://api.example.com/users" in content
    assert "expected:" in content
