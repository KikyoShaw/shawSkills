# Spring 接口发现

> 变更说明：整理发现要点与证据边界。

仅当目标是 Java/Kotlin Spring 时读取。

## 路由

查找 `@RestController`、`@Controller`、router functions、类与方法 `@RequestMapping` 及派生注解。合并 servlet context path、全局 API 前缀、类映射和方法映射；包含组合注解与接口继承。仅出现控制器文件不足以证明路由实际注册。

## 请求

映射 `@PathVariable`、`@RequestParam`、`@RequestHeader`、`@CookieValue`、`@RequestPart`、`@RequestBody`。读取 Bean Validation、Jackson 命名与忽略规则、Kotlin 可空性、records、Lombok 生成访问器。保留 `Pageable`、multipart 和内容协商语义。

## 响应、权限与错误

解开 `ResponseEntity`、reactive types、futures 与项目响应包装。检查 `@ResponseStatus`、`@ExceptionHandler`、`@ControllerAdvice`、security configuration、filters 与测试定义。不能根据方法名称猜状态码；对动态注册、未解析泛型和条件配置列出范围与待确认项。源码读取不授权启动服务或执行测试。