<a id="files-api---python"></a>
<a id="files-apipython"></a>
# 文件接口 — Python

<!-- 已补充任务阅读指引。 -->

## 使用指引

用于上传、引用、列出、下载及删除文件。先核对目标 SDK 与 API 版本、类型和作用域，使用实际返回的 ID；区分会话副本与原始文件，上传和删除按本次授权执行。

详细参数、字段和代码见下文，示例不代表已在本机执行。


Files API 上传供 Messages API 使用的文件。内容块通过 `file_id` 引用，多个请求可复用同一文件，避免重复上传。

**版本前提：** Files API 已结束 beta。文档快照对应的新 SDK 中，`client.beta.files` 的结构有破坏性变化，并与稳定入口 `client.files` 对齐；按 `shared/live-sources.md` 的 Files API 条目迁移。下方多数示例早于这一变化，不能直接视为新结构的可运行示例；到期时间示例使用稳定入口。

<a id="key-facts"></a>
## 关键事实

- 单文件最大 500 MB，组织总存储 1 TB。
- 文件保留至删除，或到达可选的到期时间。
- 上传、列出、删除等文件操作免费；消息中使用的内容按输入 token 计费。
- Amazon Bedrock 和 Google Vertex AI 不提供此 API。

<a id="upload-a-file"></a>
## 上传文件

`file` 接受 `(filename, content, content_type)` 元组、`pathlib.Path` / 任意 `PathLike`，或打开的二进制文件对象。路径由 SDK 读取；配合 `AsyncAnthropic` 时异步安全。

```python
import anthropic
from pathlib import Path

client = anthropic.Anthropic()

uploaded = client.beta.files.upload(
    file=("report.pdf", open("report.pdf", "rb"), "application/pdf"),
)
# or: client.beta.files.upload(file=Path("report.pdf"))
print(f"File ID: {uploaded.id}")
print(f"Size: {uploaded.size_bytes} bytes")
```

<a id="set-an-expiry"></a>
### 设置到期时间

`expires_in_seconds` 为从上传时起算的整数秒数，范围 3,600（1 小时）至 7,776,000（90 天）；上传后不能修改。

```python
temporary = client.files.upload(
    file=Path("report.pdf"),
    expires_in_seconds=86400,
)
print(f"Expires at: {temporary.expires_at}")
```

无到期时间时 `expires_at` 为 `None`。如本例使用不带 beta 请求头的 `client.files`；发送 `files-api-2025-04-14` 的请求不会返回此字段。引用已到期文件的消息会失败。到期不等于保证删除：用于数据处理控制前，先读 `https://platform.claude.com/docs/en/build-with-claude/files.md` 的文件到期部分。

<a id="use-a-file-in-messages"></a>
## 在消息中使用文件

<a id="pdf--text-document"></a>
### PDF / 文本文档

```python
response = client.beta.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Summarize the key findings in this report."},
            {
                "type": "document",
                "source": {"type": "file", "file_id": uploaded.id},
                "title": "Q4 Report",           # optional
                "citations": {"enabled": True}   # optional, enables citations
            }
        ]
    }],
    betas=["files-api-2025-04-14"],
)
for block in response.content:
    if block.type == "text":
        print(block.text)
```

<a id="image"></a>
### 图片

```python
image_file = client.beta.files.upload(
    file=("photo.png", open("photo.png", "rb"), "image/png"),
)

response = client.beta.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "What's in this image?"},
            {
                "type": "image",
                "source": {"type": "file", "file_id": image_file.id}
            }
        ]
    }],
    betas=["files-api-2025-04-14"],
)
```

<a id="manage-files"></a>
## 管理文件

<a id="list-files"></a>
### 列出文件

直接迭代返回值会自动分页；`.data` 仅包含当前首屏页。

```python
for f in client.beta.files.list():
    print(f"{f.id}: {f.filename} ({f.size_bytes} bytes)")
```

<a id="get-file-metadata"></a>
### 获取文件元数据

```python
file_info = client.beta.files.retrieve_metadata("file_011CNha8iCJcU1wXNR6q4V8w")
print(f"Filename: {file_info.filename}")
print(f"MIME type: {file_info.mime_type}")
```

<a id="delete-a-file"></a>
### 删除文件

```python
client.beta.files.delete("file_011CNha8iCJcU1wXNR6q4V8w")
```

<a id="download-a-file"></a>
### 下载文件

只可下载代码执行工具或技能创建的文件，不能下载用户上传的文件。

```python
file_content = client.beta.files.download("file_011CNha8iCJcU1wXNR6q4V8w")
file_content.write_to_file("output.txt")
```

需要在内存读取时，字节使用 `file_content.read()`，文本使用 `file_content.text()`；两者都是方法。

<a id="full-end-to-end-example"></a>
## 完整流程示例

上传一次文档，然后通过同一 `file_id` 连续提问，结束后删除。

```python
import anthropic

client = anthropic.Anthropic()

# 1. Upload once
uploaded = client.beta.files.upload(
    file=("contract.pdf", open("contract.pdf", "rb"), "application/pdf"),
)
print(f"Uploaded: {uploaded.id}")

# 2. Ask multiple questions using the same file_id
questions = [
    "What are the key terms and conditions?",
    "What is the termination clause?",
    "Summarize the payment schedule.",
]

for question in questions:
    response = client.beta.messages.create(
        model="claude-opus-5-5",
        max_tokens=16000,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": question},
                {
                    "type": "document",
                    "source": {"type": "file", "file_id": uploaded.id}
                }
            ]
        }],
        betas=["files-api-2025-04-14"],
    )
    print(f"\nQ: {question}")
    text = next((b.text for b in response.content if b.type == "text"), "")
    print(f"A: {text[:200]}")

# 3. Clean up when done
client.beta.files.delete(uploaded.id)
```
