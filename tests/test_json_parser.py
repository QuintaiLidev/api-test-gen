"""JSON parser 的基础单元测试。

这些测试验证 V0.1 的第一步：JSON 输入能稳定转换成 EndpointSpec。
"""

from pathlib import Path

from api_test_gen.models import EndpointSpec
from api_test_gen.parser.json_parser import parse_json_file


def test_parse_json_file_returns_endpoint_spec() -> None:
    # 使用项目内置示例，验证 parser 能读文件并提取关键接口信息。
    spec = parse_json_file(Path("examples/create_user.json"))

    assert isinstance(spec, EndpointSpec)
    assert spec.name == "create_user"
    assert spec.method == "POST"
    assert spec.url == "https://api.example.com/users"
    assert spec.path == "/users"
    assert spec.auth_type == "bearer"
