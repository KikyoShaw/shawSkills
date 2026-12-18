# MVC

<!-- 维护说明：完善控制器与视图分层、路由选择、模型绑定验证以及表单防伪和授权的职责。 -->

官方资料：

- https://learn.microsoft.com/aspnet/core/mvc/overview
- https://learn.microsoft.com/aspnet/core/mvc/controllers/
- https://learn.microsoft.com/aspnet/core/mvc/views/

## 适用场景与分层

应用需要显式的控制器、按 action 组织的路由、过滤器、视图模型，以及请求协调与展示之间的清晰分工时，可以选择 MVC。常见场景包括较大的服务端呈现网站、共享许多 action 约定的业务，以及同时提供视图与 API 的应用。

沿用项目实际采用的应用模型。若页面、表单与页面目录更自然，可参考 [Razor Pages](ui-razor-pages.md)；若需要以 .NET 组件承载交互，再参考 [Blazor](ui-blazor.md)。不能仅因示例采用较新的托管方式而升级 SDK、TFM 或重建项目。

保持职责清晰：

- **Controller/action**：接收 HTTP 输入、选择响应、协调应用服务和处理预期错误；返回视图的控制器通常继承 `Controller`。
- **输入模型与视图模型**：输入模型限定客户端允许提交的字段；视图模型表达页面需要展示的数据，二者不必强行复用。
- **应用或领域服务**：承载业务规则、权限相关的业务决策和数据操作，避免控制器膨胀。
- **View**：处理展示、布局与必要的显示分支，不直接操作数据库或驱动业务事务。

服务可依赖请求作用域的资源，但不能把请求 `HttpContext`、scoped 服务或 `DbContext` 长期保存在 singleton 中。`DbContext` 不支持并发操作；需要后台处理时，应使用应用已有的任务机制和独立作用域。

## 注册与管道

启用带视图的 MVC，需要注册相应服务并映射控制器端点。在 .NET 6 及以上最小托管模型中的核心片段如下：

```csharp
builder.Services.AddControllersWithViews();

// 省略项目已有的中间件配置。
app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}");
```

`Startup` 项目在其现有 `ConfigureServices`、端点配置中使用对应注册和映射方式，不需要为了采用 MVC 更换启动模型。

使用端点路由且显式配置相关中间件时，通常按 `UseRouting` → `UseCors`（需要时）→ `UseAuthentication` → `UseAuthorization` → 控制器端点执行的顺序组织。自动接入的中间件、终止请求的分支和已有静态资源策略也会影响实际行为，不能只看到 `MapControllerRoute` 就认定认证和授权已完整配置。

## 常规路由与属性路由

常规路由适合控制器与视图的传统组织方式；属性路由通过 `[Route]`、`[HttpGet]`、`[HttpPost]` 等把 URL 与 HTTP 方法直接附着在控制器或 action 上。`MapControllers()` 适合以属性路由为主的端点映射。

- 常规路由与属性路由可以并存；核对已有映射和端点元数据，避免同一操作无意暴露多组路径或产生歧义。
- 常规路由的注册顺序会影响匹配优先级，较具体的规则通常放在泛化规则之前。属性路由还需考虑模板优先级，不能将所有冲突都当作注册顺序问题。
- 对写操作显式约束 HTTP 方法。GET 用于读取和展示，不应因一个链接被访问就删除、支付或改变业务状态。
- 路由约束如 `{id:int}` 用于选择匹配端点，不代替模型验证或资源权限检查。
- 用 `Url.Action`、`asp-controller`、`asp-action`、`asp-route-*` 等生成链接和表单目标，减少手工拼接 URL。
- `[ApiController]` 控制器使用属性路由，不依赖常规路由来选择 action；它的输入推断与错误响应规则也不同于普通视图控制器。

按内聚功能或资源拆分控制器。只有应用存在清晰且较大的功能分区时，才使用 areas，并配套明确的路由与视图组织规则。

## 模型绑定与输入边界

优先使用模型绑定处理路由、查询、表单等输入，并用明确的数据传输类型表达允许修改的内容。

- HTML 表单通常采用表单绑定；JSON 请求体使用 `[FromBody]` 等与实际内容类型匹配的绑定方式。表单、JSON 与查询字符串不是可随意互换的数据来源。
- 绑定来源可能受到 `[ApiController]` 和具体参数类型影响。来源有歧义时显式声明 `[FromRoute]`、`[FromQuery]`、`[FromForm]` 或 `[FromBody]`，不要依赖猜测。
- 需要读取请求体的参数应遵守对应输入格式化器的限制，不把多个独立 `[FromBody]` 参数当作可重复读取同一 JSON 请求体的方式。
- 不把 EF 实体直接作为公共表单的写入契约。使用专门的输入模型，再由服务把允许变更的字段应用到可信实体，避免过度绑定。
- 若同时接收路由 ID 与表单 ID，应明确唯一的定位来源，或校验二者一致。随后检查资源归属、租户和当前操作权限；合法 ID 不等于获准访问。
- 视图接收专门的强类型视图模型，避免直接依赖持久化模型和延迟加载行为。

例如，输入模型可以表达必要的字段约束：

```csharp
public sealed class EditInput
{
    [Required]
    [StringLength(80)]
    public string Name { get; set; } = string.Empty;
}
```

此片段需引入 `System.ComponentModel.DataAnnotations`。具体字段约束依据业务确定，不把示例长度当作通用业务规则。

## 验证、错误回显与提交结果

普通 MVC 视图 action 应显式处理 `ModelState.IsValid`：绑定失败和验证失败都可以进入 `ModelState`，不能只检查输入对象是否为空。

1. 无效输入返回对应视图，准备它要求的视图模型，并重新填充下拉选项、权限提示等展示数据，保留用户输入与验证错误。
2. 调用应用服务执行可信业务规则；需要回显的预期业务错误可用 `ModelState.AddModelError` 表达。
3. 写入成功后采用 POST-Redirect-GET，例如使用 `RedirectToAction(...)`，减少页面刷新引发的重复提交。幂等和并发冲突仍需在实际写入边界处理。

带 `[ApiController]` 的 API action 通常会因无效模型自动返回 400，除非项目显式调整了该行为；不能把这种默认行为套用于普通视图控制器，也不应为了获得它而改变现有 HTML 表单的响应约定。

客户端验证用于及时反馈，服务端验证与业务授权仍需独立成立。不要在错误回显前无差别清空 `ModelState`，以免丢失绑定错误或用户输入。

## 防伪、身份与授权

MVC 不会仅因调用 `AddControllersWithViews()` 就为所有自定义 POST action 自动启用防伪验证。浏览器依赖 Cookie 认证提交表单时，常见做法是在写 action 上使用 `[ValidateAntiForgeryToken]`，或按项目约定在合适范围应用 `AutoValidateAntiforgeryToken` 过滤器。

已启用 MVC Tag Helpers、且当前视图模型包含 `Name` 属性时，下面的 POST 表单会由 Form Tag Helper 按适用规则生成防伪令牌：

```cshtml
<form asp-controller="Products" asp-action="Edit" method="post">
    <div asp-validation-summary="ModelOnly"></div>
    <label asp-for="Name"></label>
    <input asp-for="Name" />
    <span asp-validation-for="Name"></span>
    <button type="submit">保存</button>
</form>
```

表单目标需要对应项目实际控制器与 action。手写表单或脚本提交时，应配套提供令牌与服务器验证；不能把页面上出现隐藏令牌等同于目标 action 已执行验证。JSON API 是否需要防伪，取决于其认证方式和浏览器如何携带凭据，不能仅凭内容类型决定。

安全机制各有边界：

- `[Authorize]` 可应用于控制器或单个 action；`[AllowAnonymous]` 会跳过适用的授权要求，应按实际公开范围使用。
- 按钮可见性不是服务器授权，角色或策略检查也不能自动证明某个用户可以操作任意资源。
- 防伪验证防护相应的跨站请求风险，不替代授权、输入验证或重复提交控制。
- CORS 管理浏览器的跨来源访问权限，不能替代 Cookie 表单所需的 CSRF 防护。
- Razor 默认 HTML 编码有助于限制脚本注入；不要对不可信内容直接使用 `Html.Raw` 等绕过编码的输出方式。

已有的身份方案、策略和资源授权服务优先复用。身份注册、认证中间件与授权要求需要共同成立，不能用 action 里的临时判断掩盖缺失的全局配置。

## 视图与横切行为

使用强类型视图模型、布局、partial 和 Tag Helpers 统一标记。复杂显示计算由模型或展示服务准备；需要独立执行数据获取和展示逻辑的可复用区域，可以评估 View Component，而不在 partial 中堆积持久化操作。

过滤器适用于确实属于 MVC 执行阶段的行为，如 action 约定和某些结果处理。横跨其他端点的异常处理、身份认证等行为应放在它们适用的框架层级；MVC 异常过滤器不能覆盖路由之前或整个中间件管道中的所有异常。需要依赖注入或请求状态的过滤器，应核对注册方式和生命周期，不把可变请求数据保存在跨请求复用的实例中。

## 与 Razor Pages 的选择边界

多项相关操作共享控制器行为、URL/action 设计更自然，或需要 action 级授权和过滤器时，MVC 往往更适合。Razor Pages 的处理器不是独立的 MVC action，不能把同页不同处理器上的 `[Authorize]` 当作独立授权；权限差异可通过拆页或转为合适的 MVC action 表达。
