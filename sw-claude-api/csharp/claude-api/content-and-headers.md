<a id="content-blocks-and-http-details---c"></a>
# 内容块与 HTTP 细节：C#

按图片输入、文档引用、搜索结果、中途系统消息、请求头和响应头阅读；除搜索结果片段外，示例按完整 `Program.cs` 组织。`Content` 使用具体 `List<ContentBlockParam>`，引用联合类型须收窄并处理空值。请求头配置在 `ClientOptions.ExtraHeaders` 或 `WithOptions` 副本，不能直接设客户端属性；响应头从 `WithRawResponse` 获取，再 `Deserialize()` 为消息。中途系统消息的位置和 beta 类型有要求，接入时核对锁定 SDK 与模型支持，不能从其他语言推断绑定。

Each sample below is a complete `Program.cs`, except the search result snippet.

## Vision

`Content` takes a `List<ContentBlockParam>`; a bare `[...]` there is error CS9174. An image's `Source` is a `Base64ImageSource`, a `UrlImageSource`, or a `FileImageSource` (a Files API id).

```csharp
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Anthropic;
using Anthropic.Models.Messages;

AnthropicClient client = new();

string imageData = Convert.ToBase64String(File.ReadAllBytes("chart.png"));

var response = await client.Messages.Create(new MessageCreateParams
{
    Model = "claude-opus-5-5",
    MaxTokens = 1024,
    Messages =
    [
        new UserMessageParam
        {
            Content = new List<ContentBlockParam>
            {
                new ImageBlockParam { Source = new Base64ImageSource { Data = imageData, MediaType = MediaType.ImagePng } },
                new ImageBlockParam { Source = new UrlImageSource { Url = "https://example.com/chart.jpg" } },
                new TextBlockParam { Text = "What is in these images?" },
            },
        },
    ],
});

foreach (var text in response.Content.Select(b => b.Value).OfType<TextBlock>())
{
    Console.WriteLine(text.Text);
}
```

## Citations

Turn citations on per document with `Citations = new CitationsConfigParam { Enabled = true }`. `TextBlock.Citations` is null when a block cites nothing. Each entry is a `TextCitation` union: switch on `.Value`, or call `TryPickCitationCharLocation`, `TryPickCitationPageLocation`, `TryPickCitationContentBlockLocation`, `TryPickCitationsSearchResultLocation`, or `TryPickCitationsWebSearchResultLocation`. The last two have `Citations` in the plural.

```csharp
using System;
using System.Collections.Generic;
using Anthropic;
using Anthropic.Models.Messages;

AnthropicClient client = new();

var response = await client.Messages.Create(new MessageCreateParams
{
    Model = "claude-opus-5-5",
    MaxTokens = 1024,
    Messages =
    [
        new UserMessageParam
        {
            Content = new List<ContentBlockParam>
            {
                new DocumentBlockParam
                {
                    Source = new PlainTextSource("The grass is green. The sky is blue."),
                    Title = "My Document",
                    Citations = new CitationsConfigParam { Enabled = true },
                },
                new TextBlockParam { Text = "What color is the grass?" },
            },
        },
    ],
});

foreach (var block in response.Content)
{
    if (!block.TryPickText(out var text)) continue;
    Console.WriteLine(text.Text);

    foreach (var citation in text.Citations ?? [])
    {
        switch (citation.Value)
        {
            case CitationCharLocation c:       // plain text documents
                Console.WriteLine($"{c.CitedText} (chars {c.StartCharIndex}-{c.EndCharIndex})");
                break;
            case CitationPageLocation p:       // PDFs
                Console.WriteLine($"{p.CitedText} (pages {p.StartPageNumber}-{p.EndPageNumber})");
                break;
            case CitationContentBlockLocation b:   // custom content documents
                Console.WriteLine($"{b.CitedText} (blocks {b.StartBlockIndex}-{b.EndBlockIndex})");
                break;
            case CitationsSearchResultLocation s:  // search_result blocks
                Console.WriteLine($"{s.CitedText} ({s.Source})");
                break;
        }
    }
}
```

A search result goes in the same `List<ContentBlockParam>`:

```csharp
new SearchResultBlockParam
{
    Source = "https://docs.example.com/api",
    Title = "API Reference",
    Content = [new() { Text = "Rate limit: 1000 requests per hour." }],
    Citations = new() { Enabled = true },
},
```

## Mid-conversation system messages

Add a `SystemMessageParam` to `Messages` right after a user message, as the last entry or followed by an assistant turn, and leave `System` as it was. The beta path uses `BetaSystemMessageParam`.

```csharp
using System;
using System.Collections.Generic;
using System.Linq;
using Anthropic;
using Anthropic.Models.Messages;

AnthropicClient client = new();

List<MessageParam> messages = [new UserMessageParam { Content = "Review process() in utils.py." }];
var first = await client.Messages.Create(new MessageCreateParams
{
    Model = "claude-opus-5-5", MaxTokens = 1024, System = "You are a code reviewer.", Messages = messages,
});

messages.Add(new AssistantMessageParam { Content = first.Content.Select(b => new ContentBlockParam(b.Json)).ToList() });
messages.Add(new UserMessageParam { Content = "Now review the calling code." });
messages.Add(new SystemMessageParam { Content = "From now on, include type annotations." });

var second = await client.Messages.Create(new MessageCreateParams
{
    Model = "claude-opus-5-5", MaxTokens = 1024, System = "You are a code reviewer.", Messages = messages,
});
Console.WriteLine(second.ID);
```

## Request headers

`ClientOptions.ExtraHeaders` sends a header on every request, and `WithOptions` does the same on a copy of the client. `new AnthropicClient { ExtraHeaders = ... }` doesn't compile. With an API key, setting `ANTHROPIC_WORKSPACE_ID` sends no header.

```csharp
using System;
using System.Collections.Generic;
using Anthropic;
using Anthropic.Core;
using Anthropic.Models.Messages;

// Every request from this client:
AnthropicClient client = new(new ClientOptions
{
    ExtraHeaders = new Dictionary<string, string> { ["anthropic-workspace-id"] = "wrkspc_..." },
});

// A copy with other headers; the original client is unchanged:
var otherWorkspace = client.WithOptions(options => options with
{
    ExtraHeaders = new Dictionary<string, string> { ["anthropic-workspace-id"] = "wrkspc_other" },
});

var message = await otherWorkspace.Messages.Create(new MessageCreateParams
{
    Model = "claude-opus-5-5",
    MaxTokens = 1024,
    Messages = [new UserMessageParam { Content = "Hello" }],
});
Console.WriteLine(message.ID);
```

## Response headers

Put `WithRawResponse` after the client to get the HTTP response, then `Deserialize()` for the usual object. Rate limit headers are named `anthropic-ratelimit-*`, and the request id is on `RequestID`.

```csharp
using System;
using Anthropic;
using Anthropic.Models.Messages;

AnthropicClient client = new();

using var response = await client.WithRawResponse.Messages.Create(new MessageCreateParams
{
    Model = "claude-opus-5-5",
    MaxTokens = 1024,
    Messages = [new UserMessageParam { Content = "Hello" }],
});

if (response.TryGetHeaderValues("anthropic-ratelimit-requests-remaining", out var values))
{
    Console.WriteLine(string.Join(", ", values));
}
Console.WriteLine(response.RequestID);

Message message = await response.Deserialize();
Console.WriteLine(message.ID);
```
