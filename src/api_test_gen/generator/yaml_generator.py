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
        "case_name": spec.name,
        "description": f"Generated data-driven test case for {spec.method} {spec.path}",
        "method": spec.method,
        "url": spec.url,
        "headers": spec.headers,
        "params": spec.params,
        "json": spec.json_body if spec.has_json_body or spec.json_body else None,
        "expected": {
            "status_code": spec.expected_status,
            "content_type": spec.expected_content_type,
            "business_code": "TODO: fill response code, for example 0 or SUCCESS",
            "message": "TODO: fill expected message or message keyword",
            "data_fields": "TODO: list required response data fields",
            "db_check": "TODO: describe database consistency checks if needed",
        },
    }
    if spec.has_expected_json:
        payload["expected"]["json"] = spec.expected_json
    return yaml.safe_dump(payload, sort_keys=False, allow_unicode=True)
