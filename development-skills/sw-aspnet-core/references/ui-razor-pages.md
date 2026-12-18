# Razor Pages

<!-- 维护说明：补充页面路由、表单绑定与验证、防伪保护及处理器级授权的适用边界。 -->

官方资料：

- https://learn.microsoft.com/aspnet/core/razor-pages/
- https://learn.microsoft.com/aspnet/core/tutorials/razor-pages/

## 适用场景

请求自然对应到页面、表单和页面处理器时，Razor Pages 很合适，常见于 CRUD、账号流程、管理界面及以页面为导航单位的应用。它同样适合表单密集的业务和需要服务端验证的内容页面。

已有应用模型优先。若多个操作需要共享控制器行为，或同一界面内不同操作需要独立授权与 action 过滤器，可考虑 [MVC](ui-mvc.md)；需要组件交互时再评估 [Blazor](ui-blazor.md)，不因为选型建议而整体迁移既有页面。

## 服务注册与页面入口

启用 Razor Pages 的核心配置如下。在 .NET 6 及以上的最小托管模型中，它们通常分别位于已有 `Program.cs` 的服务注册与端点映射部分：

```csharp
builder.Services.AddRazorPages();

// 省略项目已有的中间件配置。
app.MapRazorPages();
```

使用 `Startup` 的项目保留其现有托管方式，在对应的服务注册和端点配置位置接入，不为使用这些示例更改 SDK、TFM 或启动模型。

`.cshtml` 文件通过 `@page` 指令成为可处理请求的页面端点。超过简单展示的请求逻辑，放入配对的 `.cshtml.cs` 文件和 `PageModel` 类；页面标记主要负责展示和表单结构。

服务注册、身份方案和中间件各有职责。采用端点路由且显式配置这些中间件时，相关顺序通常是 `UseRouting` → `UseCors`（需要时）→ `UseAuthentication` → `UseAuthorization` → 页面端点执行。某些托管版本会自动接入部分中间件，应核对实际管道，不为了凑齐示例重复注册。

## 文件路由与命名处理器

默认路由来自页面目录结构：

| 页面文件 | 常见默认 URL |
| --- | --- |
| `Pages/Index.cshtml` | `/`，也可由 `/Index` 访问 |
| `Pages/Store/Index.cshtml` | `/Store` 或 `/Store/Index` |
| `Pages/Store/Edit.cshtml` | `/Store/Edit` |

目录会影响 URL，应按功能组织。`@page "{id:int}"` 可以在页面路径后增加路由参数；例如用于 `Pages/Store/Edit.cshtml` 时，对应 `/Store/Edit/7`。路由约束用于匹配端点，不能替代业务验证，也不能证明请求者有权修改该 ID 对应的资源。

处理器根据 HTTP 方法和可选名称选择：

- `OnGet` / `OnGetAsync` 处理 GET，`OnPost` / `OnPostAsync` 处理 POST。
- `OnPostSaveAsync` 等名称可以通过表单上的 `asp-page-handler="Save"` 选择；它仍然属于同一个页面。
- `Async` 后缀不构成另一个处理器名称。避免同时声明会匹配同一请求的同步、异步处理器，以免发生选择歧义。
- 生成页面链接或表单目标时使用 `asp-page`、`asp-route-*`、`asp-page-handler` 等 Tag Helpers，避免把页面路径和查询字符串散落在代码中。

GET 应用于读取和展示，删除、提交等有副作用的操作使用适当的非安全方法，并启用相应防护。

## PageModel、绑定与服务边界

`PageModel` 负责 HTTP 输入、页面状态和响应选择，业务规则及持久化交给注入的应用服务。页面请求结束后，不应让后台任务继续持有请求关联的服务、`HttpContext` 或 `DbContext`；需要持续运行的工作应进入应用已有的后台任务机制。

优先使用模型绑定，不手工解析所有请求字段：

- 表单输入可绑定到处理器参数，或使用 `[BindProperty]` 标记的属性。
- `[BindProperty]` 默认不为 GET 绑定属性；确需支持查询输入时，显式评估 `SupportsGet = true`，只开放预期字段。
- 使用专门的输入模型限制可写字段。不要直接绑定整个持久化实体，把角色、租户、归属人或审批状态等字段交给客户端决定。
- 路由或表单中的资源 ID 是查找线索。读取可信资源后，仍需检查当前用户对它的访问权限。
- 数据库访问遵循服务作用域；不要并发使用同一个 `DbContext`。请求绑定模型也不应直接暴露数据库 context。

## 表单、验证与重定向

可以利用数据注解描述输入约束，例如：

```csharp
public sealed class EditInput
{
    [Required]
    [StringLength(80)]
    public string Name { get; set; } = string.Empty;
}
```

该片段需引入 `System.ComponentModel.DataAnnotations`，再由页面按其既有绑定方式使用。数据注解表达输入约束，业务唯一性、资源归属和状态流转仍由相应服务处理。

在页面已声明 `Input` 绑定属性并具备 `OnPostSave` 或 `OnPostSaveAsync` 处理器的前提下，表单可以写成：

```cshtml
<form method="post" asp-page-handler="Save">
    <div asp-validation-summary="ModelOnly"></div>
    <label asp-for="Input.Name"></label>
    <input asp-for="Input.Name" />
    <span asp-validation-for="Input.Name"></span>
    <button type="submit">保存</button>
</form>
```

这些 `asp-*` 属性依赖 MVC Tag Helpers 已在当前页面或适用的 `_ViewImports.cshtml` 中启用。验证消息与客户端脚本也应沿用项目的既有布局；仅写出验证属性不代表已配置客户端验证。

处理提交时：

1. 检查绑定和验证后的 `ModelState.IsValid`。验证失败时用 `Page()` 返回当前页面，并重新准备下拉选项等展示数据。
2. 在执行写操作前完成业务验证和授权。领域规则失败时，可以通过 `ModelState.AddModelError` 将错误返回表单。
3. 写入成功后使用 `RedirectToPage(...)` 等方式实施 POST-Redirect-GET，减少刷新导致的重复提交。若业务还要求抵抗重试或并发提交，应在服务层实现相应幂等或并发控制，重定向本身不能替代它。

客户端验证改善交互，服务器验证仍是可信边界。无效提交不宜直接重定向，否则容易丢失用户输入和验证信息。

## 防伪与跨域

Razor Pages 默认对需要保护的非安全 HTTP 方法执行防伪验证。使用适用的 Form Tag Helper 生成 POST 表单时，框架可以生成防伪令牌；手写表单、脚本提交或更改默认行为后，需要确认令牌生成、发送和验证仍然配套。

- 不为修复提交报错而全局关闭防伪。先核对表单处理器、令牌、Cookie 和提交方式。
- 防伪令牌不能代替身份认证、授权或输入验证。
- CORS 控制浏览器跨来源访问，并不能替代使用 Cookie 认证的表单所需的 CSRF 防护。
- Razor Pages 的默认防伪通常由 MVC/Razor Pages 的过滤器机制完成，不应假定所有版本都必须额外调用 `UseAntiforgery()` 才能保护页面。

## 授权粒度的限制

Razor Pages 的声明式授权以**页面**为边界。可以在页面或 `PageModel` 上使用 `[Authorize]`，也可以用约定按页面、目录配置授权；**不能依赖把 `[Authorize]` 放在 `OnGet`、`OnPost` 或某个命名处理器上获得处理器级授权**。

同一页面上的 `[AllowAnonymous]` 也不能用来仅放行某个处理器。把页面设为匿名后，不应再假定其他处理器仍受页面级 `[Authorize]` 保护。

当不同操作需要不同权限时，优先选择：

- 拆分到具有各自授权策略的独立页面。
- 转入 MVC 控制器，让 action 级授权与过滤器表达该差异。

若现有结构确需在处理器内部做权限判断，可以显式调用适用的授权服务，并在读取或修改受保护资源前处理拒绝结果。这是需要覆盖相应执行路径的显式授权，不是处理器上的授权属性自动生效。已有页面约定也不能代替资源级权限检查。

## 组织与复用

按相关功能组织页面目录，将共享布局和页面约定集中维护。重复展示片段使用 partial；涉及独立数据获取与展示逻辑时，可按实际需要使用合适的组件或服务，避免把复杂业务塞入 Razor 标记。

只有应用确有清晰、较大的分区时再使用 areas。界面需要跨请求传递简短结果提示时，可按项目约定使用 `TempData`；敏感信息和长期状态不要依赖这种展示通道保存。
