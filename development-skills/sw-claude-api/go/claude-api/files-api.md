<a id="files-api---go"></a>
<a id="files-apigo"></a>
# 文件接口 — Go

<!-- 已补充任务阅读指引。 -->

## 使用指引

用于上传、引用、列出、下载及删除文件。先核对目标 SDK 与 API 版本、类型和作用域，使用实际返回的 ID；区分会话副本与原始文件，上传和删除按本次授权执行。

详细参数、字段和代码见下文，示例不代表已在本机执行。


按上传及设置到期时间阅读，上传方法名是 `Upload`，文件输入用 `io.Reader`，通过 `anthropic.File()` 附加文件名和 MIME 类型。Files API 已稳定，但前半旧 beta 示例早于结构变更，不能直接视为新 SDK 的可运行绑定；迁移按 `shared/live-sources.md` 核对。到期示例用稳定 `client.Files`，无 beta 请求头；到期范围为 1 小时至 90 天，上传后不可修改。无到期时 `ExpiresAt` 为零值 `time.Time`；过期引用失败，到期并不保证删除。

## Files API

> **Out of beta.** In current SDKs `client.Beta.Files` has breaking shape changes from previous versions, matching the stable `client.Files` - migrate per the Files API row in `shared/live-sources.md`. Examples below predate this.

Under `client.Beta.Files`. Method is **`Upload`** (NOT `New`/`Create`), params struct is `BetaFileUploadParams`. The `File` field takes an `io.Reader`; use `anthropic.File()` to attach a filename + content-type for the multipart encoding.

```go
f, _ := os.Open("./upload_me.txt")
defer f.Close()

meta, err := client.Beta.Files.Upload(ctx, anthropic.BetaFileUploadParams{
    File:  anthropic.File(f, "upload_me.txt", "text/plain"),
    Betas: []anthropic.AnthropicBeta{anthropic.AnthropicBetaFilesAPI2025_04_14},
})
// meta.ID is the file_id to reference in subsequent message requests
```

Other `Beta.Files` methods: `List`, `Delete`, `Download`, `GetMetadata`.

---

### Set an Expiry

`ExpiresInSeconds` sets when a file expires: a whole number of seconds from 3,600 (1 hour) to 7,776,000 (90 days), counted from the upload. It can't be changed later.

```go
report, err := os.Open("report.pdf")
if err != nil {
    log.Fatal(err)
}
defer report.Close()

temporary, err := client.Files.Upload(ctx, anthropic.FileUploadParams{
    File:             anthropic.File(report, "report.pdf", "application/pdf"),
    ExpiresInSeconds: anthropic.Int(86400),
})
if err != nil {
    log.Fatal(err)
}
fmt.Println(temporary.ID, temporary.ExpiresAt)
```

`ExpiresAt` is the zero `time.Time` for a file with no expiry. Use `client.Files` with no beta header, as here: requests that send `files-api-2025-04-14` don't get this field back. A message that references an expired file fails. Expiry isn't a guaranteed-deletion control: before relying on it for data handling, read File expiration in `https://platform.claude.com/docs/en/build-with-claude/files.md`.
