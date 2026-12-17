<a id="files-api---c"></a>
<a id="files-apic"></a>
# 文件接口 — C#

<!-- 已补充任务阅读指引。 -->

## 使用指引

用于上传、引用、列出、下载及删除文件。先核对目标 SDK 与 API 版本、类型和作用域，使用实际返回的 ID；区分会话副本与原始文件，上传和删除按本次授权执行。

详细参数、字段和代码见下文，示例不代表已在本机执行。


按上传、以文件 ID 引用文档、下载及设置到期时间阅读。稳定入口为 `client.Files`，无须 beta 请求头；`client.Beta.Files` 在文档对应新 SDK 中存在结构破坏性变更，迁移先查 `shared/live-sources.md`。用 `BinaryContent` 显式设置文件名和类型，下载响应通过 `ReadAsStream()` / `ReadAsString()` 读取。到期秒数只能上传时设置，范围 1 小时至 90 天；到期引用会失败，且到期并不保证删除。实际绑定以锁定 NuGet 版本为准。

## Files API

> **Out of beta.** Use `client.Files` with no beta header. In current SDKs `client.Beta.Files` has breaking shape changes from previous versions, matching the stable `client.Files` - migrate per the Files API row in `shared/live-sources.md`.

Files live under `client.Files` (namespace `Anthropic.Models.Files`). `BinaryContent` implicit-converts from `Stream` and `byte[]`; build one yourself, as below, to set the file name and content type.

```csharp
using System;
using System.Collections.Generic;
using System.IO;
using Anthropic;
using Anthropic.Core;
using Anthropic.Models.Files;
using Anthropic.Models.Messages;

AnthropicClient client = new();

FileMetadata meta = await client.Files.Upload(new FileUploadParams
{
    File = new BinaryContent
    {
        Stream = File.OpenRead("doc.pdf"),
        FileName = "doc.pdf",
        ContentType = new("application/pdf"),
    },
});

var message = await client.Messages.Create(new MessageCreateParams
{
    Model = "claude-opus-5-5",
    MaxTokens = 1024,
    Messages =
    [
        new UserMessageParam
        {
            Content = new List<ContentBlockParam>
            {
                new DocumentBlockParam { Source = new FileDocumentSource { FileID = meta.ID } },
                new TextBlockParam { Text = "Summarize this document." },
            },
        },
    ],
});
Console.WriteLine(message.ID);
```

`Download` returns an `HttpResponse`: read it with `ReadAsStream()` or `ReadAsString()`.

```csharp
using System.IO;
using Anthropic;

AnthropicClient client = new();

using var download = await client.Files.Download("file_011CNha8iCJcU1wXNR6q4V8w");
await using Stream body = await download.ReadAsStream();
await using FileStream target = File.Create("output.csv");
await body.CopyToAsync(target);
```

### Set an expiry

`ExpiresInSeconds` sets when a file expires: a whole number of seconds from 3,600 (1 hour) to 7,776,000 (90 days), counted from the upload. It can't be changed later.

```csharp
using System;
using System.IO;
using Anthropic;
using Anthropic.Core;
using Anthropic.Models.Files;

AnthropicClient client = new();

FileMetadata temporary = await client.Files.Upload(new FileUploadParams
{
    File = new BinaryContent
    {
        Stream = File.OpenRead("doc.pdf"),
        FileName = "doc.pdf",
        ContentType = new("application/pdf"),
    },
    ExpiresInSeconds = 86400,
});
Console.WriteLine($"{temporary.ID} {temporary.ExpiresAt}");
```

`ExpiresAt` is `null` for a file with no expiry. Use `client.Files` with no beta header, as here: requests that send `files-api-2025-04-14` don't get this field back. A message that references an expired file fails. Expiry isn't a guaranteed-deletion control: before relying on it for data handling, read File expiration in `https://platform.claude.com/docs/en/build-with-claude/files.md`.

---
