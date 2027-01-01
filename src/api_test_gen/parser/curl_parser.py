"""Restricted POSIX cURL importer: tokenization only, never shell execution."""

import json
import re
import shlex
from urllib.parse import urlsplit

from api_test_gen.models import EndpointSpec
from api_test_gen.parser.json_parser import _detect_auth_type

_VALUE_OPTIONS = {
    "-X", "--request", "-H", "--header", "-d", "--data", "--data-raw",
    "--data-binary", "--json", "--url",
}
_CREDENTIAL_HEADERS = {
    "authorization", "proxy-authorization", "cookie", "x-api-key", "x-auth-token", "token",
}
_HEADER_NAME = re.compile(r"[!#$%&'*+.^_\x60|~0-9A-Za-z-]+")


def _join_lines(command: str) -> str:
    """POSIX backslash-newline is removed outside single quotes."""
    result: list[str] = []
    quote = None
    i = 0
    while i < len(command):
        char = command[i]
        if char == "\\" and quote != "'":
            tail = command[i + 1:]
            if tail.startswith("\r\n") or tail.startswith("\n"):
                i += 3 if tail.startswith("\r\n") else 2
                continue
            if i + 1 < len(command):
                result.extend(command[i:i + 2])
                i += 2
                continue
        if char in {"'", '"'}:
            if quote is None:
                quote = char
            elif quote == char:
                quote = None
        result.append(char)
        i += 1
    return "".join(result)


def parse_curl(
    command: str,
    *,
    name: str,
    expected_status: int | None = None,
    expected_content_type: str | None = None,
) -> EndpointSpec:
    """Parse an offline, deliberately small cURL subset into EndpointSpec.

    Only absolute HTTP(S), one request, JSON object body, explicit headers.
    No file loads, shell expansions, redirects, proxy, auth options or
    unsupported flags. A declared response expectation never comes from cURL.
    """
    if "$(" in command or "`" in command:
        raise ValueError("shell substitution is not supported; provide literal input")
    try:
        tokens = shlex.split(_join_lines(command), posix=True)
    except ValueError:
        raise ValueError("invalid POSIX cURL quoting") from None
    if not tokens or tokens[0] not in {"curl", "curl.exe"}:
        raise ValueError("input must be one cURL command")
    url = None
    method = None
    data = None
    json_option = False
    headers: dict[str, str] = {}
    normalized: dict[str, str] = {}
    i = 1
    while i < len(tokens):
        token = tokens[i]
        i += 1
        if token in {"-s", "-S", "-sS", "--silent", "--show-error"}:
            continue
        opt, separator, inline = token.partition("=")
        if opt in _VALUE_OPTIONS and (not separator or opt.startswith("--")):
            if separator:
                value = inline
            elif i < len(tokens):
                value = tokens[i]
                i += 1
            else:
                raise ValueError("missing cURL option argument")
            if opt in {"-X", "--request"}:
                if method is not None:
                    raise ValueError("multiple request methods are not supported")
                method = value
            elif opt in {"-H", "--header"}:
                key, colon, field = value.partition(":")
                key, field = key.strip(), field.strip()
                lower = key.lower()
                if not colon or not _HEADER_NAME.fullmatch(key) or not field:
                    raise ValueError("invalid or empty cURL header")
                if lower in normalized:
                    raise ValueError("duplicate cURL headers are not supported")
                # 避免把真实凭据复制到公开/可复用资产中。这里只识别常见头部；
                # 用户仍需脱敏 query/body/custom headers。
                if lower in _CREDENTIAL_HEADERS and not re.fullmatch(
                    r"(?:[A-Za-z]+ )?\$\{[A-Za-z_][A-Za-z0-9_]*\}", field
                ):
                    raise ValueError("replace credential header value with a ${placeholder}")
                headers[key] = field
                normalized[lower] = field
            elif opt == "--url":
                if url is not None:
                    raise ValueError("multiple URLs are not supported")
                url = value
            else:
                if data is not None or value.startswith("@"):
                    raise ValueError("multiple data arguments and @file inputs are unsupported")
                data = value
                json_option = opt == "--json"
        elif token.startswith("-"):
            raise ValueError("unsupported cURL option; use JSON input for other features")
        elif url is None and token.startswith(("https://", "http://")):
            url = token
        else:
            raise ValueError("only one literal URL and supported cURL options are allowed")
    if url is None:
        raise ValueError("cURL URL is required")
    body: dict[str, object] = {}
    if json_option:
        if "content-type" not in normalized:
            headers["Content-Type"] = normalized["content-type"] = "application/json"
        if "accept" not in normalized:
            headers["Accept"] = normalized["accept"] = "application/json"
    if data is not None:
        content_type = normalized.get("content-type", "").partition(";")[0].strip().lower()
        if not (content_type == "application/json" or content_type.endswith("+json")):
            raise ValueError("JSON body requires explicit JSON Content-Type or --json")
        try:
            body = json.loads(data)
        except ValueError:
            raise ValueError("cURL data must be a JSON object") from None
        if not isinstance(body, dict):
            raise ValueError("cURL data must be a JSON object")
    parts = urlsplit(url)
    return EndpointSpec(
        name=name, method=method or ("POST" if data is not None else "GET"), url=url,
        base_url=f"{parts.scheme}://{parts.netloc}", path=parts.path or "/",
        headers=headers, json_body=body, has_json_body=data is not None,
        content_type=normalized.get("content-type", ""), auth_type=_detect_auth_type(normalized),
        expected_status=expected_status, expected_content_type=expected_content_type,
    )
