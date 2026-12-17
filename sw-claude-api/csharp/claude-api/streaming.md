<a id="streaming---c"></a>
# 流式输出：C#

先完成同目录 README 的客户端初始化，再通过 `client.Messages.CreateStreaming(parameters)` 异步遍历事件。事件是联合类型，应先用 `TryPickContentBlockDelta` 收窄，再读取文本增量，不能直接访问未知变体。事件方法名省略 `Message` / `Raw` 前缀：结束事件使用 `TryPickStop`，不存在 `TryPickMessageStop`。本页仅提供基础文本流示例，更多内容类型和工具流行为按锁定 SDK 的对应官方文档确认；示例模型与 token 参数不代表升级要求。

## Streaming

```csharp
using Anthropic.Models.Messages;

var parameters = new MessageCreateParams
{
    Model = "claude-opus-5-5",
    MaxTokens = 64000,
    Messages = [new UserMessageParam { Content = "Write a haiku" }]
};

await foreach (RawMessageStreamEvent streamEvent in client.Messages.CreateStreaming(parameters))
{
    if (streamEvent.TryPickContentBlockDelta(out var delta) &&
        delta.Delta.TryPickText(out var text))
    {
        Console.Write(text.Text);
    }
}
```

**`RawMessageStreamEvent` TryPick methods** (naming drops the `Message`/`Raw` prefix): `TryPickStart`, `TryPickDelta`, `TryPickStop`, `TryPickContentBlockStart`, `TryPickContentBlockDelta`, `TryPickContentBlockStop`. There is no `TryPickMessageStop` - use `TryPickStop`.

---

