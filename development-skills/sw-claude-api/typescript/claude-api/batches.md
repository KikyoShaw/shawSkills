<a id="message-batches-api---typescript"></a>
<a id="message-batches-apitypescript"></a>
# 批处理 — TypeScript / JavaScript

<!-- 已补充任务阅读指引。 -->

## 使用指引

用于异步批量请求、状态查询和结果收集。按 custom_id 对应结果，分别处理成功、错误、取消与过期；核对平台支持、版本和计费，运行与取消仅在已有授权内进行。

详细参数、字段和代码见下文，示例不代表已在本机执行。


按创建批次、轮询结束、读取逐项结果、必要时取消的顺序使用。批次以标准 token 价格的 50% 异步处理，最多 100,000 个请求或 256 MB，最长处理 24 小时，结果自创建起保留 29 天。整体结束不代表每项成功，应分别处理成功、错误、取消和到期。批次不能设置 `stream`、`speed`、`fallbacks` 或 `max_tokens: 0`；限额和价格沿用本文档口径，接入前核对项目锁定 SDK。

The Batches API (`POST /v1/messages/batches`) processes Messages API requests asynchronously at 50% of standard prices.

## Key Facts

- Up to 100,000 requests or 256 MB per batch
- Most batches complete within 1 hour; maximum 24 hours
- Results available for 29 days after creation
- 50% cost reduction on all token usage
- Most Messages API features supported (vision, tools, caching, etc.); a batch request can't set `stream`, `speed`, `fallbacks` or `max_tokens: 0`

---

## Create a Batch

```typescript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic();

const messageBatch = await client.messages.batches.create({
  requests: [
    {
      custom_id: "request-1",
      params: {
        model: "claude-opus-5-5",
        max_tokens: 16000,
        messages: [
          { role: "user", content: "Summarize climate change impacts" },
        ],
      },
    },
    {
      custom_id: "request-2",
      params: {
        model: "claude-opus-5-5",
        max_tokens: 16000,
        messages: [
          { role: "user", content: "Explain quantum computing basics" },
        ],
      },
    },
  ],
});

console.log(`Batch ID: ${messageBatch.id}`);
console.log(`Status: ${messageBatch.processing_status}`);
```

---

## Poll for Completion

```typescript
let batch;
while (true) {
  batch = await client.messages.batches.retrieve(messageBatch.id);
  if (batch.processing_status === "ended") break;
  console.log(
    `Status: ${batch.processing_status}, processing: ${batch.request_counts.processing}`,
  );
  await new Promise((resolve) => setTimeout(resolve, 60_000));
}

console.log("Batch complete!");
console.log(`Succeeded: ${batch.request_counts.succeeded}`);
console.log(`Errored: ${batch.request_counts.errored}`);
```

---

## Retrieve Results

```typescript
for await (const result of await client.messages.batches.results(
  messageBatch.id,
)) {
  switch (result.result.type) {
    case "succeeded":
      for (const block of result.result.message.content) {
        if (block.type === "text") {
          console.log(`[${result.custom_id}] ${block.text.slice(0, 100)}`);
        }
      }
      break;
    case "errored": {
      const apiError = result.result.error.error;
      if (apiError.type === "invalid_request_error") {
        console.log(`[${result.custom_id}] Validation error - fix and retry`);
      } else {
        console.log(`[${result.custom_id}] Server error - safe to retry`);
      }
      break;
    }
    case "canceled":
      console.log(`[${result.custom_id}] Canceled`);
      break;
    case "expired":
      console.log(`[${result.custom_id}] Expired - resubmit`);
      break;
  }
}
```

---

## Cancel a Batch

```typescript
const cancelled = await client.messages.batches.cancel(messageBatch.id);
console.log(`Status: ${cancelled.processing_status}`); // "canceling"
```
