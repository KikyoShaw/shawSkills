# Express 接口发现

> 变更说明：整理发现要点与证据边界。

仅当目标是 JavaScript/TypeScript Express 时读取。

## 路由

沿 `app.use`、`router.use`、`Router` 与 HTTP method 注册解析嵌套前缀，并检查路由模块导出后在哪里挂载。保留 middleware 顺序，它会影响鉴权、校验、响应与错误处理。

## 契约

读取 `req.params`、`req.query`、`req.headers`、`req.cookies`、`req.body` 的使用，以及 Zod、Joi、express-validator、Yup 或项目自有校验器。跟踪 serializer 与 response helper，不能从 `res.json` 调用推断统一包装。

## 错误与缺口

检查 `next(error)`、error middleware、async wrappers 和 integration test 定义。项目没有显式 schema 时，字段/响应形状标为推断，并写出依据与未覆盖分支。动态挂载无法解析时保留已发现接口，不宣称全量。源码发现不授权执行服务或测试。