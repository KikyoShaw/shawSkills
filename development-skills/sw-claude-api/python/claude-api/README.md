<a id="claude-api---python"></a>
<a id="claude-apipython"></a>
# Claude API — Python

<!-- 已补充任务阅读指引。 -->

## 使用指引

本页是本语言接入入口，先核依赖、平台、认证和模型，再查消息、内容块、参数、缓存与错误处理。字段和方法按目标版本使用，不从其他 SDK 推断；流式、工具、文件等继续查专题，实际请求遵守运行授权。

详细参数、字段和代码见下文，示例不代表已在本机执行。


<a id="installation"></a>
## 安装

```bash
pip install anthropic
```

<a id="client-initialization"></a>
## 初始化客户端

默认客户端从环境解析 `ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN` 或 `ant auth login` 配置；本地开发优先使用这种方式，避免硬编码密钥。只有确实需要注入指定密钥时才显式传入 `api_key`。未限定到单个工作区的密钥可通过请求头指定工作区。

```python
import anthropic

# Default - resolves credentials from the environment:
# ANTHROPIC_API_KEY, or ANTHROPIC_AUTH_TOKEN, or an `ant auth login` profile.
# Prefer this for local dev; don't hardcode a key.
client = anthropic.Anthropic()

# Explicit API key (only when you must inject a specific key)
client = anthropic.Anthropic(api_key="your-api-key")

client = anthropic.Anthropic(default_headers={"anthropic-workspace-id": "wrkspc_..."})  # key not scoped to one workspace

# Async client
async_client = anthropic.AsyncAnthropic()
```

<a id="client-configuration"></a>
## 客户端配置

<a id="per-request-overrides"></a>
### 单次请求覆盖配置

`with_options()` 为单次调用覆盖配置，不会修改原客户端。

```python
client.with_options(timeout=5.0, max_retries=5).messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello"}],
)
```

<a id="timeouts"></a>
### 超时

默认请求超时为 10 分钟。可传入秒数浮点值，或用 `anthropic.Timeout` 分别设置读、写和连接超时。超时抛出 `anthropic.APITimeoutError`，并按 `max_retries` 重试。

```python
client = anthropic.Anthropic(timeout=20.0)
client = anthropic.Anthropic(
    timeout=anthropic.Timeout(60.0, read=5.0, write=10.0, connect=2.0),
)
```

`anthropic` 1.x 使用 [`httpx2`](https://pypi.org/project/httpx2/)。`anthropic.Timeout` 即 `httpx2.Timeout`；自行导入 HTTP 库时写 `import httpx2 as httpx`。来自 `httpx` 包的 `Timeout`、`Client`、传输器或连接限制对象会被拒绝，或在请求时失败。已有代码的迁移参见 [v1 迁移指南](https://github.com/anthropics/anthropic-sdk-python/blob/main/MIGRATION.md) 和 `/sw-claude-api upgrade python`。

<a id="retries"></a>
### 重试

SDK 对连接错误、408、409、429 和 ≥500 状态自动进行指数退避重试，默认重试 2 次。通过客户端或 `with_options()` 设置 `max_retries`；设为 `0` 可禁用。

<a id="async-performance-aiohttp-backend"></a>
### 异步性能：aiohttp 后端

高并发异步场景可安装 `anthropic[aiohttp]`，并用 `DefaultAioHttpClient` 替换默认 httpx2 后端。

```python
from anthropic import AsyncAnthropic, DefaultAioHttpClient

async with AsyncAnthropic(http_client=DefaultAioHttpClient()) as client:
    ...
```

<a id="custom-http-client-proxy-base-url"></a>
### 自定义 HTTP 客户端：代理和基础 URL

使用 `DefaultHttpxClient` / `DefaultAsyncHttpxClient` 可保留 SDK 的默认超时与连接限制；不要直接传入原始 `httpx2.Client`，也不要传入 `httpx` 包的客户端。

```python
from anthropic import Anthropic, DefaultHttpxClient

client = Anthropic(
    base_url="http://my.test.server.example.com:8083",  # or ANTHROPIC_BASE_URL env var
    http_client=DefaultHttpxClient(proxy="http://my.test.proxy.example.com"),
)
```

<a id="logging"></a>
### 日志

设置 `ANTHROPIC_LOG=debug` 或 `info`，通过标准 `logging` 模块启用 SDK 日志。

<a id="basic-message-request"></a>
## 基本消息请求

`response.content` 是内容块对象列表，可能包含 `TextBlock`、`ThinkingBlock`、`ToolUseBlock` 等；访问 `.text` 前先检查 `.type`。

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[
        {"role": "user", "content": "What is the capital of France?"}
    ]
)
# response.content is a list of content block objects (TextBlock, ThinkingBlock,
# ToolUseBlock, ...). Check .type before accessing .text.
for block in response.content:
    if block.type == "text":
        print(block.text)
```

<a id="system-prompts"></a>
## 系统提示词

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    system="You are a helpful coding assistant. Always provide examples in Python.",
    messages=[{"role": "user", "content": "How do I read a JSON file?"}]
)
```

<a id="mid-conversation-system-messages-model-gated"></a>
### 对话中途的系统消息：取决于模型支持

模式切换、注入状态等中途操作指令可追加为 `messages` 中的 `{"role": "system", ...}`，从而保留缓存前缀和操作方指令权限。它必须紧随用户消息，或以服务端工具调用结尾的 `assistant` 消息；必须是最后一条，或后接 `assistant` 轮次；不能位于 `messages[0]`。不支持的模型返回 400：`role 'system' is not supported on this model`。与顶层 `system` 的选择依据见 `shared/prompt-caching.md`。

```python
response = client.messages.create(
    model=MODEL_ID,  # must support mid-conversation system messages
    max_tokens=16000,
    system=[{"type": "text", "text": STABLE_SYSTEM, "cache_control": {"type": "ephemeral"}}],
    messages=history + [
        {"role": "user", "content": user_message},
        {"role": "system", "content": "Terse mode enabled - keep responses under 40 words."},
    ],
)  # No beta header needed - use regular client.messages.create
```

<a id="vision-images"></a>
## 视觉：图片

<a id="base64"></a>
### Base64

```python
import base64

with open("image.png", "rb") as f:
    image_data = base64.standard_b64encode(f.read()).decode("utf-8")

response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{
        "role": "user",
        "content": [
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/png",
                    "data": image_data
                }
            },
            {"type": "text", "text": "What's in this image?"}
        ]
    }]
)
```

<a id="url"></a>
### URL

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{
        "role": "user",
        "content": [
            {
                "type": "image",
                "source": {
                    "type": "url",
                    "url": "https://example.com/image.png"
                }
            },
            {"type": "text", "text": "Describe this image"}
        ]
    }]
)
```

<a id="prompt-caching"></a>
## 提示词缓存

缓存大段上下文可节省最多约 90% 的相应费用。**缓存按前缀匹配**：前缀中任意字节发生变化，都会使其后的缓存失效。放置方式、固定系统提示词、确定的工具顺序、易变内容的位置和静默失效排查表见 `shared/prompt-caching.md`。

<a id="automatic-caching-recommended"></a>
### 自动缓存：推荐

顶层 `cache_control` 自动缓存请求中最后一个可缓存内容块，无须逐块标注。

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    cache_control={"type": "ephemeral"},  # auto-caches the last cacheable block
    system="You are an expert on this large document...",
    messages=[{"role": "user", "content": "Summarize the key points"}]
)
```

<a id="manual-cache-control"></a>
### 手动控制缓存

需要精细控制时，在指定内容块上添加 `cache_control`。默认 TTL 为 5 分钟，也可显式指定 1 小时。

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    system=[{
        "type": "text",
        "text": "You are an expert on this large document...",
        "cache_control": {"type": "ephemeral"}  # default TTL is 5 minutes
    }],
    messages=[{"role": "user", "content": "Summarize the key points"}]
)

# With explicit TTL (time-to-live)
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    system=[{
        "type": "text",
        "text": "You are an expert on this large document...",
        "cache_control": {"type": "ephemeral", "ttl": "1h"}  # 1 hour TTL
    }],
    messages=[{"role": "user", "content": "Summarize the key points"}]
)
```

<a id="verifying-cache-hits"></a>
### 检查缓存命中

```python
print(response.usage.cache_creation_input_tokens)  # tokens written to cache (~1.25x cost)
print(response.usage.cache_read_input_tokens)      # tokens served from cache (~0.1x cost)
print(response.usage.input_tokens)                 # uncached tokens (full cost)
```

若重复的相同前缀请求始终得到 `cache_read_input_tokens == 0`，需排查系统提示词中的 `datetime.now()`、UUID、未排序的 `json.dumps()` 或变化的工具集合。完整表见 `shared/prompt-caching.md`。

<a id="extended-thinking"></a>
## 扩展思考

- **Fable / Mythos 5/5.1/5.2、Claude Opus 5.5、Claude Opus 5、Opus 4.8、Opus 4.7、Opus 4.6、Sonnet 4.6**：使用自适应思考。`budget_tokens` 在 Fable / Mythos 5/5.1/5.2、Claude Opus 5.5、Claude Opus 5、Opus 4.8/4.7 已移除，传入返回 400；在 Opus 4.6、Sonnet 4.6 已弃用。
- **Claude Opus 5.5**：思考始终开启；省略 `thinking` 或传 `{"type": "adaptive"}` 等效。任意 effort 下 `{"type": "disabled"}` 和思考预算均返回 400。用 `output_config.effort` 控制深度；本模型默认 `medium`，Claude Opus 5 默认 `high`。
- **Claude Opus 5**：默认自适应思考；Opus 4.8/4.7 则在省略 `thinking` 时不启用思考。只有 effort 为 `high` 或更低时才接受 `{"type": "disabled"}`，搭配 `xhigh` / `max` 返回 400。
- **Claude Haiku 5.5**：仅支持自适应思考且默认开启；`budget_tokens` 返回 400。
- **更早模型**：使用 `thinking: {type: "enabled", budget_tokens: N}`，预算至少 1024 且小于 `max_tokens`。

```python
# Fable / Mythos 5/5.1/5.2 / Claude Opus 5.5 / Claude Opus 5 / Opus 4.8 / 4.7 / 4.6: adaptive thinking (recommended)
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    thinking={"type": "adaptive", "display": "summarized"},  # display opt-in: default is omitted (empty thinking text) on Fable 5/5.1/5.2, Mythos 5/5.1/5.2, Claude Opus 5.5, Claude Opus 5, Opus 4.8/4.7, Claude Sonnet 5.5, and Claude Sonnet 5
    output_config={"effort": "high"},  # low | medium | high | xhigh | max
    messages=[{"role": "user", "content": "Solve this step by step..."}]
)

# Access thinking and response
for block in response.content:
    if block.type == "thinking":
        print(f"Thinking: {block.thinking}")
    elif block.type == "text":
        print(f"Response: {block.text}")
```

<a id="error-handling"></a>
## 错误处理

```python
import anthropic

try:
    response = client.messages.create(...)
except anthropic.BadRequestError as e:
    print(f"Bad request: {e.message}")
except anthropic.AuthenticationError:
    print("Invalid API key")
except anthropic.PermissionDeniedError:
    print("API key lacks required permissions")
except anthropic.NotFoundError:
    print("Invalid model or endpoint")
except anthropic.RateLimitError as e:
    retry_after = int(e.response.headers.get("retry-after", "60"))
    print(f"Rate limited. Retry after {retry_after}s.")
except anthropic.APIStatusError as e:
    if e.status_code >= 500:
        print(f"Server error ({e.status_code}). Retry later.")
    else:
        print(f"API error: {e.message}")
except anthropic.APIConnectionError:
    print("Network error. Check internet connection.")
```

<a id="response-helpers"></a>
## 响应辅助接口

所有响应对象都提供来自 `request-id` 响应头的 `_request_id`；向 Anthropic 反馈错误时应记录它。虽然以下划线开头，这仍是公共属性。

```python
message = client.messages.create(...)
print(message._request_id)       # req_018EeWyXxfu5pfWkrYcMdjWG
print(message.to_json())          # serialize the Pydantic model
print(message.to_dict())          # plain dict
```

通过 `.with_raw_response` 读取原始响应头等元数据。

```python
raw = client.messages.with_raw_response.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello"}],
)
print(raw.headers.get("request-id"))
message = raw.parse()  # the Message object messages.create() would have returned
```

<a id="multi-turn-conversations"></a>
## 多轮对话

API 本身无状态，每次须发送完整历史；使用消息线程时参见 `shared/message-threads.md`。

```python
class ConversationManager:
    """Manage multi-turn conversations with the Claude API."""

    def __init__(self, client: anthropic.Anthropic, model: str, system: str = None):
        self.client = client
        self.model = model
        self.system = system
        self.messages = []

    def send(self, user_message: str, **kwargs) -> str:
        """Send a message and get a response."""
        self.messages.append({"role": "user", "content": user_message})

        response = self.client.messages.create(
            model=self.model,
            max_tokens=kwargs.get("max_tokens", 16000),
            system=self.system,
            messages=self.messages,
            **kwargs
        )

        assistant_message = next(
            (b.text for b in response.content if b.type == "text"), ""
        )
        self.messages.append({"role": "assistant", "content": assistant_message})

        return assistant_message

# Usage
conversation = ConversationManager(
    client=anthropic.Anthropic(),
    model="claude-opus-5-5",
    system="You are a helpful assistant."
)

response1 = conversation.send("My name is Alice.")
response2 = conversation.send("What's my name?")  # Claude remembers "Alice"
```

规则：相邻同角色消息允许存在，API 会将其合并为同一轮；第一条消息必须为 `user`。支持的模型允许中途 `role: "system"` 消息，无须 beta 请求头，限制见上文。

<a id="compaction-long-conversations"></a>
### 长对话压缩

**Beta，适用于 Fable / Mythos 5/5.1/5.2、Claude Opus 5.5、Claude Opus 5、Opus 4.8/4.7/4.6 和 Sonnet 4.6。** 输入达到压缩阈值时，服务端自动概括早期上下文；默认阈值为 150K。API 返回的 `compaction` 块必须在后续请求中原样传回，因此追加完整 `response.content`，不能只保留文本。

```python
import anthropic

client = anthropic.Anthropic()
messages = []

def chat(user_message: str) -> str:
    messages.append({"role": "user", "content": user_message})

    response = client.beta.messages.create(
        betas=["compact-2026-01-12"],
        model="claude-opus-5-5",
        max_tokens=16000,
        messages=messages,
        context_management={
            "edits": [{"type": "compact_20260112"}]
        }
    )

    # Append full content - compaction blocks must be preserved
    messages.append({"role": "assistant", "content": response.content})

    return next(block.text for block in response.content if block.type == "text")

# Compaction triggers automatically when context grows large
print(chat("Help me build a Python web scraper"))
print(chat("Add support for JavaScript-rendered pages"))
print(chat("Now add rate limiting and error handling"))
```

<a id="stop-reasons"></a>
## 停止原因

`stop_reason` 表示生成停止的原因。

| 值 | 含义 |
|---|---|
| `end_turn` | Claude 自然结束回答 |
| `max_tokens` | 达到 `max_tokens` 限制；应增加预算或使用流式输出 |
| `stop_sequence` | 命中自定义停止序列 |
| `tool_use` | 需要调用工具；执行后继续 |
| `pause_turn` | 当前轮暂停，可在代理流程中恢复 |
| `refusal` | 因安全规则拒绝；检查 `stop_details` |

<a id="structured-stop-details"></a>
### 结构化停止详情

`stop_reason == "refusal"` 时，`stop_details` 包含结构化拒绝信息。

```python
if response.stop_reason == "refusal" and response.stop_details:
    print(f"Category: {response.stop_details.category}")   # e.g. "cyber", "bio", "reasoning_extraction", "frontier_llm", or None - see docs for the full set
    print(f"Explanation: {response.stop_details.explanation}")
```

<a id="refusal-fallbacks-claude-fable-52---opt-in-by-default"></a>
### Claude Fable 5.2 的拒绝回退：示例默认显式启用

回退必须**主动启用**；未配置时，拒绝会直接结束请求。编写 `claude-fable-5-2` 示例时默认包含服务端 `fallbacks`：遇到策略拒绝，API 在同一调用内改用回退模型重跑相同请求。流中途拒绝按正常费率计费，接续调用按回退模型费率计费，缓存价格自动重算。任何输出前就拒绝的计费口径见[拒绝如何计费](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback#how-refusals-are-billed)。

```python
response = client.beta.messages.create(
    model="claude-fable-5-2",
    max_tokens=16000,
    betas=["server-side-fallback-2026-07-01"],
    fallbacks=[{"model": "claude-opus-4-8"}],
    messages=[{"role": "user", "content": "..."}],
)

# Switch points: one fallback block per model that ran and declined this turn
for block in response.content:
    if block.type == "fallback":
        print(f"{block.from_.model} declined; {block.to.model} continued")

# Served-by signal - covers sticky turns, which carry no fallback block.
# Pair with stop_reason: the fallback model can itself refuse.
fallback_ran = any(
    entry.type == "fallback_message" for entry in response.usage.iterations or []
)
if fallback_ran and response.stop_reason != "refusal":
    print(f"Served by {response.model}")
```

最终响应仍为 `refusal` 表示整条回退链都拒绝。数组形式接受 `server-side-fallback-2026-06-01` 或 `-2026-07-01`；标量 `fallbacks: "default"` 需要 `-2026-07-01`，参见 `shared/model-migration.md` 的 Claude Opus 5 迁移、新 API 功能部分。其他 `server-side-fallback-*` 值返回 400；Batches API 不接受该参数。Amazon Bedrock、Vertex AI、Microsoft Foundry 不提供此功能；文档也未列明 Claude Platform on AWS 支持，应在那里注册客户端 `BetaRefusalFallbackMiddleware`。粘性路由、计费、流式事件和回传回退轮次的完整语义见 `shared/model-migration.md` 的 Claude Fable 5.1 迁移、`refusal` 停止原因部分。

<a id="cost-optimization-strategies"></a>
## 费用优化

<a id="1-use-prompt-caching-for-repeated-context"></a>
### 1. 缓存重复上下文

```python
# Automatic caching (simplest - caches the last cacheable block)
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    cache_control={"type": "ephemeral"},
    system=large_document_text,  # e.g., 50KB of context
    messages=[{"role": "user", "content": "Summarize the key points"}]
)

# First request: full cost
# Subsequent requests: ~90% cheaper for cached portion
```

<a id="2-choose-the-right-model"></a>
### 2. 按任务选择模型

以下保留文档快照的模型与每百万 token 输入/输出价格口径。

```python
# Default to Opus for most tasks
response = client.messages.create(
    model="claude-opus-5-5",  # $4.00/$20.00 per 1M tokens
    max_tokens=16000,
    messages=[{"role": "user", "content": "Explain quantum computing"}]
)

# Use Sonnet for high-volume production workloads
standard_response = client.messages.create(
    model="claude-sonnet-5-5",  # $2.00/$10.00 per 1M tokens
    max_tokens=16000,
    messages=[{"role": "user", "content": "Summarize this document"}]
)

# Use Haiku only for simple, speed-critical tasks
simple_response = client.messages.create(
    model="claude-haiku-5-5",  # $0.10/$0.50 per 1M tokens
    max_tokens=1024,
    output_config={"effort": "low"},
    messages=[{"role": "user", "content": "Classify this as positive or negative"}]
)
```

<a id="3-use-token-counting-before-requests"></a>
### 3. 请求前统计 token

```python
count_response = client.messages.count_tokens(
    model="claude-opus-5-5",
    messages=messages,
    system=system
)

estimated_input_cost = count_response.input_tokens * 0.000004  # $4/1M tokens
print(f"Estimated input cost: ${estimated_input_cost:.4f}")
```
