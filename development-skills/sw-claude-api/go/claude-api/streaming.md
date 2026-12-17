<a id="streaming---go"></a>
# 流式输出：Go

先完成同目录 README 的客户端初始化，再用 `Messages.NewStreaming` 建立流。通过 `Next()` / `Current()` 遍历事件，按两层联合类型分别识别内容增量与文本增量；循环结束后必须检查 `stream.Err()`。需要最终消息时创建 `anthropic.Message`，逐事件调用 `Accumulate`；流上没有 `GetFinalMessage()`，不能套用其他 SDK 的辅助方法。示例保留原模型和 token 配置，实际接入以项目锁定 `/v2` 模块及对应官方文档为准。

## Streaming

```go
stream := client.Messages.NewStreaming(context.Background(), anthropic.MessageNewParams{
    Model:     "claude-opus-5-5",
    MaxTokens: 64000,
    Messages: []anthropic.MessageParam{
        anthropic.NewUserMessage(anthropic.NewTextBlock("Write a haiku")),
    },
})

for stream.Next() {
    event := stream.Current()
    switch eventVariant := event.AsAny().(type) {
    case anthropic.ContentBlockDeltaEvent:
        switch deltaVariant := eventVariant.Delta.AsAny().(type) {
        case anthropic.TextDelta:
            fmt.Print(deltaVariant.Text)
        }
    }
}
if err := stream.Err(); err != nil {
    log.Fatal(err)
}
```

**Accumulating the final message** (there is no `GetFinalMessage()` on the stream):

```go
stream := client.Messages.NewStreaming(ctx, params)
message := anthropic.Message{}
for stream.Next() {
    message.Accumulate(stream.Current())
}
if err := stream.Err(); err != nil { log.Fatal(err) }
// message.Content now has the complete response
```


---

