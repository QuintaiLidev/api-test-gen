"""orchestrator 生成闭环测试。

这里验证 V0.1 的第一条完整链路：
JSON 输入 -> EndpointSpec -> generator -> file_writer -> 本地文件。
测试使用 tmp_path，避免污染真实 output 目录。
"""

from pathlib import Path

from api_test_gen.orchestrator import generate_from_json


def test_generate_from_json_writes_expected_files(tmp_path: Path) -> None:
    input_path = Path("examples/create_user.json")

    generated_files = generate_from_json(input_path, tmp_path)

    assert len(generated_files) == 5

    generated_paths = [Path(file_path) for file_path in generated_files]
    for file_path in generated_paths:
        assert file_path.exists()

    endpoint_dir = tmp_path / "create_user"
    pytest_file = endpoint_dir / "tests" / "test_create_user.py"
    yaml_file = endpoint_dir / "data" / "create_user.yaml"
    sql_file = endpoint_dir / "sql" / "create_user_check.sql"
    assertion_doc = endpoint_dir / "docs" / "create_user_assertions.md"
    test_points_doc = endpoint_dir / "docs" / "create_user_test_points.md"

    # 核心内容只验证最小契约，避免测试过早绑定复杂模板细节。
    assert "create_user" in pytest_file.read_text(encoding="utf-8")
    assert "https://api.example.com/users" in pytest_file.read_text(encoding="utf-8")

    yaml_content = yaml_file.read_text(encoding="utf-8")
    assert "method: POST" in yaml_content
    assert "url: https://api.example.com/users" in yaml_content

    sql_content = sql_file.read_text(encoding="utf-8")
    assert "SELECT" in sql_content
    assert "table_name" in sql_content

    assertion_content = assertion_doc.read_text(encoding="utf-8")
    assert "Content-Type" in assertion_content
    assert "Database Consistency" in assertion_content

    test_points_content = test_points_doc.read_text(encoding="utf-8")
    assert "Missing Authorization" in test_points_content
    assert "Duplicate submit" in test_points_content
