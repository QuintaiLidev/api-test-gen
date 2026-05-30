"""EndpointSpec 模型测试。

模型测试关注统一接口描述本身的默认值和规范化行为。
"""

from api_test_gen.models import EndpointSpec


def test_endpoint_spec_normalizes_method() -> None:
    # method 统一大写，可以让后续 generator 不必重复处理输入差异。
    spec = EndpointSpec(
        name="get_user",
        method="get",
        url="https://api.example.com/users/1",
    )

    assert spec.name == "get_user"
    assert spec.method == "GET"
    assert spec.headers == {}
    assert spec.params == {}
    assert spec.json_body == {}
