# 验收标准

## CLI 验收标准

- 项目预留命令名 `api-test-gen`。
- CLI（命令行工具）只负责接收参数和调用流程。
- Parser、Generator、File Writer 的复杂逻辑不能塞进 CLI。

这样设计是为了让命令行入口保持薄而清晰，真正的业务逻辑可以被单独测试。

## 生成文件验收标准

对于接口名 `create_user`，目标输出结构是：

```text
output/create_user/
  tests/test_create_user.py
  data/create_user.yaml
  sql/create_user_check.sql
  docs/create_user_assertions.md
  docs/create_user_test_points.md
```

V0.1 脚手架阶段允许 generator 先返回字符串，完整写入流程作为下一步实现。

## 工程质量验收标准

- Parser（解析器）、Model（模型）、Generator（生成器）、Writer（写入器）、CLI（命令行入口）职责分离。
- Python 文件保持短小、可读。
- 未完成逻辑用 TODO 明确标注。
- 项目可以使用 ruff 做代码检查。
- 注释解释设计原因，不堆砌无意义说明。

## 单元测试验收标准

- JSON parser 测试验证 JSON 输入能变成 `EndpointSpec`。
- Model 测试验证 `EndpointSpec` 字段和基础规范化行为。
- Pytest generator 测试验证返回字符串，并包含接口名称或 URL。
- YAML generator 测试验证返回字符串，并包含 method、url 等关键信息。

这些测试不追求复杂，但要覆盖 V0.1 的核心学习链路。

## README 验收标准

- README 说明项目目标和产品定位。
- README 解释 V0.1 做什么、不做什么。
- README 展示项目结构和预期输出。
- README 包含依赖说明、本地运行方式和测试方式。
- README 适合放到 GitHub，也适合面试官快速浏览。

## 非验收项

以下内容不属于 V0.1 验收范围：

- 真实接口请求执行
- 真实数据库校验
- Web UI
- AI 接入
- 完整 OpenAPI / Postman / curl / GraphQL / WebSocket / gRPC 支持

明确非验收项可以避免范围失控，也是产品思维的一部分。
