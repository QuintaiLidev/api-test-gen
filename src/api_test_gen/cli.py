"""api-test-gen 的命令行入口。

CLI（命令行工具）只负责接收用户输入并调用下层模块。
解析、生成、写文件逻辑应留在 parser、generator、utils 中，方便测试和复用。
"""

from pathlib import Path
from typing import Annotated

import typer

from api_test_gen.orchestrator import generate_from_curl, generate_from_json
from api_test_gen.parser.json_parser import parse_json_file

app = typer.Typer(help="Generate API test assistant assets from endpoint descriptions.")


@app.command()
def inspect(input_file: Path) -> None:
    """解析一个 JSON 接口文件，并打印 EndpointSpec。

    这个命令用于 V0.1 阶段的学习和调试：先确认 parser 能工作，
    再继续实现完整的本地文件生成流程。
    """
    spec = parse_json_file(input_file)
    typer.echo(spec)


@app.command()
def generate(
    input_path: Annotated[
        Path | None,
        typer.Option("--input", "-i", exists=True, dir_okay=False, readable=True,
                     help="JSON endpoint description file."),
    ] = None,
    output_dir: Annotated[
        Path,
        typer.Option("--output", "-o", file_okay=False, help="Output root directory."),
    ] = Path("output"),
    curl: Annotated[str | None, typer.Option("--curl", help="Literal POSIX cURL command.")] = None,
    curl_file: Annotated[
        Path | None, typer.Option("--curl-file", exists=True, dir_okay=False, readable=True)
    ] = None,
    name: Annotated[str | None, typer.Option("--name", help="Required for cURL input.")] = None,
    expected_status: Annotated[int | None, typer.Option("--expected-status")] = None,
    expected_content_type: Annotated[str | None, typer.Option("--expected-content-type")] = None,
) -> None:
    """生成本地测试资产；仅解析输入，不发送 API 请求。"""
    if sum(x is not None for x in (input_path, curl, curl_file)) != 1:
        raise typer.BadParameter("provide exactly one of --input, --curl or --curl-file")
    try:
        if input_path is not None:
            if any(x is not None for x in (name, expected_status, expected_content_type)):
                raise ValueError("declare name and expected values in the JSON input")
            generated = generate_from_json(input_path, output_dir)
        else:
            if name is None:
                raise ValueError("--name is required for cURL input")
            command = curl if curl is not None else curl_file.read_text(encoding="utf-8")
            generated = generate_from_curl(
                command, output_dir, name=name, expected_status=expected_status,
                expected_content_type=expected_content_type,
            )
    except (ValueError, KeyError, TypeError) as exc:
        # Invalid input does not generate files. Do not echo the original cURL text.
        raise typer.BadParameter(str(exc)) from None
    for path in generated:
        typer.echo(path)


def main() -> None:
    """启动 Typer 应用。"""
    app()


if __name__ == "__main__":
    main()
