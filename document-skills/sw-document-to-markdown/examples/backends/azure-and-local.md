# Azure、兼容端点与本地视觉服务

以下示例均未执行，不代表兼容实测。每段代码可独立阅读，假设当前环境已有所需依赖、OCR 插件与已核对的视觉服务；模型/部署名称由环境显式提供。插件启用条件与四格式差异见 [OCR](../../references/ocr.md)，协议见 [客户端说明](../../references/backends/compatible-clients.md)。

## 1. Azure OpenAI

Azure OpenAI 视觉客户端与 Azure DI/CU 是不同后端。端点使用资源实际提供的地址，`llm_model` 使用已部署的名称，API 版本由服务实际支持范围决定。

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
    text = converter.convert_local("document.pdf").markdown
```

图像会发送到该资源；使用 Azure 不自动证明私有部署或符合特定合规要求。

## 2. 已运行的本地 vLLM

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI(
    base_url="http://127.0.0.1:8000/v1",
    api_key=os.environ["LOCAL_VISION_TOKEN"],
) as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["LOCAL_VISION_MODEL"],
    )
    text = converter.convert_local("doc.pdf").markdown
```

`LOCAL_VISION_TOKEN` 是本地服务专用 token；服务不鉴权时按其约定设置非空占位值，避免 SDK 回退读取云端 key。视觉模型必须接受插件实际使用的 `data:` 图像协议，不能只确认端点返回聊天文本。

若任务另行包含启动服务，命令形态可参考下例；本次未启动。模型目录、版本、显存及参数需先核实，示例路径不随本包提供：

```bash
vllm serve "/path/to/vision-model" --port 8000
```

## 3. 已运行的本地 Ollama

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI(
    base_url="http://127.0.0.1:11434/v1",
    api_key=os.environ["LOCAL_VISION_TOKEN"],
) as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["OLLAMA_VISION_MODEL"],
    )
    text = converter.convert_local("doc.pdf").markdown
```

独立的服务与模型准备命令形态如下，未执行；下载需要网络和磁盘，具体模型名只作示例，不是推荐或兼容认证：

```bash
ollama serve
# 在另一个终端、确有下载授权且服务可用时参考
ollama pull llama3.2-vision
```

回环端点不证明全流程离线；模型下载、代理、服务插件和文档转换器均需核实。本地模型也有 CPU/GPU、内存、存储和电力成本。

## 4. Gemini 的兼容端点

```python
import os
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=os.environ["GOOGLE_API_KEY"],
) as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["GOOGLE_VISION_MODEL"],
    )
    text = converter.convert_local("doc.pdf").markdown
```

端点形态为教学参考，实际服务版本、图片协议、响应与模型可用性需核实；调用会向所配置服务发送图像。

## 5. 经代理访问云服务

```python
import os
import httpx
from markitdown import MarkItDown
from openai import OpenAI

with OpenAI(
    http_client=httpx.Client(proxy="http://proxy.local:3128", timeout=60),
) as client:
    converter = MarkItDown(
        enable_plugins=True, llm_client=client,
        llm_model=os.environ["MD_OCR_MODEL"],
    )
    text = converter.convert_local("doc.pdf").markdown
```

代理地址为占位；代理仍属于网络访问，应核实其访问范围、实际服务目的地及凭据处理，不能称为离线方案。

## 选择与费用

优先按数据允许的目的地、协议支持、文档需求及资源限额选择。云端成本按当前服务计费规则估算，本地成本按硬件资源评估；不使用固定价差或未实测质量排名。DI/CU 配置另见 [Azure 后端示例](../azure/azure-backends.md)。