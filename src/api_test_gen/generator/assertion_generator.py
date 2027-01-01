"""生成断言建议文档。

断言建议和测试代码分开生成，是为了让测试设计思路显式沉淀下来。
这对学习复盘和面试讲解都比只生成代码更有价值。
"""

import json

from api_test_gen.models import EndpointSpec


def generate_assertion_doc(spec: EndpointSpec) -> str:
    """根据 EndpointSpec 生成断言建议 Markdown 文档。"""
    shape = _json_shape(spec.expected_json) if spec.has_expected_json else []
    shape_doc = (
        "\n".join(f"- {json.dumps(pointer, ensure_ascii=True)}: {kind}"
                   for pointer, kind in shape)
        if shape else "- No explicit response JSON was supplied."
    )
    return f"""# {spec.name} Assertion Suggestions

## HTTP Checks

- Declared status: `{spec.expected_status}` (null/None means not specified).
- Never infer a successful HTTP status; use the actual endpoint contract.
- Verify the response is not a server error.
- Verify response time if the project has a basic performance threshold.

## Content-Type And JSON Structure

- Verify `Content-Type` is `application/json` when the endpoint returns JSON.
- Verify the response body can be parsed as JSON.
- Verify top-level fields exist, such as `code`, `message`, and `data`.

## Declared Response JSON shape

Field paths use JSON Pointer (empty pointer denotes the root). Types are derived
from the declared value, not guessed from API names. The generated executable
test checks exact JSON when declared; these suggestions support later review.

{shape_doc}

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

def _json_shape(value: object, pointer: str = "") -> list[tuple[str, str]]:
    """Only describe the supplied structure; never infer domain constraints."""
    kind = (
        "null" if value is None else
        "boolean" if isinstance(value, bool) else
        "integer" if isinstance(value, int) else
        "number" if isinstance(value, float) else
        "string" if isinstance(value, str) else
        "object" if isinstance(value, dict) else
        "array"
    )
    rows = [(pointer, kind)]
    if isinstance(value, dict):
        for key, item in value.items():
            part = key.replace("~", "~0").replace("/", "~1")
            rows.extend(_json_shape(item, f"{pointer}/{part}"))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            rows.extend(_json_shape(item, f"{pointer}/{index}"))
    return rows
