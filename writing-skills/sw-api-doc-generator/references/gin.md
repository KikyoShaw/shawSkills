# Gin 接口发现

> 变更说明：整理发现要点与证据边界。

仅当目标是 Go Gin 时读取。

## 路由

定位 `gin.New`、`gin.Default`、route groups、嵌套 `Group` 前缀及 HTTP method 注册；跟踪 handler 变量与注册助手函数，确认它们实际挂载的路径。

## 契约

读取 `Param`、`Query`、`GetHeader`、`Cookie`、`ShouldBind*` 和绑定 struct；检查 `binding`/validation tags 与自定义 validator。跟踪 DTO 与 `JSON`、`XML`、`YAML`、files、streams 的响应 helper，保留实际媒体类型。

## 权限与错误

包含全局和 group middleware 的认证授权，检查 abort status、集中错误中间件与测试定义。`error` 值不必然映射 HTTP 500，需沿具体分支取证。条件注册或绑定模式无法确认时标明缺口，不擅自运行服务或测试补证。