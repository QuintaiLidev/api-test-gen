"""生成 pytest 测试用例内容。

每一种输出类型单独放一个 generator，便于后续替换模板或扩展规则。
V0.1 先返回字符串，不直接写文件，写文件交给 File Writer。
"""

from api_test_gen.models import EndpointSpec


def generate_pytest_case(spec: EndpointSpec) -> str:
    """根据 EndpointSpec 生成 pytest 用例骨架字符串。

    输入是统一接口描述模型，输出是可写入 `.py` 文件的文本内容。
    这里保留 TODO，是为了提醒后续接入 fixture、断言和业务校验。
    """
    return f'''"""Generated pytest scaffold for {spec.name}."""

import requests


def test_{spec.name}():
    # TODO: 后续替换为项目内的 APIClient、fixture 和业务断言。
    response = requests.request(
        method="{spec.method}",
        url="{spec.url}",
        headers={spec.headers!r},
        params={spec.params!r},
        json={spec.json_body!r},
        timeout=10,
    )

    assert response.status_code < 500
'''
