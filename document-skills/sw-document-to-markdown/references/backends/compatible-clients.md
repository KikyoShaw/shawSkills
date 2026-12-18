# 视觉 OCR 客户端协议与候选配置

本页描述插件资料中的调用形态，不代表软件或模型兼容实测。`markitdown-ocr`、客户端 SDK 与模型均为可选依赖，不随本包分发；插件启用条件见 [OCR](../ocr.md)。

## 需要核对的协议

以下为未执行的调用片段；`client`、`model_name`、`image_data_uri` 由调用方准备。

```python
response = client.chat.completions.create(
    model=model_name,
    messages=[
        {"role": "user", "content": [
            {"type": "text", "text": "逐字提取图片文字，保留阅读顺序。"},
            {"type": "image_url", "image_url": {"url": image_data_uri}},
        ]},
    ],
)
text = response.choices[0].message.content
```

还需核对服务是否接受图片 `data:` URI、MIME 类型、图片大小及响应结构；只有同名 `chat.completions.create` 方法或“OpenAI 兼容”标签不足以证明兼容。`data:` URI 内嵌图像字节，发送请求时图像仍会离开当前进程。

## 候选配置

| 客户端形态 | 必要配置 | 待核对事项 |
|---|---|---|
| `openai.OpenAI` | key、实际端点与视觉模型 | 环境及代理可能改变目的地；核对图片输入和响应内容 |
| `openai.AzureOpenAI` | Azure 端点、凭据、API 版本 | `llm_model` 填部署名；部署与区域需要支持该请求形态 |
| `OpenAI(base_url=...)` | 用户指定的兼容端点、模型与独立 token | vLLM、Ollama 或托管兼容服务的能力依部署而异 |
| `OpenAI(http_client=...)` | 已配置代理的 HTTP 客户端 | 代理仍有网络传输；检查访问范围与客户端资源释放 |

不维护“已知可用模型”或固定质量、价格排名。模型名称、服务能力和限额会变化，选择应依据当前授权、部署资料和实际文档需求。

## 本地服务与资源边界

OpenAI SDK 通常要求提供 `api_key`，即使本地服务不鉴权也需按该服务约定显式传占位值；鉴权服务使用其专用 token，不能复用云端 key。`base_url` 应显式指定，不能只更换模型名就声称请求已本地化。

本地端点不自动证明全流程离线：模型权重下载、代理、重定向及其他转换器仍需单独核实。图片限制也不只取决于 token，服务可能拒绝、缩放或裁切图像。调试私有服务不应把原图转发到公共调试站点。

可复制的客户端配置见 [Azure 与本地后端示例](../../examples/backends/azure-and-local.md)；这些示例同样未执行，不代表已建立服务或完成认证。