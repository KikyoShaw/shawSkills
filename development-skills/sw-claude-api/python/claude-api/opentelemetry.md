<a id="opentelemetry-tracing---python"></a>
# OpenTelemetry 链路追踪：Python

先读 `shared/opentelemetry.md`，了解接入前检查、安装表、配置选项、内容记录模式、API 追踪及其输出目的地、span 参考。本文件提供对应 Python 示例。

<a id="register-a-tracer-provider"></a>
## 注册追踪提供器

本例将每个 span 打印到控制台。必须在首次需要追踪的调用之前注册提供器。

```python
from anthropic import Anthropic
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)

client = Anthropic()
message = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello, Claude"}],
)
```

<a id="configure-the-sdk"></a>
## 配置 SDK

可指定提供器并记录内容，也可为某个客户端关闭 span。`with_options()` 返回客户端副本，并**替换整个** `open_telemetry` 配置；设置单次对话 ID 时需先展开原配置。

```python
# Use a specific tracer provider and record content.
client = Anthropic(
    open_telemetry={"tracer_provider": provider, "traces": {"content_mode": "content"}}
)

# Turn spans off for one client.
quiet_client = Anthropic(open_telemetry=False)

# Conversation ID for one call. with_options() returns a copy of the client and
# REPLACES the whole option, so start from client.open_telemetry.
message = client.with_options(
    open_telemetry={**client.open_telemetry, "conversation_id": "conv_42"}
).messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello, Claude"}],
)
```

<a id="connect-api-spans-to-your-own-traces"></a>
## 将 API span 接入应用链路

在应用自身的 span 内调用 SDK，形成应用 span → SDK span → API span 的层级。

```python
from opentelemetry import trace

tracer = trace.get_tracer("my-service")

with tracer.start_as_current_span("summarize_issues"):
    client.beta.sessions.events.send(
        session.id,
        events=[{"type": "user.message", "content": [{"type": "text", "text": "Summarize the open issues"}]}],
    )
```

若通过原始 HTTP 或其他客户端调用，需把当前 span 的追踪上下文注入请求头。

```python
import os

from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

headers = {
    "x-api-key": os.environ["ANTHROPIC_API_KEY"],
    "anthropic-version": "2026-10-21",
    "content-type": "application/json",
}
TraceContextTextMapPropagator().inject(headers)  # adds traceparent for the active span
```

完成 SDK 配置后，若尚未提议 API 追踪，按 `shared/opentelemetry.md` 的 SDK 追踪与 API 追踪部分判断是否提出接入建议。
