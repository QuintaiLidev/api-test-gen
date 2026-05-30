# create_user.json 示例说明

[create_user.json](create_user.json) 是 V0.1 使用的 mock 接口描述示例。

JSON 标准不支持注释，所以字段说明单独放在这个 Markdown 文档中。

## 字段说明

- `name`：接口名称，用于生成文件名、测试函数名和输出目录名。例如 `create_user`。
- `method`：HTTP 请求方法，例如 `GET`、`POST`、`PUT`、`DELETE`。
- `url`：完整接口地址，包含协议、域名和路径。例如 `https://api.example.com/users`。
- `headers`：请求头，常用于传递认证信息、内容类型等。
- `params`：query 参数，也就是 URL 问号后面的参数。
- `json`：JSON 请求体，通常用于 `POST`、`PUT` 等需要提交数据的接口。

## 数据安全提醒

这里的内容全部是 mock 示例，只用于学习和项目演示。

不要在示例文件中放入：

- 真实公司接口地址
- 真实 token
- 真实账号密码
- 真实客户数据
- 任何生产环境敏感信息
