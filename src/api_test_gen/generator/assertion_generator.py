"""生成断言建议文档。

断言建议和测试代码分开生成，是为了让测试设计思路显式沉淀下来。
这对学习复盘和面试讲解都比只生成代码更有价值。
"""

from api_test_gen.models import EndpointSpec


def generate_assertion_doc(spec: EndpointSpec) -> str:
    """根据 EndpointSpec 生成断言建议 Markdown 文档。"""
    return f"""# {spec.name} Assertion Suggestions

## Basic Checks

- Verify HTTP status code.
- Verify response content type.
- Verify required response fields.

## Business Checks

- TODO: Add business-specific assertions for `{spec.method} {spec.path}`.
"""
