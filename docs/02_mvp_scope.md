# V0.1 MVP 范围

## V0.1 做什么

V0.1 只做本地生成流程，不做在线平台。

主流程是：

1. 读取一个本地 JSON 接口描述文件。
2. 通过 Parser（解析器）转换成 `EndpointSpec`（统一接口描述模型）。
3. 通过 Generator（生成器）生成 pytest、YAML、SQL、Markdown 等文本内容。
4. 通过 File Writer（文件写入器）写入本地输出目录。

这样设计的原因是：输入、模型、生成、写文件四个步骤分开后，每个模块都更容易测试，也更容易在面试中解释清楚。

## V0.1 不做什么

V0.1 不包含：

- SaaS 平台
- 登录注册
- 支付
- 团队管理
- 权限系统
- 复杂 Web 页面
- 在线接口调试平台
- 完整测试报告平台
- 真实数据库连接
- AI API 接入
- Swagger / OpenAPI 全量解析
- Postman Collection 导入
- 文件上传接口专项处理
- GraphQL
- WebSocket
- gRPC

这些功能不是没价值，而是会让第一版失去焦点。当前目标是先完成本地 CLI MVP 闭环。

## P0 功能

P0 是 V0.1 必须先完成的能力：

- JSON 接口描述输入
- `EndpointSpec` dataclass
- 最小 JSON parser
- 基础 generator 函数骨架
- 产品文档
- 基础 pytest 单元测试

## P1 功能

P1 是 V0.1 稳定后再考虑的能力：

- curl 输入解析
- 更完整的模板渲染
- 更多 CLI 参数
- 更智能的断言建议规则

P1 不应抢在 P0 前面实现，否则项目容易变成“到处都开始了，但没有一个闭环完成”。

## 输入范围

当前输入只支持本地 JSON 文件，字段包括：

- `name`：接口名称
- `method`：请求方法
- `url`：完整接口地址
- `headers`：请求头
- `params`：query 参数
- `json`：JSON 请求体

## 输出范围

目标输出是本地测试资产，包括：

- pytest 测试文件
- YAML 测试数据文件
- SQL 校验占位文件
- 断言建议 Markdown 文档
- 测试点 Markdown 文档

V0.1 当前阶段可以先让 generator 返回字符串，再逐步串联 file writer。

## 判断 V0.1 成功的标准

V0.1 成功意味着：

- `examples/create_user.json` 可以解析成 `EndpointSpec`。
- generator 函数可以返回可读字符串。
- 基础 pytest 测试可以通过。
- 项目结构清晰，后续扩展不需要推翻重来。
- README 和 docs 能帮助自己复盘，也能让面试官快速理解项目价值。
