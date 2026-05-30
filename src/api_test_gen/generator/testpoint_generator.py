"""生成接口测试点文档。

测试点文档帮助把“为什么测这些场景”写清楚。
V0.1 先给出基础分类，后续再根据业务规则细化。
"""

from api_test_gen.models import EndpointSpec


def generate_test_points_doc(spec: EndpointSpec) -> str:
    """根据 EndpointSpec 生成测试点 Markdown 文档。"""
    return f"""# {spec.name} Test Points

## Functional

- Verify valid request succeeds.
- Verify required fields are validated.
- Verify invalid data returns a clear error.

## Contract

- Method: `{spec.method}`
- URL: `{spec.url}`

## Security

- TODO: Add authorization and permission test points.
"""
