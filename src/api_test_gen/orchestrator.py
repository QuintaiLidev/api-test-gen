"""V0.1 本地生成流程编排器。

orchestrator 负责把 parser、generator 和 file_writer 串起来。
它不直接写复杂模板，也不解析 JSON 细节；这样每一层职责都保持清楚，
后续新增输入格式或生成内容时，不需要推翻当前结构。
"""

from pathlib import Path

from api_test_gen.generator.assertion_generator import generate_assertion_doc
from api_test_gen.generator.pytest_generator import generate_pytest_case
from api_test_gen.generator.sql_generator import generate_sql_placeholder
from api_test_gen.generator.testpoint_generator import generate_test_points_doc
from api_test_gen.generator.yaml_generator import generate_yaml_case
from api_test_gen.models import EndpointSpec
from api_test_gen.parser.curl_parser import parse_curl
from api_test_gen.parser.json_parser import parse_json_file
from api_test_gen.utils.file_writer import write_text_file


def generate_from_json(input_path: str | Path, output_dir: str | Path) -> list[str]:
    """从 JSON 接口描述生成 V0.1 的本地测试资产。

    输入是 JSON 文件路径和输出根目录。
    输出是本次真实写入的 5 个文件路径列表，便于 CLI 展示和测试断言。
    """
    return generate_from_spec(parse_json_file(input_path), output_dir)


def generate_from_curl(
    command: str, output_dir: str | Path, *, name: str,
    expected_status: int | None = None,
    expected_content_type: str | None = None,
) -> list[str]:
    """cURL 入口复用同一生成层，不创建第二套输出逻辑。"""
    spec = parse_curl(command, name=name, expected_status=expected_status,
                      expected_content_type=expected_content_type)
    return generate_from_spec(spec, output_dir)


def generate_from_spec(spec: EndpointSpec, output_dir: str | Path) -> list[str]:
    """Transform one validated model into five local assets."""
    endpoint_dir = Path(output_dir) / spec.name

    files_to_write = [
        (endpoint_dir / "tests" / f"test_{spec.name}.py", generate_pytest_case(spec)),
        (endpoint_dir / "data" / f"{spec.name}.yaml", generate_yaml_case(spec)),
        (endpoint_dir / "sql" / f"{spec.name}_check.sql", generate_sql_placeholder(spec)),
        (endpoint_dir / "docs" / f"{spec.name}_assertions.md", generate_assertion_doc(spec)),
        (endpoint_dir / "docs" / f"{spec.name}_test_points.md", generate_test_points_doc(spec)),
    ]

    # 预先检查全部目标；拒绝现有符号链接把输出引导到根目录外。
    root = Path(output_dir).resolve()
    for file_path, _ in files_to_write:
        if not file_path.resolve().is_relative_to(root):
            raise ValueError("generated output must stay inside output directory")
    written_paths: list[str] = []
    for file_path, content in files_to_write:
        # 生成内容和写文件分开，方便单独测试 generator，也方便未来替换 writer。
        written_paths.append(str(write_text_file(file_path, content)))

    return written_paths
