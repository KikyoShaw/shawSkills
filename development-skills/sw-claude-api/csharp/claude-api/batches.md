<a id="message-batches---c"></a>
# 消息批次：C#

本页演示创建批次、轮询 `ProcessingStatus` 至 `ended`、再逐项读取结果的完整顺序。使用 `Anthropic.Models.Messages.Batches` 类型和 `client.Messages.Batches` 非 beta 入口。结果方法是 `ResultsStreaming`，不存在 `Results`；返回顺序不固定，应通过 `CustomID` 对应输入。除成功与错误外，还应处理 `TryPickCanceled` 和 `TryPickExpired`。示例模型和参数按本文档适用版本理解，项目接入以锁定 NuGet 包及对应官方批次文档为准。

## Message Batches API

```csharp
using System;
using System.Linq;
using System.Threading.Tasks;
using Anthropic;
using Anthropic.Models.Messages;
using Anthropic.Models.Messages.Batches;

AnthropicClient client = new();

var batch = await client.Messages.Batches.Create(new BatchCreateParams
{
    Requests =
    [
        new()
        {
            CustomID = "req-1",
            Params = new()
            {
                Model = "claude-opus-5-5",
                MaxTokens = 1024,
                Messages = [new UserMessageParam { Content = "Hello" }],
            },
        },
    ],
});

while (batch.ProcessingStatus != "ended")
{
    await Task.Delay(TimeSpan.FromSeconds(60));
    batch = await client.Messages.Batches.Retrieve(batch.ID);
}

// The results method is ResultsStreaming; there is no Results. Results can come in any order.
await foreach (var item in client.Messages.Batches.ResultsStreaming(batch.ID))
{
    if (item.Result.TryPickSucceeded(out var ok))
    {
        foreach (var text in ok.Message.Content.Select(b => b.Value).OfType<TextBlock>())
        {
            Console.WriteLine($"{item.CustomID}: {text.Text}");
        }
    }
    else if (item.Result.TryPickErrored(out var failed))
    {
        Console.WriteLine($"{item.CustomID}: {failed.Error.Error.Type.Raw()}");
    }
}
```

`item.Result` also has `TryPickCanceled` and `TryPickExpired`.
