<a id="files-api---typescript"></a>
<a id="files-apitypescript"></a>
# 文件接口 — TypeScript / JavaScript

<!-- 已补充任务阅读指引。 -->

## 使用指引

用于上传、引用、列出、下载及删除文件。先核对目标 SDK 与 API 版本、类型和作用域，使用实际返回的 ID；区分会话副本与原始文件，上传和删除按本次授权执行。

详细参数、字段和代码见下文，示例不代表已在本机执行。


用于上传并以 `file_id` 复用消息文件，按上传、消息引用、列出、元数据、删除和下载阅读。单文件上限 500 MB，组织存储 1 TB；文件操作免费，消息内容按输入 token 计费；Bedrock / Vertex AI 不支持。关键版本前提：Files API 已稳定，但下方多数示例早于客户端结构变更，beta 入口不能视为新 SDK 的直接运行示例，须按 `shared/live-sources.md` 核对。到期时间不可后改，也不保证删除；过期引用会失败。

The Files API uploads files for use in Messages API requests. Reference files via `file_id` in content blocks, avoiding re-uploads across multiple API calls.

The Files API is out of beta. In current SDKs `client.beta.files` has breaking shape changes from previous versions, matching the stable `client.files` - migrate per the Files API row in `shared/live-sources.md`. Examples below predate this.

## Key Facts

- Maximum file size: 500 MB
- Total storage: 1 TB per organization
- Files persist until deleted or until their optional expiry
- File operations (upload, list, delete) are free; content used in messages is billed as input tokens
- Not available on Amazon Bedrock or Google Vertex AI

---

## Upload a File

```typescript
import Anthropic, { toFile } from "@anthropic-ai/sdk";
import fs from "fs";

const client = new Anthropic();

const uploaded = await client.beta.files.upload({
  file: await toFile(fs.createReadStream("report.pdf"), undefined, {
    type: "application/pdf",
  }),
  betas: ["files-api-2025-04-14"],
});

console.log(`File ID: ${uploaded.id}`);
console.log(`Size: ${uploaded.size_bytes} bytes`);
```

### Set an Expiry

`expires_in_seconds` sets when a file expires: a whole number of seconds from 3,600 (1 hour) to 7,776,000 (90 days), counted from the upload. It can't be changed later.

```typescript
const temporary = await client.files.upload({
  file: await toFile(fs.createReadStream("report.pdf"), undefined, {
    type: "application/pdf",
  }),
  expires_in_seconds: 86400,
});
console.log(`Expires at: ${temporary.expires_at}`);
```

`expires_at` is `null` for a file with no expiry. Use `client.files` with no beta header, as here: requests that send `files-api-2025-04-14` don't get this field back. A message that references an expired file fails. Expiry isn't a guaranteed-deletion control: before relying on it for data handling, read File expiration in `https://platform.claude.com/docs/en/build-with-claude/files.md`.

---

## Use a File in Messages

### PDF / Text Document

```typescript
const response = await client.beta.messages.create({
  model: "claude-opus-5-5",
  max_tokens: 16000,
  messages: [
    {
      role: "user",
      content: [
        { type: "text", text: "Summarize the key findings in this report." },
        {
          type: "document",
          source: { type: "file", file_id: uploaded.id },
          title: "Q4 Report",
          citations: { enabled: true },
        },
      ],
    },
  ],
  betas: ["files-api-2025-04-14"],
});

for (const block of response.content) {
  if (block.type === "text") console.log(block.text);
}
```

---

## Manage Files

### List Files

```typescript
const files = await client.beta.files.list({
  betas: ["files-api-2025-04-14"],
});
for (const f of files.data) {
  console.log(`${f.id}: ${f.filename} (${f.size_bytes} bytes)`);
}
```

### Get File Metadata

```typescript
const meta = await client.files.retrieveMetadata("file_011CNha8iCJcU1wXNR6q4V8w");
console.log(meta.filename, meta.size_bytes);
```

### Delete a File

```typescript
await client.beta.files.delete("file_011CNha8iCJcU1wXNR6q4V8w", {
  betas: ["files-api-2025-04-14"],
});
```

### Download a File

```typescript
const response = await client.beta.files.download(
  "file_011CNha8iCJcU1wXNR6q4V8w",
  { betas: ["files-api-2025-04-14"] },
);
const content = Buffer.from(await response.arrayBuffer());
await fs.promises.writeFile("output.txt", content);
```
