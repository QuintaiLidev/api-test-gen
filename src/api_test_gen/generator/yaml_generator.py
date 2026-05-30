"""生成 YAML 测试数据内容。

YAML 适合承载接口测试数据和预期结果。
将 YAML 生成逻辑独立出来，可以避免 pytest 代码模板和测试数据模板互相耦合。
"""

import yaml

from api_test_gen.models import EndpointSpec


def generate_yaml_case(spec: EndpointSpec) -> str:
    """根据 EndpointSpec 生成 YAML 用例数据字符串。

    输入是统一接口描述模型，输出是可写入 `.yaml` 文件的文本内容。
    V0.1 先生成基础字段和 TODO 预期结果，后续再补业务断言规则。
    """
    payload = {
        "name": spec.name,
        "method": spec.method,
        "url": spec.url,
        "headers": spec.headers,
        "params": spec.params,
        "json": spec.json_body,
        "expected": {
            "status_code": 200,
            "TODO": "Add business assertions for response fields.",
        },
    }
    return yaml.safe_dump(payload, sort_keys=False, allow_unicode=True)
