<a id="tool-use---python"></a>
# 工具调用：Python

工具定义、工具选择和设计建议见 [shared/tool-use-concepts.md](../../shared/tool-use-concepts.md)。

<a id="when-to-offer-managed-agents"></a>
## 何时提议 Managed Agents

本节适用于尚不是代理的大型任务。若用户要构建代理，由 `SKILL.md` 的使用入口选择规则决定，默认 Managed Agents。

通过 Messages API 对许多条目重复同一步骤的大型任务，应先完成原方案，再用最多四句话（涉及动态工作流时最多五句）提出另一实现方式。依次说明：Claude Managed Agents；它如何帮助用户所描述的这些条目；最相关的一至两个取舍（文件须上传或挂载 GitHub 仓库，见 `shared/managed-agents-environments.md`；产品处于 beta）。若涉及团队协作或任务分发，还须在询问前解释动态工作流是多个代理按阶段处理任务片段，每个运行中的代理都消耗 token，需为会话设预算。最后询问是否需要编写此版本，不给美元金额、不比较费用。

每段对话只提议一次。以下情况跳过：本来就是代理；小任务；每个条目最多一次模型调用；用户明确指定 Messages API（只说“Claude API”不算）；用户拒绝 Managed Agents；用户的 `CLAUDE.md` 或记忆已说明使用 Managed Agents；平台不支持，见 `shared/platform-availability.md`。

<a id="tool-runner-recommended-over-the-manual-loop"></a>
## 工具运行器：优先于手动循环

Python SDK 的工具运行器处于 **Beta**。用 `@beta_tool` 定义带类型的函数，再传给 `client.beta.messages.tool_runner()`。

```python
import anthropic
from anthropic import beta_tool

client = anthropic.Anthropic()

@beta_tool
def get_weather(location: str, unit: str = "celsius") -> str:
    """Get current weather for a location.

    Args:
        location: City and state, e.g., San Francisco, CA.
        unit: Temperature unit, either "celsius" or "fahrenheit".
    """
    # Your implementation here
    return f"72°F and sunny in {location}"

# The tool runner handles the agentic loop automatically
runner = client.beta.messages.tool_runner(
    model="claude-opus-5-5",
    max_tokens=16000,
    tools=[get_weather],
    messages=[{"role": "user", "content": "What's the weather in Paris?"}],
)

# Each iteration yields a BetaMessage; iteration stops when Claude is done
for message in runner:
    print(message)
```

异步函数使用 `@beta_async_tool` 和 `async def`。

**运行器中的审批检查应放在工具函数内部。** 需要人工介入控制循环时，使用下方手动循环。`runner.append_messages()` / `runner.set_messages_params()` 只改变下次请求，不阻止函数执行。`break` 会留下待调用工具；再次遍历或调用 `until_done()` 仍会执行，因此退出前需调用 `runner.close()`，异步运行器须 `await`（`anthropic` 1.14.0 起支持）。函数内部先检查用户决定：

```python
@beta_tool
def send_email(to: str, body: str) -> str:
    """Send an email."""
    if not user_approved(to, body):  # show the person everything that will be sent
        return "user declined"
    deliver(to, body)
    return "sent"
```

先调用 `generate_tool_call_response()` 再将结果传给 `append_messages()` 会重复执行函数。运行器会自动执行工具并回传结果，从函数签名生成模式，通过装饰器提供类型安全输入，在没有更多工具调用时自动停止。

<a id="server-tools-with-the-tool-runner"></a>
### 工具运行器中的服务端工具

`tools` 可同时包含装饰后的函数和原始服务端工具字典，例如 `web_search_20260318`、`web_fetch_20260318`、代码执行工具。服务端工具由 Anthropic 执行，无须实现本地函数。

长时间服务端调用可能返回 `stop_reason: "pause_turn"`。`anthropic` 1.1.0 起运行器自动回传暂停轮次以继续执行，每次恢复计入 `max_iterations`；有上限的运行仍可能以暂停结束，应检查 `runner.until_done()` 返回消息或循环最后消息的 `stop_reason`。更早版本会直接将暂停消息作为最终结果，无错误提示；升级或使用显式处理 `pause_turn` 的手动循环。

<a id="mcp-tool-conversion-helpers"></a>
## MCP 转换辅助接口

**Beta。** 可将 [MCP](https://modelcontextprotocol.io/) 工具、提示词和资源转换为 Anthropic API 类型，用于工具运行器。需要 Python 3.10+ 和 `pip install anthropic[mcp]`。

API 的 `mcp_servers` 可直接连接远程 MCP 服务；本节辅助接口适用于本地 MCP 服务、提示词、资源，或需自行控制连接的情况。

<a id="mcp-tools-with-tool-runner"></a>
### 在工具运行器中使用 MCP 工具

```python
from anthropic import AsyncAnthropic
from anthropic.lib.tools.mcp import async_mcp_tool
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

client = AsyncAnthropic()

async with stdio_client(StdioServerParameters(command="mcp-server")) as (read, write):
    async with ClientSession(read, write) as mcp_client:
        await mcp_client.initialize()

        tools_result = await mcp_client.list_tools()
        # tool_runner is sync - returns the runner, not a coroutine
        runner = client.beta.messages.tool_runner(
            model="claude-opus-5-5",
            max_tokens=16000,
            messages=[{"role": "user", "content": "Use the available tools"}],
            tools=[async_mcp_tool(t, mcp_client) for t in tools_result.tools],
        )
        async for message in runner:
            print(message)
```

同步场景将 `async_mcp_tool` 换为 `mcp_tool`。

<a id="mcp-prompts"></a>
### MCP 提示词

```python
from anthropic.lib.tools.mcp import mcp_message

prompt = await mcp_client.get_prompt(name="my-prompt")
response = await client.beta.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[mcp_message(m) for m in prompt.messages],
)
```

<a id="mcp-resources-as-content"></a>
### 将 MCP 资源作为内容

```python
from anthropic.lib.tools.mcp import mcp_resource_to_content

resource = await mcp_client.read_resource(uri="file:///path/to/doc.txt")
response = await client.beta.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{
        "role": "user",
        "content": [
            mcp_resource_to_content(resource),
            {"type": "text", "text": "Summarize this document"},
        ],
    }],
)
```

<a id="upload-mcp-resources-as-files"></a>
### 将 MCP 资源上传为文件

```python
from anthropic.lib.tools.mcp import mcp_resource_to_file

resource = await mcp_client.read_resource(uri="file:///path/to/data.json")
uploaded = await client.beta.files.upload(file=mcp_resource_to_file(resource))
```

无法转换的 MCP 值会抛出 `UnsupportedMCPValueError`，例如不支持的音频内容或 MIME 类型。

<a id="manual-agentic-loop"></a>
## 手动代理循环

人工审批、自定义日志、条件执行可使用手动循环；继续采用运行器时，审批必须在工具函数内部完成，拒绝则返回用户拒绝结果。其他情况优先运行器；仅在需要自定义传输、SDK 无法构造的请求结构，或避免 beta 依赖等未暴露的控制能力时手动实现。

```python
import anthropic

client = anthropic.Anthropic()
tools = [...]  # Your tool definitions
messages = [{"role": "user", "content": user_input}]

# Agentic loop: keep going until Claude stops calling tools
while True:
    response = client.messages.create(
        model="claude-opus-5-5",
        max_tokens=16000,
        tools=tools,
        messages=messages
    )

    # Run tools only on tool_use: any other stop can cut a tool call off
    if response.stop_reason not in ("tool_use", "pause_turn"):
        break

    # Server-side tool hit iteration limit; append the paused turn and re-send to continue
    # (once a response has a `container`, send its ID on every later request)
    if response.stop_reason == "pause_turn":
        messages.append({"role": "assistant", "content": response.content})
        continue

    # Extract tool use blocks from the response
    tool_use_blocks = [b for b in response.content if b.type == "tool_use"]

    # Rare: a tool_use stop with no tool call. Don't send an empty user message.
    if not tool_use_blocks:
        break

    # Append assistant's response (including tool_use blocks)
    messages.append({"role": "assistant", "content": response.content})

    # Execute each tool and collect results
    tool_results = []
    for tool in tool_use_blocks:
        result = execute_tool(tool.name, tool.input)  # Your implementation
        tool_results.append({
            "type": "tool_result",
            "tool_use_id": tool.id,  # Must match the tool_use block's id
            "content": result
        })

    # Append tool results as a user message
    messages.append({"role": "user", "content": tool_results})

# Final response text
final_text = "".join(b.text for b in response.content if b.type == "text")
```

<a id="handling-tool-results"></a>
## 处理工具结果

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    tools=tools,
    messages=[{"role": "user", "content": "What's the weather in Paris?"}]
)

for block in response.content:
    if block.type == "tool_use":
        tool_name = block.name
        tool_input = block.input
        tool_use_id = block.id

        result = execute_tool(tool_name, tool_input)

        followup = client.messages.create(
            model="claude-opus-5-5",
            max_tokens=16000,
            tools=tools,
            messages=[
                {"role": "user", "content": "What's the weather in Paris?"},
                {"role": "assistant", "content": response.content},
                {
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": result
                    }]
                }
            ]
        )
```

<a id="multiple-tool-calls"></a>
## 多个工具调用

```python
tool_results = []

for block in response.content:
    if block.type == "tool_use":
        result = execute_tool(block.name, block.input)
        tool_results.append({
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": result
        })

# Send all results back at once
if tool_results:
    followup = client.messages.create(
        model="claude-opus-5-5",
        max_tokens=16000,
        tools=tools,
        messages=[
            *previous_messages,
            {"role": "assistant", "content": response.content},
            {"role": "user", "content": tool_results}
        ]
    )
```

<a id="error-handling-in-tool-results"></a>
## 在工具结果中报告错误

```python
tool_result = {
    "type": "tool_result",
    "tool_use_id": tool_use_id,
    "content": "Error: Location 'xyz' not found. Please provide a valid city name.",
    "is_error": True
}
```

<a id="tool-choice"></a>
## 工具选择

`tool_choice` 默认 `{"type": "auto"}`。Claude Opus 5.5、Claude Sonnet 5.5、Claude Fable / Mythos 5.2、Claude Fable / Mythos 5.1 不接受 `{"type": "any"}` 或 `{"type": "tool", "name": ...}` 强制调用，会返回 400；Claude Opus 5、Claude Sonnet 5 及更早模型接受。应通过提示词引导，并用 `strict: true` 保留模式约束。

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    tools=[{**tool, "strict": True} for tool in tools],  # schemas must set additionalProperties: false
    messages=[{"role": "user", "content": "What's the weather in Paris? Use the get_weather tool."}]
)
# auto does not guarantee a call - check for a tool_use block and re-prompt if none came back
```

<a id="code-execution"></a>
## 代码执行

<a id="basic-usage"></a>
### 基本用法

```python
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{
        "role": "user",
        "content": "Calculate the mean and standard deviation of [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]"
    }],
    tools=[{
        "type": "code_execution_20260120",
        "name": "code_execution"
    }]
)

for block in response.content:
    if block.type == "text":
        print(block.text)
    elif block.type in ("bash_code_execution_tool_result", "code_execution_tool_result"):
        # Errors and encrypted results have no stdout
        print(f"stdout: {getattr(block.content, 'stdout', None)}")
```

<a id="upload-files-for-analysis"></a>
### 上传供分析的文件

```python
# 1. Upload a file
uploaded = client.beta.files.upload(file=open("sales_data.csv", "rb"))

# 2. Pass to code execution via container_upload block
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Analyze this sales data. Show trends and create a visualization."},
            {"type": "container_upload", "file_id": uploaded.id}
        ]
    }],
    tools=[{"type": "code_execution_20260120", "name": "code_execution"}]
)
```

<a id="retrieve-generated-files"></a>
### 获取生成的文件

```python
import os

OUTPUT_DIR = "./claude_outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

for block in response.content:
    if block.type in ("bash_code_execution_tool_result", "code_execution_tool_result"):
        result = block.content
        if not result.type.endswith("_error"):
            for file_ref in result.content:
                if file_ref.file_id:
                    metadata = client.beta.files.retrieve_metadata(file_ref.file_id)
                    file_content = client.beta.files.download(file_ref.file_id)
                    # Use basename to prevent path traversal; validate result
                    safe_name = os.path.basename(metadata.filename)
                    if not safe_name or safe_name in (".", ".."):
                        print(f"Skipping invalid filename: {metadata.filename}")
                        continue
                    output_path = os.path.join(OUTPUT_DIR, safe_name)
                    file_content.write_to_file(output_path)
                    print(f"Saved: {output_path}")
```

<a id="container-reuse"></a>
### 复用容器

```python
# First request: set up environment
response1 = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{"role": "user", "content": "Create data.json with sample data"}],
    tools=[{"type": "code_execution_20260120", "name": "code_execution"}]
)

# Get container ID from response
container_id = response1.container.id

# Second request: reuse the same container
response2 = client.messages.create(
    container=container_id,
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{"role": "user", "content": "Read data.json and display as a formatted table"}],
    tools=[{"type": "code_execution_20260120", "name": "code_execution"}]
)
```

<a id="response-structure"></a>
### 响应结构

```python
for block in response.content:
    if block.type == "text":
        print(block.text)  # Claude's explanation
    elif block.type == "server_tool_use":
        print(f"Running: {block.name} - {block.input}")  # What Claude is doing
    elif block.type in ("bash_code_execution_tool_result", "code_execution_tool_result"):
        result = block.content
        if result.type == "encrypted_code_execution_result":
            print(f"Encrypted output, exit code {result.return_code}: {result.stderr}")  # no readable stdout
        elif not result.type.endswith("_error"):
            if result.return_code == 0:
                print(f"Output: {result.stdout}")
            else:
                print(f"Error: {result.stderr}")
        else:
            print(f"Tool error: {result.error_code}")
    elif block.type == "text_editor_code_execution_tool_result":
        print(f"File operation: {block.content}")
```

<a id="memory-tool"></a>
## 记忆工具

<a id="basic-usage-1"></a>
### 基本用法

```python
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{"role": "user", "content": "Remember that my preferred language is Python."}],
    tools=[{"type": "memory_20250818", "name": "memory"}],
)
```

<a id="sdk-memory-helper"></a>
### SDK 记忆辅助类

继承 `BetaAbstractMemoryTool` 并实现各操作。

```python
from anthropic.lib.tools import BetaAbstractMemoryTool

class MyMemoryTool(BetaAbstractMemoryTool):
    def view(self, command): ...
    def create(self, command): ...
    def str_replace(self, command): ...
    def insert(self, command): ...
    def delete(self, command): ...
    def rename(self, command): ...

memory = MyMemoryTool()

# Use with tool runner
runner = client.beta.messages.tool_runner(
    model="claude-opus-5-5",
    max_tokens=16000,
    tools=[memory],
    messages=[{"role": "user", "content": "Remember my preferences"}],
)

for message in runner:
    print(message)
```

完整实现以官方示例为准：`https://github.com/anthropics/anthropic-sdk-python/blob/main/examples/memory/basic.py`。

<a id="structured-outputs"></a>
## 结构化输出

<a id="json-outputs-pydantic---recommended"></a>
### JSON 输出：推荐 Pydantic

```python
from pydantic import BaseModel
from typing import List
import anthropic

class ContactInfo(BaseModel):
    name: str
    email: str
    plan: str
    interests: List[str]
    demo_requested: bool

client = anthropic.Anthropic()

response = client.messages.parse(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{
        "role": "user",
        "content": "Extract: Jane Doe (jane@co.com) wants Enterprise, interested in API and SDKs, wants a demo."
    }],
    output_format=ContactInfo,
)

# response.parsed_output is a validated ContactInfo instance
contact = response.parsed_output
print(contact.name)           # "Jane Doe"
print(contact.interests)      # ["API", "SDKs"]
```

<a id="raw-schema"></a>
### 原始 JSON Schema

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{
        "role": "user",
        "content": "Extract info: John Smith (john@example.com) wants the Enterprise plan."
    }],
    output_config={
        "format": {
            "type": "json_schema",
            "schema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                    "plan": {"type": "string"},
                    "demo_requested": {"type": "boolean"}
                },
                "required": ["name", "email", "plan", "demo_requested"],
                "additionalProperties": False
            }
        }
    }
)

import json
# output_config.format guarantees the first block is text with valid JSON
text = next(b.text for b in response.content if b.type == "text")
data = json.loads(text)
```

<a id="strict-tool-use"></a>
### 严格工具调用

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{"role": "user", "content": "Book a flight to Tokyo for 2 passengers on March 15"}],
    tools=[{
        "name": "book_flight",
        "description": "Book a flight to a destination",
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "destination": {"type": "string"},
                "date": {"type": "string", "format": "date"},
                "passengers": {"type": "integer", "enum": [1, 2, 3, 4, 5, 6, 7, 8]}
            },
            "required": ["destination", "date", "passengers"],
            "additionalProperties": False
        }
    }]
)
```

<a id="using-both-together"></a>
### 同时使用结构化输出与严格工具

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{"role": "user", "content": "Plan a trip to Paris next month"}],
    output_config={
        "format": {
            "type": "json_schema",
            "schema": {
                "type": "object",
                "properties": {
                    "summary": {"type": "string"},
                    "next_steps": {"type": "array", "items": {"type": "string"}}
                },
                "required": ["summary", "next_steps"],
                "additionalProperties": False
            }
        }
    },
    tools=[{
        "name": "search_flights",
        "description": "Search for available flights",
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "destination": {"type": "string"},
                "date": {"type": "string", "format": "date"}
            },
            "required": ["destination", "date"],
            "additionalProperties": False
        }
    }]
)
```
