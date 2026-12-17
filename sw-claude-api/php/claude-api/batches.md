<a id="message-batches---php"></a>
# 批处理 — PHP

<!-- 已补充任务阅读指引。 -->

## 使用指引

用于异步批量请求、状态查询和结果收集。按 custom_id 对应结果，分别处理成功、错误、取消与过期；核对平台支持、版本和计费，运行与取消仅在已有授权内进行。

详细参数、字段和代码见下文，示例不代表已在本机执行。


## Message Batches API

```php
$batch = $client->messages->batches->create(requests: [
    ['customID' => 'req-1', 'params' => ['model' => 'claude-opus-5-5', 'maxTokens' => 1024, 'messages' => [...]]],
    ['customID' => 'req-2', 'params' => [...]],
]);
// Poll $client->messages->batches->retrieve($batch->id) until processingStatus === 'ended'.

foreach ($client->messages->batches->resultsStream($batch->id) as $entry) {
    if ($entry->result->type === 'succeeded') {  // or 'errored', 'canceled', 'expired'
        echo $entry->customID, ': ', $entry->result->message->stopReason, "\n";
    }
}
```

Write the key as `customID` or `custom_id`. `customId` goes out as written, so the request has no `custom_id`. The property on a result is `customID`. Results arrive in any order, so match them on `$entry->customID`. `resultsStream()` is the only results method; `results()` doesn't exist. `->beta->messages->batches` has the same names, and takes `betas:` on both `create()` and `resultsStream()`.

---

