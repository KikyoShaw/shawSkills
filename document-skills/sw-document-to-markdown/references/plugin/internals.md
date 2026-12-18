# OCR 插件内部机制

本页用于理解或扩展插件，不包含实现。具体类名、文件及行为需对照实际安装版；不把某个仓库的滚动分支视为当前环境契约。下列机制片段未执行，省略了具体类的导入，不能作为独立脚本运行。

## 1. 入口点发现

插件资料中的入口点形态：

```toml
[project.entry-points."markitdown.plugin"]
ocr = "markitdown_ocr"
```

MarkItDown 在启用插件时发现该入口点，调用模块级 `register_converters(markitdown_instance, **kwargs)`。安装不等于启用；加载失败可能仅报告警告，不能只凭安装结果判定 OCR 可用。

## 2. 转换器注册

```python
# 机制片段：以下转换器和服务类由实际插件提供。
def register_converters(markitdown, **kwargs):
    llm_client = kwargs.get("llm_client")
    llm_model = kwargs.get("llm_model")
    llm_prompt = kwargs.get("llm_prompt")
    ocr_service = None
    if llm_client and llm_model:
        ocr_service = LLMVisionOCRService(
            client=llm_client, model=llm_model, default_prompt=llm_prompt,
        )
    markitdown.register_converter(PdfConverterWithOCR(ocr_service=ocr_service), priority=-1.0)
    markitdown.register_converter(DocxConverterWithOCR(ocr_service=ocr_service), priority=-1.0)
    markitdown.register_converter(PptxConverterWithOCR(ocr_service=ocr_service), priority=-1.0)
    markitdown.register_converter(XlsxConverterWithOCR(ocr_service=ocr_service), priority=-1.0)
```

资料中的插件优先级为 `-1.0`，内置精确格式为 `0.0`；数值越小越早尝试。`accepts()` 匹配不保证转换成功。缺少客户端或模型时仍可能注册，但跳过 OCR。

## 3. 视觉请求与失败

服务从 MIME 线索或图像探测确定类型，读取图像并编码为 Base64 `data:` URI，再调用 `client.chat.completions.create(...)`。提示词要求逐字提取不能保证阅读顺序或完整性；客户端还需满足 [图片输入与响应协议](../backends/compatible-clients.md)。

资料中的单图异常可能被转为 `OCRResult(text="", error=...)`，文档转换继续返回。围绕 `convert()` 的异常重试不会捕获这类错误，也不能据此称全部图片成功。检查页/图覆盖，必要时由调用层暴露单项状态；重跑可能重复发送已处理图片并产生费用。

## 4. 四种格式

| 格式及相关文件 | 资料描述的机制 | 边界 |
|---|---|---|
| PDF：`_pdf_converter_with_ocr.py` | 提取嵌入图像，按垂直位置插入；无文本页可整页渲染，资料示例为 300 DPI；部分失败路径可回退 PyMuPDF 渲染 | 不把回退当必然成功；整页图像会放大内存与请求体 |
| DOCX：`_docx_converter_with_ocr.py` | 读取图片关系，在 DOCX→HTML→Markdown 流程加入识别文字 | 需核对图片关系、标题和表格；不保证原版式 |
| PPTX：`_pptx_converter_with_ocr.py` | 按 `top, left` 排序处理形状与图片，部分路径优先使用图像描述 | 描述不等于逐字 OCR；分组和占位符覆盖依实现 |
| XLSX：`_xlsx_converter_with_ocr.py` | 依据 anchor 推算位置，将工作表图片文字统一追加在数据表后 | 不与单元格原位交错，需检查行列关联 |

## 5. 输出标记

资料展示的 OCR 块形态：

```text
*[Image OCR]
<extracted text>
[End OCR]*
```

它可作为已核对版本的后处理依据，不是跨版本、跨分支的保证。图像描述可能采用另一表示；标记数量不能单独证明全覆盖。删除整块会丢失其中识别的文字，应保留原始 Markdown。

## 6. 扩展时检查

1. 修改实际插件的注册逻辑时核对优先级与匹配范围，不默认所有新格式都应抢占内置转换器。
2. 更换视觉协议时同步处理图片编码、响应解析与单图错误，保留已有调用方依赖的输出。
3. 新格式实现 `DocumentConverter`，完整教学见 [自定义转换器生命周期](../api/converter-lifecycle.md)。
4. 安装、修改插件实现、测试或发布均需另有任务授权；本页不会自动触发这些操作。

启用与排错见 [OCR 配置](../ocr.md)，应用示例见 [OCR 场景](../../examples/advanced/scenarios.md)。
