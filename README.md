# API Test Assistant Generator

API Test Assistant Generator（项目命令名：`api-test-gen`）是一个面向接口自动化测试学习和求职展示的本地工具项目。

它的目标不是直接替代成熟测试平台，而是把一个接口描述转换成一组可继续开发的测试资产，让测试工程师更快搭建接口自动化用例骨架。

## 项目定位

这是一个本地 CLI（Command Line Interface，命令行工具）MVP（Minimum Viable Product，最小可行产品）。

V0.1 只关注一条主流程：

```text
JSON 接口描述 -> Parser 解析器 -> EndpointSpec 统一接口描述模型 -> Generator 生成器 -> File Writer 文件写入器 -> 本地输出文件
```

这里的核心思想是：先把不同来源的接口信息统一成 `EndpointSpec`，再由不同生成器负责输出 pytest、YAML、SQL 和 Markdown 内容。这样后续即使新增 curl、OpenAPI 等输入方式，也不需要重写所有生成逻辑。

## 解决的问题

接口自动化项目经常需要重复创建这些内容：

- pytest 测试文件
- YAML 测试数据
- 基础断言说明
- SQL 校验占位
- 接口测试点文档

手工创建这些文件容易格式不一致，也会消耗学习者大量精力。这个项目希望把重复的起步工作自动化，让学习重点回到接口建模、测试设计和工程结构上。

## V0.1 MVP 范围

当前版本只做本地最小闭环：

- 读取 JSON 接口描述文件
- 解析为 `EndpointSpec`（统一接口描述模型）
- 提供基础 Generator（生成器）函数
- 为后续输出到 `output/` 目录准备 File Writer（文件写入器）
- 编写基础单元测试

## 当前不做什么

V0.1 暂不实现：

- Web 页面
- SaaS 平台
- 登录注册
- 支付
- 权限系统
- 真实接口请求执行
- 真实数据库连接
- AI 接入
- Swagger / OpenAPI 全量解析
- Postman Collection 导入
- curl parser 优先实现
- GraphQL / WebSocket / gRPC

这些功能可以作为长期方向，但不属于当前 MVP。

## 技术栈与依赖说明

- Python：项目主语言，适合编写测试工具和命令行工具。
- Typer：用于构建 CLI（命令行工具），让命令参数和帮助信息更清晰。
- Jinja2：用于未来渲染代码和文档模板，当前先保留依赖与架构位置。
- PyYAML：用于生成 YAML 用例数据。
- requests：用于生成 pytest 示例中常见的 HTTP 请求代码。
- dataclasses：用于定义轻量数据模型，例如 `EndpointSpec`。
- pytest：用于单元测试，验证 parser、model、generator 的行为。
- ruff：用于代码检查和格式规范，帮助保持项目专业度。

## 项目结构

```text
api-test-gen/
  AGENTS.md
  README.md
  docs/
    00_product_vision.md
    02_mvp_scope.md
    03_acceptance_criteria.md
  examples/
    create_user.json
    create_user_example.md
  src/
    api_test_gen/
      cli.py
      models.py
      parser/
        json_parser.py
      generator/
        pytest_generator.py
        yaml_generator.py
        assertion_generator.py
        sql_generator.py
        testpoint_generator.py
      utils/
        file_writer.py
  tests/
    test_json_parser.py
    test_models.py
    test_pytest_generator.py
    test_yaml_generator.py
  output/
    .gitkeep
  requirements.txt
  requirements-dev.txt
  pyproject.toml
```

## 示例输入

示例文件：[examples/create_user.json](examples/create_user.json)

```json
{
  "name": "create_user",
  "method": "POST",
  "url": "https://api.example.com/users",
  "headers": {
    "Authorization": "Bearer ${token}",
    "Content-Type": "application/json"
  },
  "params": {},
  "json": {
    "name": "Tom",
    "age": 18,
    "email": "tom@example.com"
  }
}
```

字段说明见：[examples/create_user_example.md](examples/create_user_example.md)

## 预期输出

后续完整生成流程会以接口名为目录，输出类似结构：

```text
output/create_user/
  tests/test_create_user.py
  data/create_user.yaml
  sql/create_user_check.sql
  docs/create_user_assertions.md
  docs/create_user_test_points.md
```

当前版本已准备 generator 函数和 file writer，完整串联流程会作为下一步实现。

## 本地运行方式

```bash
python -m venv .venv
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

检查 JSON 解析效果：

```bash
python -m api_test_gen.cli inspect examples/create_user.json
```

如果没有安装为包，可以临时设置 `PYTHONPATH=src` 后运行。

## 单元测试运行方式

```bash
pytest
```

代码检查：

```bash
ruff check .
```

## 后续规划

建议下一步仍然保持 V0.1 范围，优先完成：

1. 增加 generation service，把 parser、generator、file writer 串成完整本地生成流程。
2. 增加 CLI 命令，例如 `api-test-gen generate examples/create_user.json`。
3. 让 `output/create_user/` 真实生成目标文件。
4. 再补充对应单元测试。

curl parser、OpenAPI、AI 建议等功能应等 V0.1 闭环稳定后再考虑。
