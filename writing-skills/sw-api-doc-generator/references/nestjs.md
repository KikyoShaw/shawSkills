# NestJS 接口发现

> 变更说明：整理发现要点与证据边界。

仅当目标是 TypeScript NestJS 时读取。

## 路由

定位 `@Controller` 与 `@Get`、`@Post`、`@Put`、`@Patch`、`@Delete` 等方法装饰器；合并 global prefix、URI versioning、module routing 和 controller version metadata。

## 契约

读取 `@Param`、`@Query`、`@Headers`、`@Body`、`@UploadedFile` 与 DTO；跟踪 class-validator、class-transformer。存在 Swagger decorators 时与实际实现及 DTO 校验对照，不能把注解遗漏当成字段不存在。

## 权限与错误

检查 guards、interceptors、pipes、filters 与全局配置。角色/scopes 需有 guard 或 decorator 证据；记录 exception filter 的转换与测试定义中的状态码。条件模块或动态前缀未解析时列为待确认。读取这些文件不授权启动应用或运行测试。
