# RAG 文档预处理与批量切块

以下 Python 教学代码未执行。它将文档转换成 Markdown，按段落切块并写出 JSONL，供下游读取；没有实现 embedding、向量库写入、索引、检索或问答。需要这些能力时由下游另行选择服务和授权，不能把本例输出称为“已入库”。

假设 `knowledge_base` 是冻结的已授权输入目录，`rag_preprocessed_new` 尚不存在且位于输入树外；环境已具备所选格式依赖。禁用插件不保证内置转换器完全离线。

```python
import hashlib
import json
from pathlib import Path
from markitdown import MarkItDown

root = Path("knowledge_base")
if not root.is_dir():
    raise FileNotFoundError(root)
out = Path("rag_preprocessed_new")
out.mkdir()  # 新批次；已有目录会拒绝覆盖
converter = MarkItDown(enable_plugins=False)

def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

with (out / "chunks.jsonl").open("x", encoding="utf-8") as chunks_file, \
     (out / "manifest.jsonl").open("x", encoding="utf-8") as manifest:
    for source in root.rglob("*"):
        if not source.is_file():
            continue
        if source.suffix.lower() not in {".pdf", ".docx", ".pptx", ".xlsx", ".md", ".html"}:
            continue
        relative = source.relative_to(root).as_posix()
        digest = None
        try:
            digest = file_hash(source)  # 每文件计算一次，不在每块重复读取
            text = converter.convert_local(str(source)).markdown
        except Exception as error:
            manifest.write(json.dumps({
                "source": relative, "sha256": digest, "status": "conversion_failed",
                "error_type": type(error).__name__,
            }, ensure_ascii=False) + "\n")
            continue
        paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
        for index, paragraph in enumerate(paragraphs):
            chunks_file.write(json.dumps({
                "id": f"{relative}:{digest}:{index}",
                "text": paragraph,
                "source": relative,
                "sha256": digest,
                "chunk_index": index,
            }, ensure_ascii=False) + "\n")
        manifest.write(json.dumps({
            "source": relative, "sha256": digest,
            "status": "preprocessed_pending_review" if paragraphs else "empty",
            "chunk_count": len(paragraphs),
        }, ensure_ascii=False) + "\n")
```

来源相对路径与完整 SHA-256 便于追溯，不把内容相同的两个来源错误合并。若源文件在处理时变化，哈希与转换内容可能不一致；本例以输入冻结为前提，不实现快照或续跑。写盘错误会中止，留下的批次可能不完整，应检查清单后在新目录重跑。

段落切块可能拆开表格、代码或跨页上下文，也没有 token 上限；生产切块策略需按文档结构另行设计。JSONL 中含全文片段，后续上传到 embedding 或检索服务会产生新的外发与可能的费用，本例未执行这些步骤。

批量落盘与保留策略见 [逐文件批处理](safe-batch-processing.md)，自定义格式接入见 [转换器生命周期](../../references/api/converter-lifecycle.md)。