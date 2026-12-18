# CLI、Azure 后端与 Python API 对照

用于在 CLI 与 Python 配置间对照。以下为未执行的教学片段，参数以实际安装版为准；依赖见 [可选功能](../ecosystem/optional-features.md)。DI、CU 和视觉 OCR 是不同分支，每次先选择实际需要的后端。

| 用户意图 | CLI | Python API 片段 |
|---|---|---|
| DI 处理 PDF 或扫描件 | `markitdown f.pdf -d -e "$DOCINTEL_ENDPOINT"` | `MarkItDown(docintel_endpoint=endpoint)` |
| CU 按类型选择 analyzer | `markitdown f.pdf --use-cu --cu-endpoint "$CU_ENDPOINT"` | `MarkItDown(cu_endpoint=endpoint)` |
| CU 指定 analyzer | 加 `--cu-analyzer my-analyzer` | 加 `cu_analyzer_id="my-analyzer"` |
| CU 限制文件类型 | 加 `--cu-file-types pdf,jpeg` | `cu_file_types` 使用安装版支持的枚举列表 |
| 显式 DI 凭据 | 资料中的 CLI 无直接传 key 选项 | 加 `docintel_credential=credential` |
| 显式 CU 凭据 | 资料中的 CLI 无直接传 key 选项 | 加 `cu_credential=credential` |

表中 `endpoint`、`credential` 是调用方已准备的对象，不是自动读取的环境变量。若选 key 凭据，`AzureKeyCredential` 来自 `azure.core.credentials`；若使用默认凭据链，需核对对应 SDK 的身份配置，不以“已登录”推定访问成功。

## 端点与输入范围

```text
Document Intelligence: https://<resource>.cognitiveservices.azure.com/
Content Understanding: https://<resource>.services.ai.azure.com/
```

这些是端点形态占位，实际资源、区域、API 版本、类型及 analyzer 支持需另行核实。指定类型仅限定该后端的适用范围，不保证其余输入可转换或离线。CLI 每次一个输入，批量需逐文件调用，不能直接传 `mixed/*`。

DI/CU 会向所配置服务发送受支持的输入内容，可能产生费用。选择本地文件路径并不改变这一点。CLI 的 `-d` 与 `--use-cu` 互斥；Python 也应只配置一个，不推测同时配置的覆盖次序。

## 转用 Python 的场景

- 显式凭据、`docintel_api_version` 等后端配置。
- `llm_client`、`llm_model`、`llm_prompt`：图像描述或已安装 OCR 插件的配置，见 [OCR 包装](../ocr.md) 与 [客户端协议](../backends/compatible-clients.md)。
- DOCX 的 `style_map` 或工具路径 `exiftool_path`。

CLI 资料不含 `--llm-client` / `--llm-model`。完整参数见 [CLI 契约](../cli/cheatsheet.md)，Python 字段见 [API 契约](../api/python-api.md)，配置教学见 [Azure 示例](../../examples/azure/azure-backends.md)。