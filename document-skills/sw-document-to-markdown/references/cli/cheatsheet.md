# CLI 参数与输入输出

用于组装命令、stdin、插件或 Azure CLI 分支时读取。以下为离线参数资料；实际安装版的帮助或源码优先。命令都是教学，只有当前任务已授权执行时才运行。

## 参数

| 短参 | 长参 | 含义 |
|---|---|---|
| `-v` | `--version` | 显示版本后退出 |
| `-o` | `--output FILE` | 写入指定文件，未指定时 stdout |
| `-x` | `--extension EXT` | 格式提示，如 `pdf` |
| `-m` | `--mime-type MIME` | MIME 提示，如 `application/pdf` |
| `-c` | `--charset CSET` | 编码提示，如 `utf-8` |
| `-d` | `--use-docintel` | Azure Document Intelligence |
| `-e` | `--endpoint URL` | DI 端点，与 `-d` 配套 |
| | `--use-cu` / `--use-content-understanding` | Azure Content Understanding |
| | `--cu-endpoint URL` | CU 端点 |
| | `--cu-analyzer ID` | 自定义 analyzer |
| | `--cu-file-types TYPES` | 逗号分隔类型，需匹配安装版枚举 |
| `-p` | `--use-plugins` | 启用已安装的第三方插件 |
| | `--list-plugins` | 列出插件后退出，不执行转换 |
| | `--keep-data-uris` | 保留内嵌 data URI，可能显著增大输出 |

资料基线不含 `-i/--input`、`--llm-client`、`--llm-model`。不能因示例想用某参数就认定它存在。视觉 OCR 使用 [Python 包装](../ocr.md)，仅 `-p` 不足以配置客户端。

## 教学：单输入、stdin 与管道

```bash
markitdown report.pdf -o report.md
markitdown -x pdf -o report.md < report.pdf
markitdown -m application/pdf < blob
markitdown report.pdf --keep-data-uris -o report-with-images.md
markitdown --list-plugins
```

CLI 每次接受一个输入；不把 `folder/*` 或目录名当批量接口。stdin 缺少文件名时建议提供类型提示，具体识别能力依格式与版本而定。二进制管道需保留字节，尤其注意不同 PowerShell 版本的管道行为。

stdout 编码替换可能丢字符，优先 UTF-8 文件；不要将完整转换结果或内嵌图片写入诊断日志。管道下游提前退出可能导致 BrokenPipeError，应按完整管道的退出状态判定，不能当作转换完整成功。

## 教学：Azure 两分支

```bash
markitdown scan.pdf -d -e "https://<resource>.cognitiveservices.azure.com/" -o scan.md
markitdown document.pdf --use-cu --cu-endpoint "https://<resource>.services.ai.azure.com/" --cu-file-types pdf,jpeg -o document.md
```

两个后端互斥；缺端点时先补齐实际配置，不通过重排参数修复不存在的语义。CLI 资料未提供直接传 key 的选项；实际凭据链由对应 SDK 决定，不打印环境变量的值。完整对照见 [endpoint-matrix](../azure/endpoint-matrix.md)。

## 网络、插件与错误

- URL 输入会发起抓取；手写 `requests.get()` 也必须控制目标、重定向、超时、响应体大小和凭据范围，并不自动防止 SSRF。
- 默认内置转换也不能一概称为离线，音频、网页或专用转换器需独立核实。`-p` 使插件代码运行，先确认所启用插件的行为。
- `MissingDependencyException`：按真实格式检查 extras；`UnsupportedFormatException`：检查真实类型、提示及支持范围；`FileConversionException`：保留失败项与诊断，不覆盖成功产物。
- OCR 缺图：按 [OCR](../ocr.md) 检查客户端、模型、插件和静默失败；`--keep-data-uris` 只影响图像表示，不自动识字。
- 批量与重跑读 [safe-batch-processing](../../examples/advanced/safe-batch-processing.md)，不在本表中复制另一套循环。