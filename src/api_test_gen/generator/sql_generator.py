"""生成 SQL 校验占位内容。

V0.1 不连接真实数据库，只生成占位文件。
这样可以体现接口自动化中“接口响应 + 数据落库校验”的意识，
同时避免过早引入数据库依赖。
"""

from api_test_gen.models import EndpointSpec


def generate_sql_placeholder(spec: EndpointSpec) -> str:
    """根据 EndpointSpec 生成 SQL 校验占位字符串。"""
    return f"""-- SQL validation placeholder for {spec.name}
-- TODO: Add database checks after the business data model is known.
-- Endpoint: {spec.method} {spec.path}
"""
