# 常见场景示例

以下示例均未执行，彼此独立；先确认输入、输出、依赖及外发授权。CLI 见 [参数表](../../references/cli/cheatsheet.md)，视觉识别见 [OCR](../../references/ocr.md)，无需其他技能包作为前置。

## 1. 目录中的 PDF 逐文件转换

```python
from pathlib import Path
from markitdown import MarkItDown

converter = MarkItDown(enable_plugins=False)
out_dir = Path("out_md_new")
out_dir.mkdir()  # 必须是新目录；已有结果保留在原目录
for pdf in Path("inbox").glob("*.pdf"):
    if not pdf.is_file():
        continue
    try:
        result = converter.convert_local(str(pdf))
        with (out_dir / (pdf.name + ".md")).open("x", encoding="utf-8") as output:
            output.write(result.markdown)
    except Exception as error:
        print(f"转换或写入失败：{pdf.name}，类型={type(error).__name__}")
```

此简例只处理顶层 PDF，不上传到 LLM、不提供续跑。`report.pdf.md` 保留扩展名以便追溯；写入中断可能留下不完整文件。更完整的批处理策略见 [批量示例](../advanced/safe-batch-processing.md)。

## 2. 受控 HTTP URL

```python
from markitdown import MarkItDown

converter = MarkItDown(enable_plugins=False)
result = converter.convert_uri("https://example.com/article.html")
print(result.markdown)
```

URL 是教学占位，调用会抓取远端内容。此简例没有域名限制、防 SSRF、响应体上限或重定向校验；不要直接代入不受信任 URL。

## 3. `data:` URI

```python
import base64
from pathlib import Path
from markitdown import MarkItDown

# 小文件教学；读取与 Base64 编码会占用额外内存。
encoded = base64.b64encode(Path("sample.pdf").read_bytes()).decode("ascii")
data_uri = "data:application/pdf;base64," + encoded
result = MarkItDown(enable_plugins=False).convert_uri(data_uri)
print(result.markdown)
```

`data:` 不是 `data://`，也不是加密。不要把包含文档的 URI 记入诊断日志。

## 4. 已获取的 HTTP response

```python
import requests
from markitdown import MarkItDown

with requests.get(
    "https://example.com/whitepaper.pdf",
    timeout=15,
    allow_redirects=False,
) as response:
    if response.status_code != 200:
        raise RuntimeError("示例只接受 HTTP 200")
    result = MarkItDown(enable_plugins=False).convert_response(response)
    print(result.markdown)
```

本例仅展示接口与资源释放。`requests.get()` 不自动防 SSRF，本例也没有响应体大小限制；实际接入还需检查目标地址、认证范围、重定向策略及下载限额。

## 5. Azure Document Intelligence

```python
import os
from markitdown import MarkItDown

converter = MarkItDown(docintel_endpoint=os.environ["DOCINTEL_ENDPOINT"])
result = converter.convert_local("scan.pdf")
print(result.markdown)
```

环境变量由示例显式读取；不是 SDK 自动约定。需要相应依赖与凭据，输入会发送到服务并可能产生费用。DI/CU 两分支详见 [Azure 示例](../azure/azure-backends.md)。

## 6. 区分依赖、不支持与转换失败

```python
from markitdown import (
    MarkItDown, MissingDependencyException,
    UnsupportedFormatException, FileConversionException,
)

converter = MarkItDown(enable_plugins=False)
for filename in ["a.pptx", "b.xyz", "c.pdf"]:
    try:
        result = converter.convert_local(filename)
        print(f"{filename}：已返回 {len(result.markdown)} 字符，内容待检查")
    except MissingDependencyException:
        print(f"{filename}：记录实际缺失模块，按格式选择依赖")
    except UnsupportedFormatException:
        print(f"{filename}：当前转换器未接受该输入")
    except FileConversionException:
        print(f"{filename}：转换失败，保留原文件与诊断")
```

异常层级以安装版为准。输入读取或输出写入等异常仍需由应用层处理；不要自动安装 `[all]` 或把非空返回当质量验收。

## 7. 用 `StreamInfo` 提示类型

```python
from markitdown import MarkItDown, StreamInfo

with open("unknown_blob", "rb") as source:
    result = MarkItDown(enable_plugins=False).convert_stream(
        source, stream_info=StreamInfo(mimetype="application/pdf", extension=".pdf"),
    )
print(result.markdown)
```

流输入不保证流式输出或恒定内存，也不适合任意切分 PDF/Office 容器字节。更多边界见 [Python API](../../references/api/python-api.md)。

## 8. 四格式视觉 OCR

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI() as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["MD_OCR_MODEL"],
    )
    result = converter.convert_local("scanned_with_images.pdf")
    print(result.markdown)
```

PDF、DOCX、PPTX、XLSX 的图像处理不同，见 [OCR 格式说明](../../references/ocr.md)。同样接口形态不等于后端兼容实测，图像描述不等于完整识字。

## 9. 扩展和下游处理

[自定义转换器](../../references/api/converter-lifecycle.md) 提供注册与返回结果的完整教学；[RAG 预处理](../advanced/batch-rag-pipeline.md) 提供来源映射与段落切块，不包含向量索引实现。