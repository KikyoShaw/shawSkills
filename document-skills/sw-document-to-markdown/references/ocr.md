# OCR 配置、格式差异与命令行包装

只在扫描页、内嵌图片文字或视觉 OCR 排错时读取。本包不实现或捆绑 `markitdown-ocr`。下面行为来自所收录插件资料，实际包来源、版本和协议仍须核对；不得假设同名包或任意视觉模型天然兼容。

## 选择分支

- 有原生文字：先内置提取，缺失图片文字才增强。
- 扫描 PDF：插件资料提供无文本页的整页视觉处理；DI 是独立可选后端。
- 多模态字段/分析器：考虑 CU，勿与视觉 OCR 配置混为一谈。
- 本地视觉服务：核对已运行端点与实际 `base_url`，不要读取云端 key 发给本地或自定义代理；本地端点也需要用户指定的处理范围。

配置 OCR 的三个条件是 `enable_plugins=True`、`llm_client` 和 `llm_model`。插件只注册但缺客户端/模型时可能退化为纯文本提取。`llm_prompt` 可强调逐字提取、顺序与表格，但不是完整性保证。

## 四种格式

| 格式 | 资料中的处理方式 | 交付前关注 |
|---|---|---|
| PDF | 嵌入图像按位置插入；无文本页可整页渲染，资料示例为 300 DPI | 混合扫描页、阅读顺序、渲染尺寸及额外请求 |
| DOCX | 通过图片关系，在 DOCX→HTML→Markdown 流程加入文字 | 标题/表格/关系是否保留，不承诺 100% 版式 |
| PPTX | 按上、左顺序处理形状与图片；描述可能优先于 OCR | 描述不等于逐字文字；分组、占位符及漏图 |
| XLSX | 依据 anchor 标记位置，将图片文字追加在表格后 | 不是单元格原位重建，行列关联需核实 |

资料中的标记为 `*[Image OCR] ... [End OCR]*`。实际版本或图像描述分支可能不同。看到一块标记只证明有一块输出，不能证明所有页/图片成功；没有标记也不能单凭这一点判定插件未启用。

## 教学：Python 包装命令行

CLI 资料没有 `--llm-client` / `--llm-model`。确有命令行入口需求时可参考下面包装；这是文档代码，不是本包内可直接调用的脚本，也没有在本次维护中执行。

```python
import argparse
import os
from pathlib import Path
from markitdown import MarkItDown
from openai import OpenAI

parser = argparse.ArgumentParser()
parser.add_argument("filename")
parser.add_argument("-o", "--output")
parser.add_argument("--model", default=os.environ.get("MD_OCR_MODEL"))
parser.add_argument("--prompt")
args = parser.parse_args()
if not args.model:
    parser.error("--model or MD_OCR_MODEL is required")

# 使用已授权且已核对实际端点的客户端；不在这里打印或保存密钥。
client = OpenAI()
converter = MarkItDown(
    enable_plugins=True, llm_client=client,
    llm_model=args.model, llm_prompt=args.prompt,
)
text = converter.convert_local(args.filename).markdown
if args.output:
    with Path(args.output).open("x", encoding="utf-8") as output:
        output.write(text)
else:
    print(text)
```

此简例没有批量恢复、原子落盘或质量验收机制。已存在的目标会拒绝覆盖；大目录用 [批量策略](../examples/advanced/safe-batch-processing.md)。`OpenAI()` 的实际 `base_url`、环境和代理必须在调用前确认；显式 `AzureOpenAI`/本地客户端见 [后端协议](backends/compatible-clients.md)。

## 失败、费用与重跑

插件资料显示单图异常可能变为 `OCRResult(text="", error=...)` 后继续转换；围绕 `convert()` 的异常重试捕获不到这类失败。检查预期图片/页覆盖或修改调用层暴露单项状态后再定向重试，不凭非空文档宣称全部成功。

云视觉请求会发送图像，DI/CU 可能发送文档/音频/视频。实际费用取决于所选服务、分辨率、页数、输入输出 token、重试及缓存；本地模型仍有资源成本。不要填静态价格比率或估算成已发生花费。成本与并发见 [cost-and-concurrency](../examples/advanced/cost-and-concurrency.md)。