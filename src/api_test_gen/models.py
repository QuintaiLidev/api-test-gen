"""共享接口模型；在生成文件之前统一验证输入契约。"""

import json
import re
from dataclasses import dataclass, field
from urllib.parse import urlsplit

_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_CREDENTIAL_HEADERS = {
    "authorization", "proxy-authorization", "cookie", "x-api-key", "x-auth-token", "token",
}
_CREDENTIAL_PLACEHOLDER = re.compile(r"(?:[A-Za-z]+ )?\$\{[A-Za-z_][A-Za-z0-9_]*\}")
_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}


@dataclass(slots=True)
class EndpointSpec:
    """统一接口描述模型，未明确提供响应契约时不推测预期结果。"""

    name: str
    method: str
    url: str
    base_url: str = ""
    path: str = ""
    headers: dict[str, str] = field(default_factory=dict)
    params: dict[str, object] = field(default_factory=dict)
    json_body: dict[str, object] = field(default_factory=dict)
    content_type: str = ""
    auth_type: str = ""
    has_json_body: bool = False
    expected_status: int | None = None
    expected_content_type: str | None = None
    expected_json: object = None
    has_expected_json: bool = False

    def __post_init__(self) -> None:
        # name 同时参与目录和 Python 函数名，先拒绝不安全的值。
        if not isinstance(self.name, str) or _NAME.fullmatch(self.name) is None:
            raise ValueError("name must be an ASCII identifier (letters, digits, underscore)")
        if not isinstance(self.method, str) or self.method.upper() not in _METHODS:
            raise ValueError("method must be a supported HTTP method")
        self.method = self.method.upper()
        if not isinstance(self.url, str) or any(ord(ch) < 32 for ch in self.url):
            raise ValueError("url must be a nonempty absolute HTTP(S) URL")
        parts = urlsplit(self.url)
        if (
            parts.scheme not in {"http", "https"}
            or not parts.hostname
            or parts.username is not None
            or parts.password is not None
            or parts.fragment
        ):
            raise ValueError("url must be absolute HTTP(S), without credentials or fragment")
        # Access the parsed port to reject malformed port numbers, if supplied.
        _ = parts.port
        for label, value in (("headers", self.headers), ("params", self.params),
                             ("json", self.json_body)):
            if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
                raise ValueError(f"{label} must be an object with string keys")
        if not all(isinstance(value, str) for value in self.headers.values()):
            raise ValueError("header values must be strings")
        # Both parsers share the same explicit credential-placeholder boundary.
        for key, value in self.headers.items():
            if (key.strip().lower() in _CREDENTIAL_HEADERS
                    and not _CREDENTIAL_PLACEHOLDER.fullmatch(value)):
                raise ValueError("replace credential header value with a ${placeholder}")
        if self.expected_status is not None and (
            type(self.expected_status) is not int or not 100 <= self.expected_status <= 599
        ):
            raise ValueError("expected.status_code must be an integer from 100 to 599")
        if self.expected_content_type is not None:
            if (
                not isinstance(self.expected_content_type, str)
                or not re.fullmatch(r"[A-Za-z0-9!#$&^_.+*-]+/[A-Za-z0-9!#$&^_.+*-]+",
                                    self.expected_content_type)
            ):
                raise ValueError("expected.content_type must be a media type without parameters")
            self.expected_content_type = self.expected_content_type.lower()
        if self.expected_content_type is not None or self.has_expected_json:
            if self.expected_status is None:
                raise ValueError("response content expectations require expected.status_code")
        # 禁止 NaN 等非 JSON 值进入生成代码，确保跨资产可重放。
        for value in (self.params, self.json_body, self.expected_json):
            json.dumps(value, allow_nan=False)
