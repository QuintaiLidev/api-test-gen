# API Test Assistant Generator

[![CI](https://github.com/QuintaiLidev/api-test-gen/actions/workflows/ci.yml/badge.svg)](https://github.com/QuintaiLidev/api-test-gen/actions/workflows/ci.yml)

中文名：API 测试辅助生成器  
项目名：`api-test-gen`

API Test Assistant Generator 是一个本地 CLI（Command Line Interface，命令行工具），可以根据 JSON 接口描述生成 pytest + requests 测试模板、YAML 用例数据、SQL 校验占位、断言建议文档和测试点建议文档。

当前此候选版本以 V0.1 MVP 为基础，按 V0.2 路线新增精简 cURL 输入与显式响应 JSON 契约；尚不代表远程发布。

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

## 产品边界：暂不做

以下内容不属于当前版本：

- 完整 cURL/Shell 兼容（只实现明确的安全子集）
- Web 页面
- AI 接入
- 数据库真实连接
- Swagger / OpenAPI
- Postman Collection
- SaaS
- 登录注册
- 团队管理

完整 cURL 解析、OpenAPI、AI 辅助是后续规划，不在当前候选版本中。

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
python -m pip install -e .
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
  },
  "expected": {
    "status_code": 201,
    "content_type": "application/json"
  }
}
```

这是 mock 示例，只用于学习和演示；201 是示例中声明的预期值，不是远端接口实测结果。
不要在示例中放真实公司接口、真实 token、真实账号密码或真实客户数据。

### 显式响应契约（生成器 P1）

- `expected.status_code`：100–599 的整数，根据接口契约明确填写，不再默认假设 200。
- `expected.content_type`：可选的媒体类型，例如 `application/json`；忽略响应头参数（如 charset）。
- `expected.json`：可选的**完整 JSON 值**，字段顺序无关、数据类型严格匹配；与部分字段抽样断言不同。
- 不填写 `expected.status_code` 时仍生成五个资产，但不产生可误判为通过的默认网络测试。
- 生成 pytest 默认跳过；只在明确拥有测试权限的环境，将 `API_TEST_GEN_RUN=1` 后执行。
  缺少预期状态或有未解析的 `${token}` 占位符时，启用运行会直接失败，不发网络请求。
  示例 URL 为虚构地址，不能直接执行。重定向不会自动跟随，测试原始响应。

生成器本身不会联网，不运行生成的 pytest。CLI 拒绝不安全的文件名、非法 HTTP 方法及含身份凭据的 URL。
本地验证通过临时 synthetic loopback 服务，不调用任何第三方真实 API。这里只验证明确声明的 HTTP/响应契约；
业务副作用、鉴权权限矩阵、数据落库与部署状态仍需独立设计、测试。

字段说明见：[examples/create_user_example.md](examples/create_user_example.md)

### V0.2：从 cURL 生成（限定子集）

```bash
api-test-gen generate --curl 'curl -X POST "https://api.example.com/users" -H "Content-Type: application/json" --data-raw "{\"name\":\"Tom\"}"' --name create_user --expected-status 201 --output output/
```

也可把一段原始 POSIX cURL 命令保存为 UTF-8 文本，再使用
`api-test-gen generate --curl-file examples/create_user_curl.txt --name create_user --expected-status 201 --output output/`。

- 输入三选一：`--input`、`--curl`、`--curl-file`；cURL 必须指定合法的 `--name`。
- 支持单个 HTTP(S) URL（保留 query）、GET/POST 等标准方法、headers、单个 JSON object body；
  默认空请求为 GET，存在 body 为 POST；`-X/--request` 可覆盖，`--json` 补 JSON 头，支持 POSIX 引号及反斜杠续行。
- 不执行 cURL 或 shell、不展开变量、不读取 `@file`、不支持任意 cURL 选项。重复 header、多个 URL、重定向、代理、不安全 TLS 开关、多次 data、表单等直接拒绝，避免静默改变语义。复杂输入改用 JSON。
- 常见凭据头必须先换成 `${token}`、`Bearer ${token}` 等占位符。不自动替换环境变量；query/body/custom headers 仍由用户脱敏，禁止放入真实业务数据。
- cURL 只描述请求，不能推出预期状态；`--expected-status` 必须是明确给出的契约值（未指定时生成不执行的模板）。
- 两个 Parser 都统一转成 EndpointSpec，复用同一个 Generator、File Writer。等价 JSON/cURL 生成的 5 份文件应逐字节一致。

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

- `tests/test_create_user.py`：pytest + requests 测试模板，包含请求结构、显式 HTTP 契约和业务断言 TODO。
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

- 当前候选：V0.2 基础 cURL/响应契约（本地）
- 当前状态：JSON 和限定 cURL 共用生成闭环
- 测试：以本地实际执行结果和 CI 为准，不在 README 固定数量。
- 最近生成目标：`examples/create_user.json -> output/create_user/`

## 后续规划

以下是后续可能方向，不是当前已完成能力：

- 扩展 cURL 支持范围（需用实际样本驱动）
- 对动态响应生成可配置字段断言（目前显式完整 JSON 值和类型建议）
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

### 与 Server API Automation Engineering 联动

生成器仍然默认输出独立 pytest 脚本。将生成的 test_*.py 放在
Server API Automation Engineering 的 tests/ 下，即可使用框架 pytest 报告。
若要使用框架的 APIClient 请求与安全日志，请显式设置
`API_TEST_GEN_RUN=1 API_TEST_GEN_TRANSPORT=framework`；
框架提供 `api_test_gen_request` fixture。没有 fixture 时测试失败，
不会静默退回 requests。生成阶段不发送请求；执行只用于授权的测试环境。

安全边界：JSON 与 cURL 的常见凭据请求头均必须使用占位符；
query/body/custom headers 仍须人工脱敏。生成的 Python 文件和 pytest 失败报告
可能包含测试输入或响应内容，不应写入真实凭据或对外公开敏感报告。
