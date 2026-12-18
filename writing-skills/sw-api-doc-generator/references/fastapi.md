# FastAPI 接口发现

> 变更说明：整理发现要点与证据边界。

仅当目标是 Python FastAPI 时读取。

## 路由

定位 `FastAPI`、`APIRouter`、`include_router`、前缀、tags、dependencies 与 mounted applications，读取 `get/post/put/patch/delete` 等装饰器并沿注册链合并路径。

## 请求与响应

读取函数签名以及 `Path`、`Query`、`Header`、`Cookie`、`Body`、`Form`、`File`。跟踪 Pydantic 模型、alias、字段约束、union、discriminator 与 optional；保留装饰器的 `status_code`、`response_model`、`responses` 和媒体类型。注意模型/框架版本差异，不从 Python 默认值单独推断序列化结果。

## 权限与错误

沿依赖注入查认证授权，检查 `HTTPException`、exception handlers、middleware 与测试定义。已有受维护或有可复现生成依据的 OpenAPI 可作为契约输入，但生成和启动应用依据当前任务授权；未执行不声称响应已经验证。资料缺失时保留原引用与缺口。