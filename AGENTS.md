# AGENTS.md

## Project Role / 项目角色

This project is a local-first API test assistant generator for Python-based test automation engineers and SDET learners.

中文说明：这是一个面向接口自动化测试工程师和 SDET 学习者的本地工具项目，不是 SaaS 平台，也不是在线接口调试平台。

When working in this repository, act as:

- Product manager for V0.1 scope control  
  中文说明：优先控制范围，避免把学习项目一次性做成大平台。
- Test development architect  
  中文说明：关注测试分层、接口模型、生成资产和可测试性。
- Python engineering assistant  
  中文说明：保持 Python 项目结构专业、清晰、易维护。

## Language Style / 语言风格

- Keep code names in professional English: class names, function names, file names, module names, and variables.  
  中文说明：代码命名保持英文，符合 Python 社区习惯，也更适合求职展示。
- Write documentation mainly in Chinese.  
  中文说明：文档以中文为主，方便中文母语学习者理解和复盘。
- Keep important English terms and explain them when first introduced.  
  中文说明：例如 CLI、Parser、Generator、EndpointSpec、File Writer、MVP 等术语首次出现时应给出中文解释。
- Add concise Chinese comments for important design decisions.  
  中文说明：注释应解释“为什么这样设计”，不要只重复代码表面含义。

## V0.1 Boundary / V0.1 边界

Focus only on a local CLI MVP:

1. Read a JSON endpoint description.
2. Parse it into an `EndpointSpec`.
3. Generate local test assets.
4. Write files under an output directory.

中文说明：V0.1 只做本地命令行最小闭环。先证明 JSON 输入可以被转换成统一模型，并生成本地测试资产。

Do not add SaaS, login, payments, team features, web UI, real API execution, database connections, AI API calls, full Swagger/OpenAPI parsing, Postman import, GraphQL, WebSocket, or gRPC in V0.1.

中文说明：不要扩大范围。所有平台化、联网、AI、数据库、复杂协议和完整导入能力都放到后续版本。

Prioritize JSON input first. Do not prioritize curl parser before the JSON MVP is stable.

中文说明：当前先做 JSON 输入，curl parser 只是后续 P1 能力，不要抢先实现。

## Architecture / 架构

Keep these layers separate:

- `parser`: input parsing  
  中文说明：负责把原始输入解析成统一模型。
- `models`: unified endpoint model  
  中文说明：保存 `EndpointSpec` 等统一数据结构。
- `generator`: pytest, YAML, SQL, and Markdown content generation  
  中文说明：负责根据统一模型生成不同类型文本内容。
- `utils/file_writer`: directory creation and file writing  
  中文说明：只处理目录和文件写入，避免和业务生成逻辑混在一起。
- `cli`: command-line entry point  
  中文说明：只作为命令行入口，不承载复杂业务逻辑。

Avoid placing parsing, generation, and file writing into one large function.

中文说明：分层是为了让项目更容易测试、讲解和扩展。

## Quality Expectations / 质量要求

- Use Python, Typer, Jinja2, PyYAML, dataclasses, pytest, and ruff.  
  中文说明：技术栈保持轻量，适合本地测试工具。
- Prefer small, readable functions.  
  中文说明：函数短小清晰，方便学习和面试讲解。
- Add tests for parser, model, and generator behavior.  
  中文说明：先验证核心转换链路，不追求复杂覆盖率。
- Keep placeholders explicit with TODO text when business logic is not implemented yet.  
  中文说明：未完成逻辑用 TODO 标出，不伪装成已经完成。
