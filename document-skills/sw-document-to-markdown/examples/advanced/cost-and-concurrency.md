# 成本控制、并发与失败处理

以下示例均未执行，不代表费用、速度或质量实测。假设环境已有 OCR 插件及兼容的 OpenAI 客户端，端点、模型和输入外发范围已确定。图像、扫描页渲染、回退与客户端重试均可能增加请求；不能按“图片数等于请求数”或固定模型价差推算实际花费。

## 1. 串行处理

```python
import os
from pathlib import Path
from markitdown import MarkItDown
from openai import OpenAI

out = Path("ocr_serial_new")
out.mkdir()  # 新目录；已有结果不会被覆盖
with OpenAI() as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["MD_OCR_MODEL"],
    )
    for source in Path("scans").glob("*.pdf"):
        if not source.is_file():
            continue
        text = converter.convert_local(str(source)).markdown
        with (out / (source.name + ".md")).open("x", encoding="utf-8") as output:
            output.write(text)
```

此最小例遇文档级异常会停止，写盘中断可能留下不完整文件；它不实现恢复或 OCR 覆盖检查。批量落盘策略见 [逐文件批处理](safe-batch-processing.md)。

## 2. 有限并发

下例为每个任务建立独立客户端与转换器，避免假定 SDK 或插件实例可共享。每批只提交 `workers` 个文件，示例仅报告返回字符数，不保存全文或建立索引。

```python
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from markitdown import MarkItDown
from openai import OpenAI

workers = 2  # 教学值；不是测得的最佳并发
files = [path for path in Path("scans").glob("*.pdf") if path.is_file()]

def convert_one(source):
    with OpenAI() as client:
        converter = MarkItDown(
            enable_plugins=True, llm_client=client,
            llm_model=os.environ["MD_OCR_MODEL"],
        )
        text = converter.convert_local(str(source)).markdown
    return len(text)

with ThreadPoolExecutor(max_workers=workers) as pool:
    for start in range(0, len(files), workers):
        pending = {
            pool.submit(convert_one, source): source
            for source in files[start:start + workers]
        }
        for future in as_completed(pending):
            source = pending[future]
            try:
                length = future.result()
            except Exception as error:
                print(f"{source.name}：文档级失败，类型={type(error).__name__}")
            else:
                print(f"{source.name}：返回 {length} 字符，覆盖待检查")
```

线程数不等于每分钟请求或 token 限额，一个文件可触发多次请求。目录文件列表仍驻留内存，图像渲染与 Base64 编码也会叠加峰值；本例不是大规模任务调度器。实际并发需结合服务限额、请求大小及本地资源选择，不在本次维护中测量。

## 3. 重试与观察

插件可能将限流、超时等单图异常变为空 OCR 结果，文档仍正常返回。围绕 `convert()` 的通用重试捕获不到这些错误，也可能将已成功的图片整批重发。应先检查页/图覆盖，能获取单项错误时再定向处理；认证错误、格式错误和临时限流不能一律相同重试。

SDK 自身可能已有重试。确定实际重试层、退避、请求限额与失败清单后再实施，避免叠加请求；日志记录来源标识、错误类别和请求统计，不默认记录正文或密钥。细节见 [插件机制](../../references/plugin/internals.md)。

## 4. 成本估算

按当前部署的页数、图片尺寸、输入输出 token、服务单价、重试及缓存规则估算，并与实际账单区分。缩图、换模型或降低并发可能影响覆盖和质量，不能只按价格排序。模型名来自 `MD_OCR_MODEL`，不把过期型号或未经实测的质量结论写成固定推荐。