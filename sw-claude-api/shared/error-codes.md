<a id="http-error-codes-reference"></a>
# HTTP 错误码参考

说明 Claude API 的错误码、常见原因和处理方式；各语言示例见 `python/`、`typescript/`。模型与 API 版本条件按本文件快照，实际以相应官方文档为准。

<a id="error-code-summary"></a>
## 错误码总表

| HTTP | 错误类型 | 可重试 | 常见原因 |
|---|---|---|---|
| 400 | `invalid_request_error` | 否 | 请求结构或参数无效。 |
| 401 | `authentication_error` | 否 | 凭据缺失或无效。 |
| 402 | `billing_error` | 否 | 账单或付款问题。 |
| 403 | `permission_error` | 否 | 凭据无权执行操作。 |
| 404 | `not_found_error` | 否 | 端点未知，或模型不存在／organization 无权访问。 |
| 413 | `request_too_large` | 否 | 请求体超过大小限制。 |
| 429 | `rate_limit_error` | 是，月度支出上限除外 | 请求过快、token 超限或达到支出上限。 |
| 500 | `api_error` | 是 | Anthropic 服务错误。 |
| 529 | `overloaded_error` | 是 | 服务暂时过载。 |

<a id="detailed-error-information"></a>
## 详细原因与处理

<a id="400-bad-request"></a>
### 400：请求无效

检查 JSON、必需参数 `model`／`max_tokens`／`messages`、字段类型和空消息数组。无效或未向 organization 开通的 beta 值都会返回相同错误：``Unexpected value(s) `<value>` for the `anthropic-beta` header.``

以下保留消息角色校验错误的响应格式示例；角色合并及回传规则需结合当前 API 版本判断，不能仅凭示例认定所有相邻同角色消息均不合法。

```json
{
  "type": "error",
  "error": {
    "type": "invalid_request_error",
    "message": "messages: roles must alternate between \"user\" and \"assistant\""
  },
  "request_id": "req_011CSHoEeqs5C35K2UUqR7Fy"
}
```

确认模型 ID 精确有效、`max_tokens` 符合对应请求场景（通常为正整数；缓存预热的零输出例外见缓存文档），消息非空且符合角色规则。

<a id="401-unauthorized"></a>
### 401：认证失败

原因包括缺少认证头、key 格式错误、已撤销／删除的 key，以及把 OAuth token 放进 `x-api-key`。同时设置 `ANTHROPIC_API_KEY` 和 `ANTHROPIC_AUTH_TOKEN` 时 key 优先，部分旧 SDK 会同时发两种头；过期 key 可能覆盖有效 token，应取消不使用的那项。

使用环境变量 `ANTHROPIC_API_KEY`，或 `ant auth login` 后无参构造客户端。原始 HTTP 的 OAuth 用 `Authorization: Bearer <token>`；仍失败见 `shared/anthropic-cli.md`。

<a id="403-forbidden"></a>
### 403：没有操作权限

检查凭据所属 organization／workspace 的权限、region 或身份验证要求。少数请求通过 API 访问检查后仍被模型服务拒绝，消息为 `Access to this model requires an access grant your request does not have.`。在 Console 核对访问权和 workspace 设置。

organization 不可访问的模型通常返回 404；未开通 beta 头返回 400。

<a id="404-not-found"></a>
### 404：资源不存在或不可访问

模型 ID 拼错（如 `claude-sonnet-4.6`）、模型已退役、organization 无权访问，或端点错误都会触发。模型不存在与无权访问都会给出 `not_found_error`，消息以 `model: <id>` 开头，API 不向无权调用者揭示模型是否存在。

使用 `shared/models.md` 的精确 ID 或别名，如 `claude-opus-5-5`；`GET /v1/models` 可列出账号可用模型。

<a id="413-request-too-large"></a>
### 413：请求过大

请求体或图像数据超过大小限制。按任务需求缩小图片、拆分文档或调整历史；不要擅自静默截断输入。输入超过模型上下文窗口是另一个错误：400 `invalid_request_error`（`prompt is too long`）。

<a id="400-validation-errors"></a>
### 400：参数、模型与版本校验

通用检查包括 `max_tokens` 超模型上限、工具 schema 无效、旧式 extended thinking 的 `budget_tokens >= max_tokens`。`2023-06-01` 的 `temperature` 范围为 0.0–1.0；`2026-10-21` 在所有模型上拒绝任何 `temperature`／`top_p`／`top_k`，也拒绝 assistant 消息直接包含 `document`，或 user 文本块携带非空 `citations`，见 `shared/api-version-migration.md`。

| 条件 | 错误或边界 | 处理方式 |
|---|---|---|
| Opus 5.5、Opus 5、Fable 5/5.1/5.2、Opus 4.8/4.7 | 采样参数及 `thinking: {type: "enabled", budget_tokens: N}` 返回 400。 | 删除采样参数，使用自适应思考；SDK 字段见迁移指南。 |
| Opus 5 | `disabled` 在 `xhigh`／`max` 返回 400，`high` 以下接受；省略 thinking 默认 adaptive。 | 降 effort 或保留 adaptive。 |
| Fable 5/5.1/5.2、Mythos 5/5.1/5.2 | 任意 effort 下显式 `disabled` 返回 400。 | 省略 thinking。 |
| Fable／Mythos 上述版本 | organization 或 workspace 低于所需 30 天保留期（含 ZDR）时所有请求 400，消息为 `In order to access this model, your organization or workspace must have data retention enabled.`；ZDR 仅经 Anthropic 明确授权例外。 | 先查数据保留设置。 |
| Opus 5.5 | 任意 effort 的 `disabled`／`enabled` 返回 `"thinking.type.disabled" is not supported for this model. Use "thinking.type.adaptive" and "output_config.effort" to control thinking behavior.`，budget 形式对应 `thinking.type.enabled`。 | 省略 thinking，以 effort 控制，默认 `medium`。 |
| Opus 5.5（Claude API） | `computer_20251124` 返回 `'claude-opus-5-5' does not support tool types: computer_20251124.`，随后列出接受的类型。 | 使用 `{type: "computer_toolset_20260801"}`，无 beta 头、`name` 或 display size，并更新循环以处理成员工具调用。 |
| Fable 5.2／Mythos 5.2（除 Bedrock） | 拒绝 `computer_20251124`。 | 同上使用 toolset。 |
| Haiku 5.5 | 旧 Haiku 4.5 的 `budget_tokens`、非默认 `temperature`／`top_p`、任何 `top_k`、assistant prefill 均 400；`2026-10-21` 拒绝所有采样值。`fallbacks` 数组不支持；`disabled` 在 `xhigh`／`max` 400，关闭思考时消息级 effort 变更也 400。Claude API／Google Cloud 拒绝 `computer_20250124`。 | adaptive 加 effort，删采样参数，user 回合结尾，格式要求用结构化输出；computer use 使用 toolset。Haiku 4.5 仍接受 budget／prefill，其采样参数仅在 `2023-06-01` 接受。 |
| Fable 5.2、Mythos 5.2、Fable 5.1、Mythos 5.1、Opus 5.5、Sonnet 5.5 | 强制 `tool_choice` 的 `any`／`tool` 返回 `tool_choice: type "tool" and "any" are not supported for this model.`，count_tokens／Batches 同样适用。 | `auto` 加提示词指定工具，需参数有效性时用 `strict: true`，或使用结构化输出。 |
| Sonnet 5.5 | `disabled` 返回提示改用 `between_tools` 的 400。`between_tools` 在 `xhigh`／`max`，同时携带 `display`／`budget_tokens`／`block_binding`，或变更消息级 effort 时也 400；其他模型拒绝 `between_tools`。 | 用 `{type: "between_tools"}` 且 effort 不高于 `high`，不加其他 thinking 字段、不更改消息级 effort；或开启思考并降低 effort。 |
| Sonnet 5.5（Claude API／Google Cloud） | `computer_20251124` 400，Bedrock 仍接受旧工具。 | 使用 `{type: "computer_toolset_20260801"}`。 |
| Sonnet 5.5 executor | Advisor 为 Opus 4.8、4.7、4.6、Sonnet 5 或 Sonnet 4.6 时 400。 | 按迁移指南选择有效 advisor。 |
| 旧模型 `budget_tokens >= max_tokens` | 400。 | 保证 `budget_tokens < max_tokens`。 |

Sonnet 5.5 的典型错误全文如下，保留用于辨认，程序仍应优先按类型处理：

`To turn thinking off on this model, send "thinking": {"type": "between_tools"} instead of {"type": "disabled"}. The model does not think before responding. The short updates it writes between tool calls come back as thinking blocks.`

effort 不匹配时可出现 `output_config.effort 'xhigh' is not supported when thinking is disabled on this model. Use effort 'high' or below, or enable thinking.`；消息级变更为 `messages.N: output_config.effort 'low' differs from the 'high' in effect before it; ...`；其他模型为 `"thinking.type.between_tools" is not supported for this model.`。

**Preserved thinking／历史编辑检查**：Fable 5.2／Mythos 5.2 对所有账号强制；Mythos 5.1 在 Claude API、Vertex、Foundry 也默认强制。其他适用模型（Fable 5.1、Opus 5.5、Sonnet 5.5、Haiku 5.5 等）在 `prefix_mismatch_behavior: "error"` 时强制，省略时可能 400。Bedrock／Vertex 对 2026-08-31 起首次使用 Claude 的账号／项目适用该潜在 400，早期账号也不能保证豁免。

典型错误为 ``messages.N.content.M: Invalid `signature` in `thinking` block. The block is bound to a different conversation. Remove the block, or set `thinking.block_binding.prefix_mismatch_behavior` to "drop_block".``，可能附 beta 头说明或首个变化消息的位置。表示产生该思考块之后，system、工具列表或此前消息变了；相同请求体重试无效，count_tokens 也可能给相同 400。Batches 省略设置时会丢弃不匹配块，部分模型可能放行；仅显式 `error` 时条目以 `errored` 失败。

恢复方式二选一：删除指名块和其后全部 thinking 块，保留文本／工具调用，只重试一次；或在支持平台使用 `thinking-binding-controls-2026-08-01`，设置 `thinking.block_binding.prefix_mismatch_behavior: "drop_block"`。Claude API、P-AWS、Bedrock、Vertex 有该 beta，Foundry 未确认。缺头会报 `block_binding: Extra inputs are not permitted`；不支持时用 strip-and-retry。`block_binding` 仅在思考开启时接受，不能搭配 Sonnet 5.5 `between_tools`。

随后修复 harness：历史只追加，用中途 system／工具变更消息、保留在历史中的 `clear_at` 提醒、服务端上下文编辑或 summary-only compaction 代替原地修改。若相同 `Invalid signature` 前缀后没有 “bound to a different conversation”，属于签名被改动，无论设置如何都 400。机制与修复见 `shared/model-migration.md` 及 `shared/preserved-thinking-migration.md`。

```
# Wrong: budget_tokens must be < max_tokens
thinking: budget_tokens=10000, max_tokens=1000  -> Error!

# Correct
thinking: budget_tokens=10000, max_tokens=16000
```

<a id="429-rate-limited"></a>
### 429：限流

可能超过 RPM、ITPM／OTPM，或达到 tier 月度支出上限。支出上限没有 `retry-after`，恢复访问前重试无效；Messages API 的 `error.details.error_code` 为 `enforced_spend_limit_reached`。

检查 `retry-after`（秒）、`anthropic-ratelimit-*-limit`、`anthropic-ratelimit-*-remaining`。SDK 默认 `max_retries=2`，对 429／5xx 指数退避；支出封顶应单独处理。

<a id="500-internal-server-error"></a>
### 500：服务内部错误

临时故障或 API 处理问题。指数退避重试，持续发生时查 [status.anthropic.com](https://status.anthropic.com)。

<a id="529-overloaded"></a>
### 529：过载

请求量大或容量已满。指数退避、错峰或排队；更换模型会影响质量与成本，应按用户既有授权和模型选择执行。

<a id="common-mistakes-and-fixes"></a>
## 常见问题定位

参数／模型问题按上表处理；401 先查凭据来源，404 先查精确 ID 和账号可见模型。首条消息应为 user。相邻同角色能否接受，应按当前版本的消息合并规则判断；语言文档允许合并同角色消息，与旧式错误示例存在边界差异。凭据放环境或安全凭据链，不硬编码。自定义重试通过 `max_retries`，避免在 SDK 重试外再无界叠加。

<a id="typed-exceptions-in-sdks"></a>
## SDK 的类型化异常

优先捕获异常类型，不以错误消息字符串匹配代替分类。

<a id="exception-class-names-by-language"></a>
### 各语言异常类

| HTTP | Python（`anthropic.*`）／TypeScript（`Anthropic.*`） | Ruby（`Anthropic::Errors::*`） | Java（`com.anthropic.errors.*`） | C# | PHP（`Anthropic\Core\Exceptions\*`） |
|---|---|---|---|---|---|
| 400 | `BadRequestError` | `BadRequestError` | `BadRequestException` | `AnthropicBadRequestException` | `BadRequestException` |
| 401 | `AuthenticationError` | `AuthenticationError` | `UnauthorizedException` | `AnthropicUnauthorizedException` | `AuthenticationException` |
| 403 | `PermissionDeniedError` | `PermissionDeniedError` | `PermissionDeniedException` | `AnthropicForbiddenException` | `PermissionDeniedException` |
| 404 | `NotFoundError` | `NotFoundError` | `NotFoundException` | `AnthropicNotFoundException` | `NotFoundException` |
| 422 | `UnprocessableEntityError` | `UnprocessableEntityError` | `UnprocessableEntityException` | `AnthropicUnprocessableEntityException` | `UnprocessableEntityException` |
| 429 | `RateLimitError` | `RateLimitError` | `RateLimitException` | `AnthropicRateLimitException` | `RateLimitException` |
| >=500 | `InternalServerError` | `InternalServerError` | `InternalServerException` | `Anthropic5xxException` | `InternalServerException` |
| net | `APIConnectionError` | `APIConnectionError` | `AnthropicIoException` | `AnthropicIOException` | `APIConnectionException` |
| base | `APIError`（两者）；`APIStatusError`（仅 Python） | `APIStatusError`／`APIError` | `AnthropicServiceException` | `AnthropicApiException` | `APIStatusException`／`APIException` |

Ruby／PHP 必须写完整 errors namespace，如 `Anthropic::Errors::RateLimitError`、`Anthropic\Core\Exceptions\RateLimitException`。C# 所有 4xx 异常也继承 `Anthropic4xxException`。

<a id="catch-most-specific-first-in-a-chain"></a>
### 从最具体的异常依次捕获

先具体子类，后基类；将可重试的 429／5xx／网络错误和不可重试的 4xx 分开，避免一个 catch-all 丢失信息。

```python
try:
    msg = client.messages.create(...)
except anthropic.NotFoundError as e:          # 404 - e.g. bad model ID
    ...
except anthropic.RateLimitError as e:         # 429 - back off and retry
    ...
except anthropic.APIStatusError as e:         # any other non-2xx HTTP response
    print(e.status_code, e.message)
except anthropic.APIConnectionError as e:     # network failure before a response
    ...
```

其他语言顺序：TypeScript `NotFoundError` → `RateLimitError` → `APIConnectionError` → `APIError`（连接异常是 APIError 子类，必须先判；Python 的两者是同级）；Ruby `Anthropic::Errors::NotFoundError` → `RateLimitError` → `APIStatusError`；Java `NotFoundException` → `RateLimitException` → `AnthropicServiceException`；C# `AnthropicNotFoundException` → `AnthropicRateLimitException` → `AnthropicApiException`；PHP `NotFoundException` → `RateLimitException` → `APIStatusException`。

<a id="go---errorsas-then-branch-on-status"></a>
### Go：先 `errors.As`，再按状态分支

Go 对非 2xx 返回统一 `*anthropic.Error`，用 `errors.As` 解包，再检查 `StatusCode`。

```go
_, err := client.Messages.New(ctx, params)
if err != nil {
    var apierr *anthropic.Error
    if errors.As(err, &apierr) {
        switch apierr.StatusCode {
        case 404:
            // bad model ID / resource
        case 429:
            // back off and retry
        default:
            // other API error - apierr.StatusCode, apierr.RequestID
        }
    } else {
        // transport-level error (*url.Error wrapping *net.OpError, etc.)
    }
}
```

<a id="error-type-field"></a>
### 错误的 `.type` 字段

`APIStatusError` 子类还暴露错误类型字符串：Python／TypeScript／Ruby／PHP 为 `.type`，Java 为 `.errorType()`，Go 为 `.Type()`。可据此区分 `invalid_request_error`、`authentication_error`、`rate_limit_error`、`overloaded_error`；`billing_error` 是 402，`permission_error` 是 403。

```python
except anthropic.APIStatusError as e:
    if e.type == "rate_limit_error":
        # handle rate limiting
    elif e.type == "overloaded_error":
        # handle overload
```
