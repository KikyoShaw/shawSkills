# OpenAPI/Swagger 契约发现

> 变更说明：明确资料读取、脚本能力与执行授权的边界。

## 何时读取

项目已有维护中的 OpenAPI/Swagger 文件、生成 schema 或契约差异核对任务时读取。

## 定位与解释

- 定位 `openapi.yaml`、`openapi.json`、`swagger.yaml`、生成配置与契约测试，记录源文件、版本与生成关系。
- 编写完整 schema 时按已授权读取范围跟踪 `$ref`，保留引用链。无法取得的外部文件和远程引用列为待确认，不能展开为猜测字段。
- 核对 `servers`、Swagger `host/basePath/schemes`、tags、security schemes、operationId、各位置 parameters、requestBody、responses、callbacks 和 webhooks；只记录规范版本支持的字段。
- `inventory_openapi.py` 只遍历 `paths` 中的 HTTP 操作，不能完成上述解析；具体接口见包内 [README.md](../README.md)。

## 核对

双向对照实现与契约，分别列出“实现存在而契约缺失”和“契约声明而实现未发现”。生成文档不能比源契约更具权威性。若项目配置了 linter 或契约检查，可按当前任务已有授权使用；没有运行则写出待执行方法，不声明通过。

保留多态中的 `oneOf`、`anyOf`、discriminator、nullable 与媒体类型；不假定所有响应为 JSON。示例不带真实密码、token 或个人数据。对冲突、引用缺失和无法读取的契约保留已有成果，补齐资料后重做受影响项。