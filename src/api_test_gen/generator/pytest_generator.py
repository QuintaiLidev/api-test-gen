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
    return f'''"""Generated pytest scaffold for {spec.name}.

这个文件是生成出来的起步模板，不会替你完成业务断言。
建议把 requests 调用逐步替换成项目内统一的 APIClient 和 pytest fixture。
"""

import requests


def test_{spec.name}():
    # 请求模板：先保留最直观的 requests 写法，方便学习者理解接口请求组成。
    response = requests.request(
        method="{spec.method}",
        url="{spec.url}",
        headers={spec.headers!r},
        params={spec.params!r},
        json={spec.json_body!r},
        timeout=10,
    )

    # 基础断言：先确认接口没有服务端异常，再逐步补充更严格的业务断言。
    assert response.status_code == 200

    # TODO: 如果响应是 JSON，建议打开下面的结构并按实际接口调整。
    # response_body = response.json()
    # assert response_body["code"] == 0
    # assert "message" in response_body
    # assert "data" in response_body
    # assert isinstance(response_body["data"], dict)

    # TODO: 补充请求字段与响应字段的一致性校验，例如 name/email 是否一致。
    # TODO: 如果接口会落库，请在单独的数据库校验层补充数据一致性断言。
'''
