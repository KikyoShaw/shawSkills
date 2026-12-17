<a id="claude-api---typescript"></a>
<a id="claude-apitypescript"></a>
# Claude API — TypeScript / JavaScript

<!-- 已补充任务阅读指引。 -->

## 使用指引

本页是本语言接入入口，先核依赖、平台、认证和模型，再查消息、内容块、参数、缓存与错误处理。字段和方法按目标版本使用，不从其他 SDK 推断；流式、工具、文件等继续查专题，实际请求遵守运行授权。

详细参数、字段和代码见下文，示例不代表已在本机执行。


先安装并初始化 `@anthropic-ai/sdk`，再按消息、图片、缓存、思考、多轮对话和错误处理的顺序选择示例；工具和流式输出另见同目录文档。ESM 读取脚本相对文件时需从 `import.meta.url` 推导路径。消息内容按 `.type` 收窄，API 结构复用 SDK 类型。模型 ID、价格及 beta 约束按本文档快照理解，实际接入以项目锁定版本为准；不要因示例出现新模型就自行升级。压缩后的完整内容必须回传，拒绝回退也需检查最终停止原因。

| 功能 | 命名空间 | 关键类型 / 调用 |
|---|---|---|
| 用户资料 | 非 beta | `client.userProfiles.create(...)` / `.retrieve(id)` / `.list()`；将返回的资料 ID 作为 `client.messages.create` 的 `user_profile_id`。 |

<a id="installation"></a>
## 安装

```bash
npm install @anthropic-ai/sdk
```

> **ESM 本地文件读取：** ES 模块没有预定义的 `__dirname` / `__filename`，直接使用会抛 `ReferenceError: __dirname is not defined`。相对工作目录可写 `fs.readFileSync("./sample.png")`；相对脚本位置需从 `import.meta.url` 推导，如 `const here = path.dirname(fileURLToPath(import.meta.url))`。ESM `.ts` 中不能直接使用未定义的 `path.join(__dirname, ...)`。

<a id="client-initialization"></a>
## 初始化客户端

```typescript
import Anthropic from "@anthropic-ai/sdk";

// Default - resolves credentials from the environment:
// ANTHROPIC_API_KEY, or ANTHROPIC_AUTH_TOKEN, or an `ant auth login` profile.
// Prefer this for local dev; don't hardcode a key.
const client = new Anthropic();

// Explicit API key (only when you must inject a specific key)
const client = new Anthropic({ apiKey: "your-api-key" });

const client = new Anthropic({ defaultHeaders: { "anthropic-workspace-id": "wrkspc_..." } }); // key not scoped to one workspace
```

---

<a id="basic-message-request"></a>
## 基本消息请求

```typescript
const response = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  messages: [{ role: "user", content: "What is the capital of France?" }],
});
// response.content is ContentBlock[] - a discriminated union. Narrow by .type
// before accessing .text (TypeScript will error on content[0].text without this).
for (const block of response.content) {
  if (block.type === "text") {
    console.log(block.text);
  }
}
```

---

<a id="system-prompts"></a>
## 系统提示词

```typescript
const response = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  system:
    "You are a helpful coding assistant. Always provide examples in Python.",
  messages: [{ role: "user", content: "How do I read a JSON file?" }],
});
```

<a id="mid-conversation-system-messages-model-gated"></a>
### 对话中途的系统消息：取决于模型支持

模式切换、注入状态等操作指令可追加为 `messages` 中的 `{role: "system", ...}`，以保留缓存前缀和操作方权限。它必须紧随 user 消息，或以服务端工具调用结尾的 assistant 消息；必须为最后一条或后接 assistant 轮次，不能位于 `messages[0]`。不支持的模型返回 400：`role 'system' is not supported on this model`。与顶层 `system` 的选择见 `shared/prompt-caching.md`。

```typescript
// No beta header needed - use regular client.messages.create.
const response = await client.messages.create({
  model: MODEL_ID, // must support mid-conversation system messages
  max_tokens: 16000,
  system: [
    { type: "text", text: STABLE_SYSTEM, cache_control: { type: "ephemeral" } },
  ],
  messages: [
    ...history,
    { role: "user", content: userMessage },
    { role: "system", content: "Terse mode enabled - keep responses under 40 words." },
  ],
});
```

---

<a id="vision-images"></a>
## 视觉：图片

### URL

```typescript
const response = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  messages: [
    {
      role: "user",
      content: [
        {
          type: "image",
          source: { type: "url", url: "https://example.com/image.png" },
        },
        { type: "text", text: "Describe this image" },
      ],
    },
  ],
});
```

### Base64

```typescript
import fs from "fs";

const imageData = fs.readFileSync("image.png").toString("base64");

const response = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  messages: [
    {
      role: "user",
      content: [
        {
          type: "image",
          source: { type: "base64", media_type: "image/png", data: imageData },
        },
        { type: "text", text: "What's in this image?" },
      ],
    },
  ],
});
```

---

<a id="prompt-caching"></a>
## 提示词缓存

**缓存按前缀匹配**：前缀中任意字节变化都会使后续缓存失效。放置方式、固定系统提示词、确定工具顺序、易变内容位置和静默失效排查见 `shared/prompt-caching.md`。

<a id="automatic-caching-recommended"></a>
### 自动缓存：推荐

顶层 `cache_control` 自动缓存请求中最后一个可缓存块。

```typescript
const response = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  cache_control: { type: "ephemeral" }, // auto-caches the last cacheable block
  system: "You are an expert on this large document...",
  messages: [{ role: "user", content: "Summarize the key points" }],
});
```

<a id="manual-cache-control"></a>
### 手动控制缓存

需要精细控制时，在指定内容块上添加 `cache_control`。

```typescript
const response = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  system: [
    {
      type: "text",
      text: "You are an expert on this large document...",
      cache_control: { type: "ephemeral" }, // default TTL is 5 minutes
    },
  ],
  messages: [{ role: "user", content: "Summarize the key points" }],
});

// With explicit TTL (time-to-live)
const response2 = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  system: [
    {
      type: "text",
      text: "You are an expert on this large document...",
      cache_control: { type: "ephemeral", ttl: "1h" }, // 1 hour TTL
    },
  ],
  messages: [{ role: "user", content: "Summarize the key points" }],
});
```

<a id="verifying-cache-hits"></a>
### 检查缓存命中

```typescript
console.log(response.usage.cache_creation_input_tokens); // tokens written to cache (~1.25x cost)
console.log(response.usage.cache_read_input_tokens);     // tokens served from cache (~0.1x cost)
console.log(response.usage.input_tokens);                // uncached tokens (full cost)
```

若相同前缀的重复请求一直得到 `cache_read_input_tokens == 0`，需检查系统提示词中的 `Date.now()`、UUID、不稳定的键顺序或变化的工具集合。完整排查表见 `shared/prompt-caching.md`。

---

<a id="extended-thinking"></a>
## 扩展思考

- **Fable / Mythos 5/5.1/5.2、Claude Opus 5.5/5、Opus 4.8/4.7/4.6、Sonnet 4.6：** 使用自适应思考。除 Opus 4.6 / Sonnet 4.6 仅弃用外，其余列出模型均已删除 `budget_tokens`，传入返回 400。
- **Claude Opus 5.5：** 始终思考，省略 `thinking` 或传 `{ type: "adaptive" }` 等效；任意 effort 下 `disabled` 或思考预算均返回 400。深度由 `output_config.effort` 控制，默认 `medium`，而 Opus 5 默认 `high`。
- **Claude Opus 5：** 默认自适应；Opus 4.8/4.7 省略 `thinking` 则不思考。只有 effort 为 `high` 或以下才接受 `disabled`，配 `xhigh` / `max` 返回 400。
- **Claude Haiku 5.5：** 仅支持自适应且默认开启；`budget_tokens` 返回 400。
- **更早模型：** 用 `thinking: {type: "enabled", budget_tokens: N}`，预算至少 1024 且小于 `max_tokens`。

```typescript
// Fable / Mythos 5/5.1/5.2 / Claude Opus 5.5 / Claude Opus 5 / Opus 4.8 / 4.7 / 4.6: adaptive thinking (recommended)
const response = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  thinking: { type: "adaptive", display: "summarized" }, // display opt-in: default is omitted (empty thinking text) on Fable 5/5.1/5.2, Mythos 5/5.1/5.2, Claude Opus 5.5, Claude Opus 5, Opus 4.8/4.7, Claude Sonnet 5.5, and Claude Sonnet 5
  output_config: { effort: "high" }, // low | medium | high | xhigh | max
  messages: [
    { role: "user", content: "Solve this math problem step by step..." },
  ],
});

for (const block of response.content) {
  if (block.type === "thinking") {
    console.log("Thinking:", block.thinking);
  } else if (block.type === "text") {
    console.log("Response:", block.text);
  }
}
```

---

<a id="error-handling"></a>
## 错误处理

使用 SDK 的类型化异常，不能通过匹配错误文本判断错误类型。

```typescript
import Anthropic from "@anthropic-ai/sdk";

try {
  const response = await client.messages.create({...});
} catch (error) {
  if (error instanceof Anthropic.BadRequestError) {
    console.error("Bad request:", error.message);
  } else if (error instanceof Anthropic.AuthenticationError) {
    console.error("Invalid API key");
  } else if (error instanceof Anthropic.RateLimitError) {
    console.error("Rate limited - retry later");
  } else if (error instanceof Anthropic.APIError) {
    console.error(`API error ${error.status}:`, error.message);
  }
}
```

所有异常类继承 `Anthropic.APIError`，提供类型化 `status`；先判断具体异常，再判断通用异常。完整错误码见 [shared/error-codes.md](../../shared/error-codes.md)。

---

<a id="multi-turn-conversations"></a>
## 多轮对话

API 无状态，每次需发送完整对话历史；消息线程例外见 `shared/message-threads.md`。消息数组使用 `Anthropic.MessageParam[]`。

```typescript
const messages: Anthropic.MessageParam[] = [
  { role: "user", content: "My name is Alice." },
  { role: "assistant", content: "Hello Alice! Nice to meet you." },
  { role: "user", content: "What's my name?" },
];

const response = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  messages: messages,
});
```

**规则：**

- 允许相邻同角色消息，API 会合并为同一轮。
- 第一条消息必须为 `user`。
- API 结构使用 `Anthropic.MessageParam`、`Anthropic.Message`、`Anthropic.Tool` 等 SDK 类型，不重复定义等价接口。

---

<a id="compaction-long-conversations"></a>
### 长对话压缩

**Beta，支持 Fable / Mythos 5/5.1/5.2、Claude Opus 5.5/5、Opus 4.8/4.7/4.6、Sonnet 4.6。** 输入达到压缩阈值（默认 150K）时，服务端自动概括早期上下文。后续请求必须回传 `compaction` 块，因此追加完整 `response.content`，不能只保留文本。

```typescript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic();
const messages: Anthropic.Beta.BetaMessageParam[] = [];

async function chat(userMessage: string): Promise<string> {
  messages.push({ role: "user", content: userMessage });

  const response = await client.beta.messages.create({
    betas: ["compact-2026-01-12"],
    model: "claude-opus-5-5",
    max_tokens: 16000,
    messages,
    context_management: {
      edits: [{ type: "compact_20260112" }],
    },
  });

  // Append full content - compaction blocks must be preserved
  messages.push({ role: "assistant", content: response.content });

  const textBlock = response.content.find(
    (b): b is Anthropic.Beta.BetaTextBlock => b.type === "text",
  );
  return textBlock?.text ?? "";
}

// Compaction triggers automatically when context grows large
console.log(await chat("Help me build a Python web scraper"));
console.log(await chat("Add support for JavaScript-rendered pages"));
console.log(await chat("Now add rate limiting and error handling"));
```

---

<a id="stop-reasons"></a>
## 停止原因

`stop_reason` 表示模型停止生成的原因。

| 值 | 含义 |
|---|---|
| `end_turn` | 自然结束回答 |
| `max_tokens` | 达到 `max_tokens` 上限，应增加预算或使用流式请求 |
| `stop_sequence` | 命中自定义停止序列 |
| `tool_use` | 请求调用工具，执行后继续 |
| `pause_turn` | 当前轮暂停，可在代理流程中恢复 |
| `refusal` | 安全规则拒绝，应检查 `stop_details` |

<a id="structured-stop-details"></a>
### 结构化停止详情

`stop_reason == "refusal"` 时，`stop_details` 提供结构化拒绝信息。

```typescript
if (response.stop_reason === "refusal" && response.stop_details) {
  console.log(`Category: ${response.stop_details.category}`); // e.g. "cyber", "bio", "reasoning_extraction", "frontier_llm", or null - see docs for the full set
  console.log(`Explanation: ${response.stop_details.explanation}`);
}
```

### Refusal Fallbacks (Claude Fable 5.2) - opt in by default

Fallbacks are **opt-in**: without them a refused request simply stops. Include the server-side `fallbacks` parameter in `claude-fable-5-2` code by default - on a policy decline the API re-runs the same request on the fallback model inside the same call. A mid-stream decline is billed at normal rates, and the rescue bills at the fallback model's own rates, with cache repricing applied automatically; for a decline before any output, see [How refusals are billed](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback#how-refusals-are-billed).

```typescript
const response = await client.beta.messages.create({
  model: "claude-fable-5-2",
  max_tokens: 16000,
  betas: ["server-side-fallback-2026-07-01"],
  fallbacks: [{ model: "claude-opus-4-8" }],
  messages: [{ role: "user", content: "..." }],
});

// Switch points: one fallback block per model that ran and declined this turn
for (const block of response.content) {
  if (block.type === "fallback") {
    console.log(`${block.from.model} declined; ${block.to.model} continued`);
  }
}

// Served-by signal - covers sticky turns, which carry no fallback block.
// Pair with stop_reason: the fallback model can itself refuse.
const fallbackRan = (response.usage.iterations ?? []).some(
  (entry) => entry.type === "fallback_message",
);
if (fallbackRan && response.stop_reason !== "refusal") {
  console.log(`Served by ${response.model}`);
}
```

A `stop_reason: "refusal"` on the final response means the whole chain refused. This array form takes `server-side-fallback-2026-06-01` or `-2026-07-01`; the `fallbacks: "default"` scalar form needs `-2026-07-01` (see `shared/model-migration.md` -> Migrating to Claude Opus 5 -> New API features). Any other `server-side-fallback-*` value returns a 400. The Batches API rejects the parameter. It is unavailable on Amazon Bedrock, Vertex AI and Microsoft Foundry, and the docs don't list it for Claude Platform on AWS - register the client-side `betaRefusalFallbackMiddleware` on the client there instead. Full semantics (sticky routing, billing, streaming, echoing fallback turns back): `shared/model-migration.md` -> Migrating to Claude Fable 5.1 -> `refusal` stop reason.

---

## Cost Optimization Strategies

### 1. Use Prompt Caching for Repeated Context

```typescript
// Automatic caching (simplest - caches the last cacheable block)
const response = await client.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  cache_control: { type: "ephemeral" },
  system: largeDocumentText, // e.g., 50KB of context
  messages: [{ role: "user", content: "Summarize the key points" }],
});

// First request: full cost
// Subsequent requests: ~90% cheaper for cached portion
```

### 2. Use Token Counting Before Requests

```typescript
const countResponse = await client.messages.countTokens({
  model: "claude-opus-5-5",
  messages: messages,
  system: system,
});

const estimatedInputCost = countResponse.input_tokens * 0.000004; // $4/1M tokens
console.log(`Estimated input cost: $${estimatedInputCost.toFixed(4)}`);
```
