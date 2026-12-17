<a id="streaming---python"></a>
# 流式输出：Python

<a id="quick-start"></a>
## 快速开始

```python
with client.messages.stream(
    model="claude-opus-5-5",
    max_tokens=64000,
    messages=[{"role": "user", "content": "Write a story"}]
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
```

<a id="async"></a>
### 异步

```python
async with async_client.messages.stream(
    model="claude-opus-5-5",
    max_tokens=64000,
    messages=[{"role": "user", "content": "Write a story"}]
) as stream:
    async for text in stream.text_stream:
        print(text, end="", flush=True)
```

<a id="low-level-streamtrue"></a>
### 底层接口：`stream=True`

推荐使用 `messages.stream()`，它会累积状态，并提供 `text_stream` / `get_final_message()`。若只需原始事件迭代器、希望降低内存占用，可在 `messages.create()` 中传 `stream=True`；这种方式不会自动累积最终消息。

```python
for event in client.messages.create(
    model="claude-opus-5-5",
    max_tokens=64000,
    messages=[{"role": "user", "content": "Write a story"}],
    stream=True,
):
    print(event.type)
```

<a id="handling-different-content-types"></a>
## 处理不同内容类型

响应可能包含文本、思考块和工具调用，需按类型分别处理。Fable / Mythos 5/5.1/5.2、Claude Opus 5.5/5、Opus 4.8/4.7/4.6 使用 `thinking: {type: "adaptive"}`。Claude Opus 5.5/5 省略 `thinking` 时也默认自适应；Claude Opus 5.5 不接受其他设置，`disabled` 和 `budget_tokens` 都返回 400。更早模型使用 `thinking: {type: "enabled", budget_tokens: N}`。

```python
with client.messages.stream(
    model="claude-opus-5-5",
    max_tokens=64000,
    thinking={"type": "adaptive", "display": "summarized"},  # display opt-in: default is omitted (empty thinking text) on Fable 5/5.1/5.2, Mythos 5/5.1/5.2, Claude Opus 5.5, Claude Opus 5, Opus 4.8/4.7, Claude Sonnet 5.5, and Claude Sonnet 5
    messages=[{"role": "user", "content": "Analyze this problem"}]
) as stream:
    for event in stream:
        if event.type == "content_block_start":
            if event.content_block.type == "thinking":
                print("\n[Thinking...]")
            elif event.content_block.type == "text":
                print("\n[Response:]")

        elif event.type == "content_block_delta":
            if event.delta.type == "thinking_delta":
                print(event.delta.thinking, end="", flush=True)
            elif event.delta.type == "text_delta":
                print(event.delta.text, end="", flush=True)
```

<a id="streaming-with-tool-use"></a>
## 工具调用的流式输出

Python 工具运行器支持 `client.beta.messages.tool_runner(..., stream=True)`：每次迭代返回一条可逐事件消费的流，用 `get_final_message()` 获取该轮累积消息，见 `shared/tool-use-concepts.md` 的工具运行器与手动循环部分。工具应通过 `@beta_tool(eager_input_streaming=True)` 启用输入即时流式传输，默认规则见同文件对应部分。

运行器不会对无法解析的输入调用工具函数；`ValueError` 会在遍历该轮流时抛出。捕获范围应覆盖 `for ... in runner`，失败后用自行维护的历史创建新运行器。每条流必须按以下顺序维护历史：先读取 `message = stream.get_final_message()`，追加完整 assistant 轮次，再检查 `stop_reason`。只有 `tool_use` / `pause_turn` 可以继续；`max_tokens`、`model_context_window_exceeded`、`refusal` 等均应立即停止，不能调用会实际执行工具的 `generate_tool_call_response()`。继续时，仅当 `runner.generate_tool_call_response()` 非 `None` 才追加其对应的 user `tool_result` 轮次；暂停轮次没有工具结果。Python 运行器不提供 `params` 读取，已消费的运行器不能再次遍历，缺少对应工具结果的继续轮次会被 API 拒绝。`anthropic` 1.1.0 起自动恢复 `pause_turn`；更早版本见 `tool-use.md` 的服务端工具部分。被截断的纯文本回答会直接作为最终消息。

仅在不使用工具运行器、且需要逐 token 工具流式处理时采用下方手动循环。用户定义的每个工具都设置 `eager_input_streaming: True`。此时服务端不再验证输入：Python 宽容解析器可能将截断输入解析为部分对象，应检查 `max_tokens`；畸形 JSON 也可能被静默截断，执行前必须验证解析结果。只有完全无法解析的 JSON 才会从**流迭代器**抛出 `ValueError`，不能只包住最终消息读取。模式验证不能代替路径验证：模型给出的 `path` 不可信，写入前必须限制在项目根目录内，见 `shared/tool-use-concepts.md` 的文本编辑器安全说明。

```python
import json
from pathlib import Path

ROOT = Path.cwd().resolve()

tools = [
    {
        "name": "write_file",
        "description": "Write text to a file at the given path",
        "eager_input_streaming": True,  # stream large inputs as generated
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "contents": {"type": "string"},
            },
            "required": ["path", "contents"],
        },
    }
]

messages = [{"role": "user", "content": task}]
json_retries = 0

while True:
    try:
        with client.messages.stream(
            model="claude-opus-5-5",
            max_tokens=64000,
            tools=tools,
            messages=messages,
        ) as stream:
            for event in stream:
                if event.type == "text":
                    print(event.text, end="", flush=True)
                elif event.type == "input_json":
                    # Tool input fragment - arrives immediately with eager streaming
                    print(event.partial_json, end="", flush=True)
            response = stream.get_final_message()
        json_retries = 0  # the cap is on consecutive failures of one turn
    except ValueError:
        # JSON the SDK could not parse at all. It raised before the tool_use
        # block completed, so there is no tool_use_id to answer; re-issue the
        # turn (bounded). API errors are not ValueError and propagate.
        json_retries += 1
        if json_retries > 2:
            raise
        continue

    # Server-side tool hit its iteration limit: append the turn and re-send
    if response.stop_reason == "pause_turn":
        messages.append({"role": "assistant", "content": response.content})
        continue

    tool_uses = [b for b in response.content if b.type == "tool_use"]
    if response.stop_reason in ("max_tokens", "model_context_window_exceeded") and tool_uses:
        # A truncated tool input parses as a valid partial object; don't run it.
        raise RuntimeError(f"tool input truncated ({response.stop_reason}); "
                           "raise max_tokens or shorten the conversation")
    if response.stop_reason != "tool_use" or not tool_uses:
        # Run tools only on tool_use: any other stop, such as a refusal, can cut
        # a tool call off. Rarely, a tool_use stop has no tool call.
        break

    # The SDK's tolerant parser can return a silently truncated or mistyped
    # input (for example at an unescaped inner quote), so validate first.
    tool_results = []
    for block in tool_uses:
        args = block.input
        if not (isinstance(args, dict) and isinstance(args.get("path"), str)
                and isinstance(args.get("contents"), str)):
            tool_results.append({"type": "tool_result", "tool_use_id": block.id, "is_error": True,
                                 "content": json.dumps({"INVALID_JSON": json.dumps(args)})})
            continue
        # `path` is untrusted model output: resolve it and reject anything that
        # escapes the project root (`..`, absolute paths, symlinks) before the
        # write - schema validation alone does not check this.
        target = (ROOT / args["path"]).resolve()
        if not target.is_relative_to(ROOT):
            tool_results.append({"type": "tool_result", "tool_use_id": block.id, "is_error": True,
                                 "content": "path escapes the project root"})
            continue
        tool_results.append({"type": "tool_result", "tool_use_id": block.id,
                             "content": run_tool(block.name, {**args, "path": str(target)})})
    messages.append({"role": "assistant", "content": response.content})
    messages.append({"role": "user", "content": tool_results})
```

<a id="getting-the-final-message"></a>
## 获取最终消息

```python
with client.messages.stream(
    model="claude-opus-5-5",
    max_tokens=64000,
    messages=[{"role": "user", "content": "Hello"}]
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)

    # Get full message after streaming
    final_message = stream.get_final_message()
    print(f"\n\nTokens used: {final_message.usage.output_tokens}")
```

<a id="streaming-with-progress-updates"></a>
## 输出进度更新

```python
def stream_with_progress(client, **kwargs):
    """Stream a response with progress updates."""
    total_tokens = 0
    content_parts = []

    with client.messages.stream(**kwargs) as stream:
        for event in stream:
            if event.type == "content_block_delta":
                if event.delta.type == "text_delta":
                    text = event.delta.text
                    content_parts.append(text)
                    print(text, end="", flush=True)

            elif event.type == "message_delta":
                if event.usage and event.usage.output_tokens is not None:
                    total_tokens = event.usage.output_tokens

        final_message = stream.get_final_message()

    print(f"\n\n[Tokens used: {total_tokens}]")
    return "".join(content_parts)
```

<a id="error-handling-in-streams"></a>
## 流中的错误处理

```python
try:
    with client.messages.stream(
        model="claude-opus-5-5",
        max_tokens=64000,
        messages=[{"role": "user", "content": "Write a story"}]
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
except anthropic.APIConnectionError:
    print("\nConnection lost. Please retry.")
except anthropic.RateLimitError:
    print("\nRate limited. Please wait and retry.")
except anthropic.APIStatusError as e:
    print(f"\nAPI error: {e.status_code}")
```

<a id="stream-event-types"></a>
## 流事件类型

| 事件类型 | 含义 | 触发时机 |
|---|---|---|
| `message_start` | 消息元数据 | 开始时一次 |
| `content_block_start` | 新内容块开始 | 文本或工具调用块开始时 |
| `content_block_delta` | 内容增量 | 每个 token 或片段 |
| `content_block_stop` | 内容块完成 | 每个块结束时 |
| `message_delta` | 消息级更新 | 包含 `stop_reason` 和用量 |
| `message_stop` | 消息完成 | 结束时一次 |

<a id="best-practices"></a>
## 实践建议

1. 用 `flush=True` 及时刷新输出。
2. 流中断可能留下不完整响应，需处理部分内容。
3. 从 `message_delta` 跟踪 token 用量。
4. 按应用需求设置超时。
5. 默认采用流式请求，即使不逐事件处理，也可通过 `.get_final_message()` 获取完整消息并避免长连接超时。
6. SDK 预计非流式请求耗时超过约 10 分钟时会抛出 `ValueError`，因为空闲连接可能断开。使用 `stream=True` / `messages.stream()`，或显式覆盖 `timeout` 可解除该保护。
