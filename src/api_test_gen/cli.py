"""api-test-gen 的命令行入口。

CLI（命令行工具）只负责接收用户输入并调用下层模块。
解析、生成、写文件逻辑应留在 parser、generator、utils 中，方便测试和复用。
"""

from pathlib import Path

import typer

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


def main() -> None:
    """启动 Typer 应用。"""
    app()


if __name__ == "__main__":
    main()
