# API Test Assistant Generator

[![CI](https://github.com/QuintaiLidev/api-test-gen/actions/workflows/ci.yml/badge.svg)](https://github.com/QuintaiLidev/api-test-gen/actions/workflows/ci.yml)

中文名：API 测试辅助生成器  
项目名：`api-test-gen`

API Test Assistant Generator 是一个本地 CLI（Command Line Interface，命令行工具），可以根据 JSON 接口描述生成 pytest + requests 测试模板、YAML 用例数据、SQL 校验占位、断言建议文档和测试点建议文档。

当前版本是 V0.1 MVP（Minimum Viable Product，最小可行产品），目标是先把“接口信息 -> 本地测试资产”的第一条生成闭环跑通。

## 为什么做这个项目

接口自动化测试从接口信息开始，通常要重复创建很多基础资产：

- pytest 测试文件
- YAML 用例数据
- SQL 数据校验占位
- 断言设计说明
- 测试点清单

这些内容不难，但重复、容易不一致，也会让测试工程师把时间花在搭架子上，而不是花在接口风险分析和测试设计上。

`api-test-gen` 想解决的是：把接口描述转换成结构化、可继续开发的测试资产。

它不是：

- API 调试工具
- 测试平台
- SaaS 服务
- 在线接口测试系统

第一版只做本地测试资产生成器。

## V0.1 已实现能力

- JSON 接口描述输入
- `EndpointSpec`：统一接口模型
- pytest + requests 测试模板生成
- YAML 用例数据生成
- SQL 校验占位生成
- 断言建议文档生成
- 测试点建议文档生成
- CLI `generate` 命令
- pytest 单元测试

当前主流程：

```text
JSON 接口描述
  -> Parser（解析器）
  -> EndpointSpec（统一接口模型）
  -> Generator（生成器）
  -> File Writer（文件写入器）
  -> output/ 本地文件
```

## V0.1 暂不做

以下内容不属于当前版本：

- curl parser
- Web 页面
- AI 接入
- 数据库真实连接
- Swagger / OpenAPI
- Postman Collection
- SaaS
- 登录注册
- 团队管理

其中 curl parser、OpenAPI、AI 辅助等可以作为后续规划，但当前没有实现。

## 技术栈

- Python：项目主语言，用于构建本地测试工具。
- Typer：用于构建 CLI（命令行工具），让命令参数和帮助信息更清晰。
- PyYAML：用于生成 YAML 用例数据。
- pytest：用于单元测试，验证 parser、generator 和生成闭环。
- ruff：用于代码检查和格式规范。
- dataclasses：用于定义轻量数据模型，例如 `EndpointSpec`。

Jinja2 当前依赖中保留为后续模板渲染方向，但 V0.1 生成逻辑还没有实际使用 Jinja2。

## 项目结构

```text
api-test-gen/
  docs/
  examples/
  output/
  src/
    api_test_gen/
      cli.py
      models.py
      orchestrator.py
      parser/
      generator/
      utils/
  tests/
  README.md
  pyproject.toml
  requirements.txt
  requirements-dev.txt
```

目录说明：

- `docs/`：产品愿景、MVP 范围、验收标准等学习复盘文档。
- `examples/`：示例输入文件，目前包含 `create_user.json`。
- `src/api_test_gen/`：核心 Python 包。
- `src/api_test_gen/parser/`：Parser（解析器），负责把原始输入转换成统一模型。
- `src/api_test_gen/generator/`：Generator（生成器），负责生成 pytest、YAML、SQL、Markdown 内容。
- `src/api_test_gen/utils/`：工具模块，目前包含 File Writer（文件写入器）。
- `tests/`：pytest 单元测试。
- `output/`：生成文件输出目录，除 `.gitkeep` 外默认不提交。

## Quick Start

Windows PowerShell 下运行：

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
python -m pytest
python -m api_test_gen.cli generate --input examples/create_user.json --output output/
```

如果已经安装过依赖，只需要激活虚拟环境后运行测试和生成命令。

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

这是 mock 示例，只用于学习和演示。不要在示例中放真实公司接口、真实 token、真实账号密码或真实客户数据。

字段说明见：[examples/create_user_example.md](examples/create_user_example.md)

## 生成结果

运行：

```powershell
python -m api_test_gen.cli generate --input examples/create_user.json --output output/
```

会生成：

```text
output/create_user/
  tests/test_create_user.py
  data/create_user.yaml
  sql/create_user_check.sql
  docs/create_user_assertions.md
  docs/create_user_test_points.md
```

文件作用：

- `tests/test_create_user.py`：pytest + requests 测试模板，包含请求结构和基础断言 TODO。
- `data/create_user.yaml`：YAML 用例数据，适合后续扩展为数据驱动测试。
- `sql/create_user_check.sql`：SQL 校验占位，提醒补充真实表名、字段和查询条件。
- `docs/create_user_assertions.md`：断言建议文档，覆盖 HTTP、JSON 结构、业务字段和数据一致性。
- `docs/create_user_test_points.md`：测试点建议文档，覆盖正常场景、参数校验、鉴权、幂等和落库一致性。

## 测试命令

```powershell
python -m compileall src tests
python -m pytest
```

当前测试覆盖：

- JSON parser
- `EndpointSpec` model
- pytest generator
- YAML generator
- V0.1 JSON 生成闭环 orchestrator

## 当前版本状态

- 当前版本：V0.1 MVP
- 当前状态：JSON 输入生成闭环已完成
- 当前测试：`5 passed`
- 最近生成目标：`examples/create_user.json -> output/create_user/`

## 后续规划

以下是后续可能方向，不是当前已完成能力：

- curl 输入解析
- 响应 JSON 示例解析
- 更丰富的断言生成
- OpenAPI / Swagger 解析
- 简单 Web 页面
- AI 辅助测试点生成
- GitHub Actions CI

后续扩展应继续遵守当前架构边界：先把输入转换成 `EndpointSpec`，再由 generator 生成不同资产。

## 求职展示价值

这个项目可以体现：

- Python 工具开发能力
- 接口自动化测试能力
- 测试资产生成思维
- pytest 工程化能力
- 测试点设计能力
- SQL 数据校验意识
- CLI 工具开发能力
- 产品边界意识

它不是为了展示“功能很多”，而是为了展示：能把一个真实测试工作中的重复问题，拆成清晰的模型、模块和本地可运行工具。
