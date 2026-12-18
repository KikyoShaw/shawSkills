# 第一次转换

以下命令和代码均为教学示例，未执行。假设 `hello.pdf` 是已获准处理的输入，输出路径尚不存在。先使用现有环境；若缺 PDF 依赖，再在安装已获授权时选择 `markitdown[pdf]`，无需默认安装全部 extras。

## PDF 到 stdout

```bash
markitdown hello.pdf
```

stdout 会显示提取的正文；涉及敏感内容时选受控文件输出。

## PDF 到文件

```bash
markitdown hello.pdf -o hello.md
```

CLI 可能覆盖目标，执行前确定文件名与覆盖规则；保留已有结果时使用新名称。

## Python 最小调用

```python
from markitdown import MarkItDown

converter = MarkItDown(enable_plugins=False)
result = converter.convert_local("hello.pdf")
print(result.markdown)
```

输入路径在本地不保证所有转换器离线；核对实际格式与后端。PDF 有原生文字时先提取，扫描页可能需要 [OCR](../../references/ocr.md) 或 Azure 后端。支持范围依赖格式、版本与环境，不保证任意 Office 文件和原版式都能转换。

## 列出已安装插件

```bash
markitdown --list-plugins
```

列出不等于启用或 OCR 成功。CLI 参数见 [参数表](../../references/cli/cheatsheet.md)，批量示例见 [逐文件处理](../advanced/safe-batch-processing.md)。