"""生成接口测试点文档。

测试点文档帮助把“为什么测这些场景”写清楚。
V0.1 先给出基础分类，后续再根据业务规则细化。
"""

from api_test_gen.models import EndpointSpec


def generate_test_points_doc(spec: EndpointSpec) -> str:
    """根据 EndpointSpec 生成测试点 Markdown 文档。"""
    return f"""# {spec.name} Test Points

## Normal Scenario

- Valid request succeeds for `{spec.method} {spec.path}`.
- Response contains expected status code, business code, message, and data.
- Key response fields match request fields when applicable.

## Parameter Validation

- Missing required fields.
- Empty string, empty object, or empty list values.
- Wrong parameter types, such as string instead of number.
- Boundary values, such as minimum length, maximum length, zero, negative number,
  or very large number.
- Invalid format, such as invalid email, phone number, date, or id.

## Authentication And Permission

- Missing Authorization header.
- Expired or invalid token.
- Token belongs to a user without permission.
- User can only access allowed resources.

## Idempotency And Duplicate Submission

- Duplicate submit with the same request body.
- Retry after timeout or network error.
- For create/update APIs, verify whether repeated calls create duplicate data.

## Follow-Up Query And Data Consistency

- Query the created or updated data after the request.
- Verify response data is consistent with database fields.
- Verify important fields are persisted correctly.

## Contract Info

- Method: `{spec.method}`
- URL: `{spec.url}`
"""
