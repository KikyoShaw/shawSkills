# 第一次视觉 OCR

以下代码未执行。假设 `demo.pdf` 是已获准向所选服务发送的含图 PDF，当前环境已具备匹配版本的 MarkItDown、`markitdown-ocr` 与 OpenAI 客户端。缺依赖时先参照 [可选功能](../../references/ecosystem/optional-features.md) 制定环境方案，不默认安装或下载模型。

## Python 调用

先在受控环境配置真实端点、凭据与 `MD_OCR_MODEL`；不要把密钥写入示例或日志。

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI() as client:
    converter = MarkItDown(
        enable_plugins=True,
        llm_client=client,
        llm_model=os.environ["MD_OCR_MODEL"],
    )
    result = converter.convert_local("demo.pdf")
    print(result.markdown)
```

`OpenAI()` 的实际目的地受环境和代理影响，调用前确认。插件会发送图像，可能按无文本页渲染扫描页；`convert_local()` 不表示离线。只配客户端不够，还需启用插件和选择支持所需图片协议的模型。

## 检查覆盖

资料展示的块标记为 `*[Image OCR] ... [End OCR]*`，实际版本或图像描述分支可能不同。出现一个标记只说明有一块输出；文档非空也不能证明所有页或图片处理成功。

以下是未执行的插件发现命令：

```bash
markitdown --list-plugins
```

列出插件后仍应核对版本、启用参数、加载诊断和预期页/图覆盖。单图错误可能被吞掉，不能仅捕获文档级异常就宣称成功。PDF、DOCX、PPTX、XLSX 的差异见 [四种格式说明](../../references/ocr.md)，批量见 [成本与并发](../advanced/cost-and-concurrency.md)。
