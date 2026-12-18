# OCR 场景示例

以下代码与命令片段均未执行，不代表模型兼容或转换效果实测。视觉 OCR 通过 Python API 配置；CLI 资料没有 `--llm-client` / `--llm-model`。先确认已有依赖、模型、目的地和输入范围，配置见 [OCR](../../references/ocr.md)。各段独立，模型名由环境提供。

## 1. 含图 PDF

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI() as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["MD_OCR_MODEL"],
    )
    text = converter.convert_local("annual_report_with_charts.pdf").markdown
```

返回 `text` 不等于所有图像已成功识别；`OpenAI()` 实际端点和代理需事先核对。

## 2. 扫描 PDF

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI() as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["MD_OCR_MODEL"],
    )
    text = converter.convert_local("scanned.pdf").markdown
```

插件资料提供无文本页整页渲染路径，示例为 300 DPI，不保证每个版本或混合页都能正确触发。扫描件内置提取可能无正文；渲染会增加内存与请求体。目录处理见 [批量策略](safe-batch-processing.md)，不能将局部标记当全覆盖。

## 3. Azure OpenAI 与 DOCX

```python
import os
from markitdown import MarkItDown
from openai import AzureOpenAI

with AzureOpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_version=os.environ["AZURE_OPENAI_API_VERSION"],
) as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    )
    text = converter.convert_local("document.docx").markdown
```

部署名和视觉协议以服务实际配置为准。DOCX 通过图片关系接入识别，不保证完整保留版式；Azure OpenAI 不等于 DI/CU，也不自动证明合规或私有网络部署。

## 4. PPTX 的图像描述

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI() as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["MD_OCR_MODEL"],
    )
    text = converter.convert_local("slides_with_diagrams.pptx").markdown
```

资料中的部分 PPTX 分支优先返回图像描述，未必逐字 OCR。提示词不保证切换该分支；要求逐字提取时先核对实际实现与输出，再决定是否需要另行修改插件。

## 5. XLSX 图片追加在表格后

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI() as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["MD_OCR_MODEL"],
    )
    text = converter.convert_local("product_catalog.xlsx").markdown
```

资料中的图片文字依据 anchor 提示位置，统一追加在工作表数据之后，不是恢复到原单元格。标记如 `*[Image OCR] ... [End OCR]*` 只是表示形态，不是本次实测输出。

## 6. vLLM 或 Ollama

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI(
    base_url=os.environ["LOCAL_VISION_BASE_URL"],
    api_key=os.environ["LOCAL_VISION_TOKEN"],
) as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["LOCAL_VISION_MODEL"],
    )
    text = converter.convert_local("handbook.pdf").markdown
```

vLLM 例端点为 `http://127.0.0.1:8000/v1`，Ollama 例端点为 `http://127.0.0.1:11434/v1`，实际地址由服务配置决定。不鉴权时仍按服务约定显式传非空占位 token，不能复用云 key；本地路径和端点都不能单独证明离线。准备说明见 [后端示例](../backends/azure-and-local.md)。

## 7. 自定义 OCR 提示词

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI() as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["MD_OCR_MODEL"],
        llm_prompt="逐字提取图片文字，按阅读顺序输出；表格使用 Markdown，不补充推测。",
    )
    text = converter.convert_local("form_with_tables.pdf").markdown
```

提示词不能保证文字、表格或阅读顺序准确，也不保证作用于所有图像描述分支。

## 8. 删除已核对版本的 OCR 块

```python
import re
from pathlib import Path

def strip_ocr_blocks(markdown: str) -> str:
    return re.sub(r"\*\[Image OCR\][\s\S]*?\[End OCR\]\*", "", markdown).strip()

original = Path("deck.md").read_text(encoding="utf-8")
clean = strip_ocr_blocks(original)
with Path("deck-without-ocr.md").open("x", encoding="utf-8") as output:
    output.write(clean)
```

会丢弃识别到的文字，仅在用户确需删除且标记匹配实际版本时采用。保留原产物；嵌套标记、标记碰撞或图像描述分支不由这个简单正则可靠处理。

## 9. HTTP 代理

代理是联网分支，不能称为离线。包含完整导入、客户端生命周期和代理配置的独立代码见 [后端示例的代理段](../backends/azure-and-local.md)。其网络目的地和凭据范围需要单独核实。

## 10. 接到 RAG 预处理

[批量预处理示例](batch-rag-pipeline.md) 提供转换、来源哈希与段落 JSONL；没有实现 embedding 或 ChromaDB 等向量库写入。即使启用 OCR，也必须先检查覆盖，再由另行授权的下游完成索引。自定义格式的接入见 [转换器生命周期](../../references/api/converter-lifecycle.md)。