# 安全与身份

<!-- 维护注：完善了身份边界、中间件顺序、浏览器凭据风险与部署密钥管理的说明。 -->

官方资料：

- [ASP.NET Core 安全](https://learn.microsoft.com/aspnet/core/security/)
- [ASP.NET Core Identity](https://learn.microsoft.com/aspnet/core/security/authentication/identity)
- [授权概述](https://learn.microsoft.com/aspnet/core/security/authorization/introduction)
- [防伪保护](https://learn.microsoft.com/aspnet/core/security/anti-request-forgery)
- [CORS](https://learn.microsoft.com/aspnet/core/security/cors)
- [数据保护](https://learn.microsoft.com/aspnet/core/security/data-protection/introduction)

## 安全基础与适用范围

沿用项目已有的账号体系、认证方案和应用模型，按威胁与部署环境选择合适的安全机制。秘密不写入源码或随应用发布的明文配置；开发时可用 Secret Manager，生产环境优先使用具备访问控制、审计和轮换能力的秘密存储。Secret Manager 是开发便利工具，不应当作加密的生产秘密存储。

对外连接使用 HTTPS；用户、服务身份与数据库账号遵循最小权限。浏览器传入的角色、租户、对象所有者、隐藏字段和客户端状态都不能直接作为授权事实。日志应保留诊断所需上下文，同时避免记录密码、完整令牌、Cookie 和其他秘密。

## 认证、授权与真实管道顺序

认证建立调用者身份，授权判断该身份是否允许执行当前操作。注册服务不会替代请求管道中的处理；访问受保护资源前，认证结果必须已经建立。

- `UseAuthentication()` 在 `UseAuthorization()` 之前。
- 使用端点路由时，依赖端点元数据的 CORS、授权和其他中间件要放在路由匹配之后、端点执行之前。
- `UseCors()` 通常位于 `UseRouting()` 之后、认证和授权之前，让预检请求得到正确处理。
- 使用防伪中间件时，将 `UseAntiforgery()` 放在认证与授权之后、受保护端点执行之前；还要满足该版本对应的防伪服务注册要求。
- 请求一旦被前面的中间件短路，后面的检查不会执行。例如，提前调用的 `UseStaticFiles()` 通常直接公开其可访问文件，不能指望后面的授权补上保护。

以下为 **ASP.NET Core 8 及以上**、采用端点路由且需要 CORS 与防伪中间件时的顺序片段。前提是已注册控制器、对应认证方案、授权、防伪服务，以及名为 `BrowserClient` 的 CORS 策略；代理转发头也必须预先配置可信来源。只保留应用实际需要的环节。

```csharp
app.UseForwardedHeaders();

if (!app.Environment.IsDevelopment())
{
    app.UseHsts();
}

app.UseHttpsRedirection();
app.UseRouting();
app.UseCors("BrowserClient");
app.UseAuthentication();
app.UseAuthorization();
app.UseAntiforgery();

app.MapControllers();
```

较新的 Minimal Hosting 模型可以按注册情况自动加入部分中间件，但需要精确安排 CORS、防伪或身份相关策略时，应核实最终顺序，不能仅凭源文件中没有显式调用就判断认证缺失。原有 `Startup` 模型也可以保持正确顺序，无须为此迁移应用模型。

在服务端边界执行授权：控制器、操作、Razor Page 或 Hub 使用 `[Authorize]`；端点与路由组使用 `RequireAuthorization()`；复用规则使用策略与声明。角色检查适合实际以角色建模的权限，不应代替对象所有权和租户隔离。读取或修改具体对象时，还需要基于该对象的资源授权。`AllowAnonymous` 会豁免对应授权要求，使用时应明确其暴露范围。

## Cookie、Bearer 与外部登录

| 方式 | 主要用途 | 必须保留的边界 |
| --- | --- | --- |
| Cookie 认证 | 同站浏览器会话、交互式 Web 应用 | 浏览器会自动携带凭据；核对认证 Cookie 的 `Secure`、`HttpOnly`、`SameSite` 属性，并对改变状态的请求实施适用的 CSRF 防护。 |
| Bearer 认证 | 调用者显式携带访问令牌的 API | 按令牌类型使用受信任的验证机制；JWT 还需验证签名、签发者、受众和有效期。确认使用的是访问令牌及预期认证方案。 |
| OpenID Connect 等外部身份方案 | 接入既有身份提供方的交互式登录 | 使用适用的标准流程与回调验证，正确处理代理后的外部地址；不要自行拼接不完整的登录协议。 |

多认证方案应用要明确默认认证、质询方案及策略中允许的方案。API 的未认证、无权限响应与浏览器登录跳转是不同契约；特别是 ASP.NET Core 10 对已知 API 端点的 Cookie 响应变化，见[版本与升级](versioning-and-upgrades.md)。

令牌放在 `Authorization` 请求头中、且不靠浏览器自动携带凭据的 API，通常不具有 Cookie 表单相同的 CSRF 条件；若改为 Cookie 传递令牌，必须重新评估。Bearer 令牌不能消除 XSS、令牌窃取或对象越权。

## ASP.NET Core Identity

应用需要自有账号、密码管理、邮件确认、MFA 或账号管理流程时，可使用 ASP.NET Core Identity。模板示例保留如下，模板可用选项以项目选择的 SDK 为准：

```text
dotnet new webapp -au Individual
dotnet new mvc -au Individual
```

只基架需要修改的 Identity 页面，避免把所有 UI 都复制进应用后增加维护负担。将授权策略留在服务端，保持账号流程、邮件发送、锁定、确认和 MFA 配置与实际产品要求一致。

Identity 管理账号，并不自动构成完整的 OAuth/OIDC 身份提供方。**ASP.NET Core 8 引入的 Identity API 端点**所支持的内置 Bearer 令牌也不能直接视作通用 JWT 或标准 OAuth/OIDC 令牌；采用前应核对目标版本、已注册方案和客户端互通要求。

**ASP.NET Core 10 提供 Identity 指标能力**。需要观察登录、账号或安全行为时，可以核对该版本的指标与采集配置；不要把这项能力当作所有目标版本的默认能力，也不要将敏感身份数据写入指标标签。

## CSRF、CORS 与浏览器边界

Cookie 会话下的状态变更不能只依赖 `SameSite`、隐藏按钮、Referer 检查或 CORS。使用框架适用的防伪机制，并核实令牌生成、Cookie、表单字段或请求头之间的配合。GET 等安全方法不应承担有副作用的业务操作。

MVC/Razor 表单与 Minimal API 的防伪接入方式不同。**ASP.NET Core 8 起，Minimal API 绑定 `IFormFile` 或 `IFormFileCollection` 的端点引入防伪要求**；应核对服务注册、管道和端点元数据，不能为消除异常就整体关闭防伪。采用 Bearer 等不同信任模型的例外需要有明确适用条件。

CORS 是浏览器的跨源访问规则，不能替代身份认证或服务端授权：

- 按实际来源配置协议、主机和端口，并限制需要的方法和请求头。
- 只有业务确实需要跨源凭据时才允许 credentials；`AllowAnyOrigin()` 与 `AllowCredentials()` 的组合不成立。
- 浏览器不能读取响应，不代表请求一定没有到达服务器，因此 CORS 不能单独承担 CSRF 防护。
- CORS 也不能独自限制 WebSocket 连接来源；实时连接仍需正确认证、授权，并按需求检查来源。

## HTTPS、HSTS 与代理转发头

在需要的部署环境中重定向 HTTP 到 HTTPS，并按站点与域名策略在非开发环境启用 HSTS。HSTS 对后续访问的影响较长，配置范围应与实际域名控制权一致。

反向代理或负载均衡器可能终止 TLS。只接受可信代理或网络的转发头，并核对传递的 scheme、host、客户端 IP 与代理层数。在 HTTPS 重定向、认证回调、绝对链接生成、按 IP 限流等依赖这些值的处理之前，先完成可信转发头处理。否则可能产生重定向循环、错误回调地址或可伪造的客户端身份。具体代理配置见[测试、性能与运维](testing-performance-and-operations.md)。

## 数据保护与生产秘密

Cookie、部分防伪数据及其他框架保护载荷可能依赖 Data Protection 密钥。重启、容器重建、扩缩容后仍需识别这些载荷时，密钥必须持久化到符合生命周期要求的存储；仅保存在临时实例文件系统中会造成会话失效等问题。

同一应用的多个实例若需要读取彼此签发的保护数据，应共享兼容的密钥环、应用标识与相关认证配置。不同应用、租户或环境并不应仅为方便而共享保护边界；共享 Cookie 还涉及认证方案等额外条件，不能只复制密钥。

密钥存储需要访问控制、备份与适当的静态加密。显式选择密钥持久化位置时，要重新核对静态加密配置，不能假定仍保留平台默认保护。轮换时保留解密仍在使用的旧载荷所需密钥；删除或吊销密钥可能使现有会话无法读取。Data Protection 也不能代替生产秘密管理系统。具备更强秘密存储时，不把环境变量作为生产秘密的首选长期归宿。

## Blazor 安全边界

先采用通用 ASP.NET Core 安全机制，再结合项目使用的 Blazor 渲染模式核对专用安全要求。交互式服务端会话、预呈现与客户端 WebAssembly 的身份状态和执行位置不同；既有渲染模式应保留。

`AuthorizeView`、客户端路由检查和隐藏 UI 不能保护可直接调用的 API 或敏感数据。授权仍落在服务器端点和业务资源上；长连接中身份、权限变化的生效时机还要结合认证状态重验证及连接生命周期判断。其他实时连接边界见[实时通信、gRPC 与后台工作](realtime-grpc-and-background-work.md)。
