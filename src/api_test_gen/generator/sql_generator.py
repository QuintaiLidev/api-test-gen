"""生成 SQL 校验占位内容。

V0.1 不连接真实数据库，只生成占位文件。
这样可以体现接口自动化中“接口响应 + 数据落库校验”的意识，
同时避免过早引入数据库依赖。
"""

from api_test_gen.models import EndpointSpec


def generate_sql_placeholder(spec: EndpointSpec) -> str:
    """根据 EndpointSpec 生成 SQL 校验占位字符串。"""
    action_hint = _action_hint(spec.method)
    return f"""-- SQL validation placeholder for {spec.name}
-- Endpoint: {spec.method} {spec.path}
-- Purpose: {action_hint}
-- TODO: Replace table_name with the real table.
-- TODO: Replace id/user_id/email with real fields and query conditions.
-- TODO: Keep database connection and execution in your test framework, not in this SQL file.

SELECT
    id,
    created_at,
    updated_at
FROM table_name
WHERE id = :id;

-- POST: usually verify the new record was inserted correctly.
-- GET: usually verify response data matches existing database data.
-- PUT/PATCH: usually verify updated fields and updated_at changed as expected.
-- DELETE: usually verify soft-delete flag or record absence according to business rules.
"""


def _action_hint(method: str) -> str:
    """根据 HTTP method 给出最小 SQL 校验方向，不连接真实数据库。"""
    hints = {
        "POST": "verify inserted data and key fields are consistent",
        "GET": "verify response data is consistent with existing data",
        "PUT": "verify updated fields are persisted correctly",
        "PATCH": "verify partially updated fields are persisted correctly",
        "DELETE": "verify delete result, soft-delete flag, or record absence",
    }
    return hints.get(method.upper(), "verify database state is consistent with API behavior")
