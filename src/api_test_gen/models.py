"""接口生成流程中的共享数据模型。

这个模块只放“统一模型”，不放解析和生成逻辑。
这样 parser 和 generator 都可以围绕同一个稳定结构协作，降低模块之间的耦合。
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class EndpointSpec:
    """统一接口描述模型。

    不管用户输入来自 JSON、curl，还是未来的 Swagger/OpenAPI，
    最终都应先转换成 EndpointSpec。
    这样后面的生成器只依赖统一模型，不需要关心原始输入格式。
    """

    name: str
    method: str
    url: str
    base_url: str = ""
    path: str = ""
    headers: dict[str, str] = field(default_factory=dict)
    params: dict[str, object] = field(default_factory=dict)
    json_body: dict[str, object] = field(default_factory=dict)
    content_type: str = ""
    auth_type: str = ""

    def __post_init__(self) -> None:
        # HTTP method 统一转成大写，避免生成器里反复处理大小写差异。
        self.method = self.method.upper()
