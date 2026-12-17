<a id="message-batches-api---python"></a>
<a id="message-batches-apipython"></a>
# 批处理 — Python

<!-- 已补充任务阅读指引。 -->

## 使用指引

用于异步批量请求、状态查询和结果收集。按 custom_id 对应结果，分别处理成功、错误、取消与过期；核对平台支持、版本和计费，运行与取消仅在已有授权内进行。

详细参数、字段和代码见下文，示例不代表已在本机执行。


Batches API（`POST /v1/messages/batches`）以标准价格的 50% 异步处理 Messages API 请求。

<a id="key-facts"></a>
## 关键事实

- 每批最多 100,000 个请求或 256 MB。
- 大多数批次在 1 小时内完成，最长 24 小时。
- 结果自创建起可获取 29 天。
- 所有 token 用量费用降低 50%。
- 支持视觉、工具、缓存等大部分 Messages API 功能；批次请求不能设置 `stream`、`speed`、`fallbacks` 或 `max_tokens: 0`。

<a id="create-a-batch"></a>
## 创建批次

```python
import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

client = anthropic.Anthropic()

message_batch = client.messages.batches.create(
    requests=[
        Request(
            custom_id="request-1",
            params=MessageCreateParamsNonStreaming(
                model="claude-opus-5-5",
                max_tokens=16000,
                messages=[{"role": "user", "content": "Summarize climate change impacts"}]
            )
        ),
        Request(
            custom_id="request-2",
            params=MessageCreateParamsNonStreaming(
                model="claude-opus-5-5",
                max_tokens=16000,
                messages=[{"role": "user", "content": "Explain quantum computing basics"}]
            )
        ),
    ]
)

print(f"Batch ID: {message_batch.id}")
print(f"Status: {message_batch.processing_status}")
```

<a id="poll-for-completion"></a>
## 轮询至完成

```python
import time

while True:
    batch = client.messages.batches.retrieve(message_batch.id)
    if batch.processing_status == "ended":
        break
    print(f"Status: {batch.processing_status}, processing: {batch.request_counts.processing}")
    time.sleep(60)

print("Batch complete!")
print(f"Succeeded: {batch.request_counts.succeeded}")
print(f"Errored: {batch.request_counts.errored}")
```

<a id="retrieve-results"></a>
## 获取结果

下面的 `match/case` 语法要求 Python 3.10+；更早版本可改用 `if/elif`。

```python
for result in client.messages.batches.results(message_batch.id):
    match result.result.type:
        case "succeeded":
            msg = result.result.message
            text = next((b.text for b in msg.content if b.type == "text"), "")
            print(f"[{result.custom_id}] {text[:100]}")
        case "errored":
            api_error = result.result.error.error
            if api_error.type == "invalid_request_error":
                print(f"[{result.custom_id}] Validation error - fix request and retry")
            else:
                print(f"[{result.custom_id}] Server error - safe to retry")
        case "canceled":
            print(f"[{result.custom_id}] Canceled")
        case "expired":
            print(f"[{result.custom_id}] Expired - resubmit")
```

<a id="cancel-a-batch"></a>
## 取消批次

```python
cancelled = client.messages.batches.cancel(message_batch.id)
print(f"Status: {cancelled.processing_status}")  # "canceling"
```

<a id="list-batches-auto-pagination"></a>
## 列出批次：自动分页

直接迭代任意 `list()` 的返回值会自动读取全部分页；需要完整结果时不要只读取 `.data`。

```python
for batch in client.messages.batches.list(limit=20):
    print(batch.id, batch.processing_status)
```

手动分页使用 `first_page.has_next_page()`、`first_page.get_next_page()`、`first_page.next_page_info()`；`first_page.data` 仅包含当前页条目，`first_page.last_id` 是游标。

<a id="batch-with-prompt-caching"></a>
## 批次结合提示词缓存

```python
shared_system = [
    {"type": "text", "text": "You are a literary analyst."},
    {
        "type": "text",
        "text": large_document_text,  # Shared across all requests
        "cache_control": {"type": "ephemeral"}
    }
]

message_batch = client.messages.batches.create(
    requests=[
        Request(
            custom_id=f"analysis-{i}",
            params=MessageCreateParamsNonStreaming(
                model="claude-opus-5-5",
                max_tokens=16000,
                system=shared_system,
                messages=[{"role": "user", "content": question}]
            )
        )
        for i, question in enumerate(questions)
    ]
)
```

<a id="full-end-to-end-example"></a>
## 完整流程示例

```python
import anthropic
import time
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

client = anthropic.Anthropic()

# 1. Prepare requests
items_to_classify = [
    "The product quality is excellent!",
    "Terrible customer service, never again.",
    "It's okay, nothing special.",
]

requests = [
    Request(
        custom_id=f"classify-{i}",
        params=MessageCreateParamsNonStreaming(
            model="claude-haiku-5-5",
            # Claude Haiku 5.5 thinks by default, and thinking counts toward max_tokens
            max_tokens=1024,
            output_config={"effort": "low"},
            messages=[{
                "role": "user",
                "content": f"Classify as positive/negative/neutral (one word): {text}"
            }]
        )
    )
    for i, text in enumerate(items_to_classify)
]

# 2. Create batch
batch = client.messages.batches.create(requests=requests)
print(f"Created batch: {batch.id}")

# 3. Wait for completion
while True:
    batch = client.messages.batches.retrieve(batch.id)
    if batch.processing_status == "ended":
        break
    time.sleep(10)

# 4. Collect results
results = {}
for result in client.messages.batches.results(batch.id):
    if result.result.type == "succeeded":
        msg = result.result.message
        results[result.custom_id] = next((b.text for b in msg.content if b.type == "text"), "")

for custom_id, classification in sorted(results.items()):
    print(f"{custom_id}: {classification}")
```
