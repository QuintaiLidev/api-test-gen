"""生成断言建议文档。

断言建议和测试代码分开生成，是为了让测试设计思路显式沉淀下来。
这对学习复盘和面试讲解都比只生成代码更有价值。
"""

from api_test_gen.models import EndpointSpec


def generate_assertion_doc(spec: EndpointSpec) -> str:
    """根据 EndpointSpec 生成断言建议 Markdown 文档。"""
    return f"""# {spec.name} Assertion Suggestions

## HTTP Checks

- Verify HTTP status code, for example `200` for a successful request.
- Verify the response is not a server error.
- Verify response time if the project has a basic performance threshold.

## Content-Type And JSON Structure

- Verify `Content-Type` is `application/json` when the endpoint returns JSON.
- Verify the response body can be parsed as JSON.
- Verify top-level fields exist, such as `code`, `message`, and `data`.

## Business Response Checks

- Verify business `code` matches the success or failure contract.
- Verify `message` is clear and matches the expected scenario.
- Verify `data` exists for successful responses when the API contract requires it.
- Verify key field types, for example string, number, boolean, list, or object.

## Request And Response Consistency

- Verify request fields are reflected correctly in response fields when applicable.
- For `{spec.method} {spec.path}`, check whether submitted fields such as name, email,
  or id match the returned data.

## Database Consistency Suggestions

- If the API writes data, verify the database record exists after the request.
- Verify important fields are stored consistently with the request body.
- Keep real database connections outside this generated template in V0.1.
"""
