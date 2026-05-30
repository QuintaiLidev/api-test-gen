"""JSON 接口描述文件解析器。

Parser（解析器）只负责把原始输入转换成 EndpointSpec。
它不生成测试文件，也不负责写磁盘；这样后续新增 curl parser 时，
也可以复用同一套 generator。
"""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

from api_test_gen.models import EndpointSpec


def parse_json_file(file_path: str | Path) -> EndpointSpec:
    """读取 JSON 文件并转换成 EndpointSpec。

    输入是本地 JSON 文件路径，输出是统一接口描述模型。
    V0.1 先支持最常见的 JSON 描述方式，避免过早引入复杂 parser。
    """
    path = Path(file_path)
    payload = json.loads(path.read_text(encoding="utf-8"))

    url = payload["url"]
    split_url = urlsplit(url)
    # 提前拆出 base_url 和 path，方便后续生成测试代码、文档和断言建议。
    base_url = f"{split_url.scheme}://{split_url.netloc}" if split_url.netloc else ""
    endpoint_path = split_url.path or "/"
    headers = payload.get("headers", {})

    return EndpointSpec(
        name=payload["name"],
        method=payload["method"],
        url=url,
        base_url=base_url,
        path=endpoint_path,
        headers=headers,
        params=payload.get("params", {}),
        json_body=payload.get("json", {}),
        content_type=headers.get("Content-Type", ""),
        auth_type=_detect_auth_type(headers),
    )


def _detect_auth_type(headers: dict[str, str]) -> str:
    """从请求头中做最小认证类型识别。

    这里不做完整认证系统，只为后续测试点建议保留一个简单信号。
    """
    authorization = headers.get("Authorization", "")
    if authorization.startswith("Bearer "):
        return "bearer"
    if authorization:
        return "custom"
    return "none"
