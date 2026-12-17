<a id="managed-agents---python"></a>
<a id="managed-agentspython"></a>
# Managed Agents — Python

<!-- 已补充任务阅读指引。 -->

## 使用指引

先读 shared/managed-agents-overview.md 与平台支持表，再查本语言绑定。agent 配置和会话运行分开，复用实际 ID；按事件和停止原因处理流、工具及凭据，不直接执行示例中的创建、上传、归档或删除。

详细参数、字段和代码见下文，示例不代表已在本机执行。


> 本文件覆盖常用 Python 流程。未展示的类、方法、命名空间、字段或行为，应查 `shared/live-sources.md` 对应 Python SDK 仓库或官方文档；不能按 cURL 或其他语言绑定推断。

> **代理持久存在，应创建一次并保存 ID。** 后续 `sessions.create` 复用 `agents.create` 返回的 ID，不在请求路径反复创建。推荐把代理和环境定义为版本控制文件，通过 `ant apply` 同步，见 `shared/anthropic-cli.md`（实时文档入口见 `shared/live-sources.md`）。CLI 管理创建 / 更新，业务代码用已保存 ID 管理会话。以下编程创建示例适用于确需程序化配置的情况；生产环境应放在初始化阶段。

<a id="installation"></a>
## 安装

```bash
pip install anthropic
```

<a id="client-initialization"></a>
## 初始化客户端

```python
import anthropic

# Default - resolves credentials from the environment:
# ANTHROPIC_API_KEY, or ANTHROPIC_AUTH_TOKEN, or an `ant auth login` profile.
# Prefer this for local dev; don't hardcode a key.
client = anthropic.Anthropic()

# Explicit API key (only when you must inject a specific key)
client = anthropic.Anthropic(api_key="your-api-key")
```

<a id="create-an-environment"></a>
## 创建环境

```python
environment = client.beta.environments.create(
    name="my-dev-env",
    config={
        "type": "cloud",
        "networking": {"type": "limited", "allow_package_managers": True, "allow_mcp_servers": True},
    },
)
print(environment.id)  # env_...
```

<a id="create-an-agent-required-first-step"></a>
## 先创建代理

会话必须引用已存在的代理。`model` / `system` / `tools` 配置在代理上；单个会话可通过 `agent_with_overrides` 覆盖，见 `shared/managed-agents-core.md` 的会话级配置覆盖。首次先创建代理，随后传 `agent=agent.id` 或包含 ID 和版本的对象；已有代理应直接复用。

<a id="minimal"></a>
### 最小配置

以下默认关闭 `web_fetch` / `web_search`；仅任务明确需要网络时启用，一般性或开放任务保持关闭，并告知用户如何打开，见 `shared/managed-agents-tools.md` 的代理工具集。`auto` 权限策略可能暂停等待确认，后面的事件循环负责响应。无人值守时拒绝待确认调用，不要一律允许。

```python
# 1. Create the agent (reusable, versioned)
agent = client.beta.agents.create(
    name="Coding Assistant",
    model="claude-opus-5-5",
    tools=[
        {
            "type": "agent_toolset_20260401",
            "default_config": {"enabled": True, "permission_policy": {"type": "auto"}},
            "configs": [
                {"name": "web_fetch", "enabled": False},
                {"name": "web_search", "enabled": False},
            ],
        },
    ],
)

# 2. Start a session
session = client.beta.sessions.create(
    agent={"type": "agent", "id": agent.id, "version": agent.version},
    environment_id=environment.id,
)
print(session.id, session.status)
print(f"Trace: https://platform.claude.com/workspaces/default/sessions/{session.id}")  # swap 'default' for your workspace ID if the API key is not in the Default workspace
```

<a id="with-system-prompt-and-custom-tools"></a>
### 系统提示词和自定义工具

```python
import os

agent = client.beta.agents.create(
    name="Code Reviewer",
    model="claude-opus-5-5",
    system="You are a senior code reviewer.",
    tools=[
        {
            "type": "agent_toolset_20260401",
            "default_config": {"permission_policy": {"type": "auto"}},
            "configs": [
                {"name": "web_fetch", "enabled": False},
                {"name": "web_search", "enabled": False},
            ],
        },
        {
            "type": "custom",
            "name": "run_tests",
            "description": "Run the test suite",
            "input_schema": {
                "type": "object",
                "properties": {
                    "test_path": {"type": "string", "description": "Path to test file"}
                },
                "required": ["test_path"],
            },
        },
    ],
)

session = client.beta.sessions.create(
    agent={"type": "agent", "id": agent.id, "version": agent.version},
    environment_id=environment.id,
    title="Code review session",
    resources=[
        {
            "type": "github_repository",
            "url": "https://github.com/owner/repo",
            "mount_path": "/workspace/repo",
            "authorization_token": os.environ["GITHUB_TOKEN"],
            "checkout": {"type": "branch", "name": "main"},
        }
    ],
)
```

<a id="send-a-user-message"></a>
## 发送用户消息

```python
client.beta.sessions.events.send(
    session_id=session.id,
    events=[
        {
            "type": "user.message",
            "content": [{"type": "text", "text": "Review the auth module"}],
        }
    ],
)
```

**先打开流再发送。** 流只包含建立之后发生的事件，见[引导模式](../../shared/managed-agents-events.md#steering-patterns)。

<a id="define-an-outcome-default-kickoff-for-one-deliverable"></a>
## 定义成果：单一交付物的默认启动方式

只有一个可检查成果（文件、报告、PR）时，发送 `user.define_outcome`，由运行框架按标准逐轮评估、修订至通过；与 `user.message` 二选一，不能重复发送。事件与评估标准写法见[成果](../../shared/managed-agents-outcomes.md)。

下例读取实时价格，代理须启用两个 web 工具。上述 `limited` 网络只允许 `allowed_hosts`，空列表时没有页面或搜索结果；应列出任务要读取的站点，这些主机也会向沙箱开放。无法预先列站点时，可向用户说明 `unrestricted` 会让**整个沙箱**完全出网，再由用户选择；不能自行启用。选择后避免向沙箱放入秘密和敏感文件，见[环境](../../shared/managed-agents-environments.md)。

```python
STARTER_RUBRIC = """# Report rubric - starter, tune the criteria
- Output is a single `report.md` in /mnt/session/outputs/
- Every claim cites a source URL
- Includes a summary table with one row per competitor
- Prices are current as of the run date and each row says where it was read from
- No placeholder text, TODOs, or empty sections remain
"""

client.beta.sessions.events.send(
    session_id=session.id,
    events=[
        {
            "type": "user.define_outcome",
            "description": "Write a competitor-pricing report as report.md",
            "rubric": {"type": "text", "content": STARTER_RUBRIC},
            "max_iterations": 5,  # optional; default 3, max 20
        }
    ],
)
```

<a id="stream-events-sse"></a>
## 流式接收事件：SSE

```python
import json

# Stream-first: open stream, then send while stream is live
with client.beta.sessions.events.stream(
    session_id=session.id,
) as stream:
    client.beta.sessions.events.send(
        session_id=session.id,
        events=[{"type": "user.message", "content": [{"type": "text", "text": "..."}]}],
    )
    for event in stream:
        ...  # process events

# Standalone stream iteration:
with client.beta.sessions.events.stream(
    session_id=session.id,
) as stream:
    for event in stream:
        if event.type == "agent.message":
            for block in event.content:
                if block.type == "text":
                    print(block.text, end="", flush=True)
        elif event.type == "agent.custom_tool_use":
            # Custom tool invocation - session is now idle
            print(f"\nCustom tool call: {event.name}")
            print(f"Input: {json.dumps(event.input)}")
            # Send result back (see below)
        elif (event.type == "agent.tool_use" or event.type == "agent.mcp_tool_use") and event.evaluated_permission == "ask":
            # Paused for your decision (always_ask, or auto with no determination)
            client.beta.sessions.events.send(
                session_id=session.id,
                events=[{
                    "type": "user.tool_confirmation",
                    "tool_use_id": event.id,
                    # you write approve(): ask a person or apply your own rule; deny when unattended
                    "result": "allow" if approve(event) else "deny",
                }],
            )
        elif event.type == "session.status_idle":
            print("\n--- Agent idle ---")
            if event.stop_reason.type != "requires_action":  # requires_action: waiting on you, keep streaming
                break
        elif event.type == "session.status_terminated":
            print("\n--- Session terminated ---")
            break
```

<a id="provide-custom-tool-result"></a>
## 回传自定义工具结果

```python
client.beta.sessions.events.send(
    session_id=session.id,
    events=[
        {
            "type": "user.custom_tool_result",
            "custom_tool_use_id": "sevt_abc123",
            "content": [{"type": "text", "text": "All 42 tests passed."}],
        }
    ],
)
```

<a id="poll-events"></a>
## 轮询事件

```python
events = client.beta.sessions.events.list(
    session_id=session.id,
)
for event in events.data:
    print(f"{event.type}: {event.id}")
```

优先使用 SDK。自行用 `requests` / `httpx` 轮询时，`timeout=(5, 60)` / `httpx.Timeout(120)` 只是每个数据片段的读取超时，收到字节就重置，不能限制总时长；持续滴流可无限阻塞。硬性总截止时间需在循环层检查 `time.monotonic()`，或用 `asyncio.wait_for()` 包裹，见[接收事件](../../shared/managed-agents-events.md#receiving-events)。

<a id="full-streaming-loop-with-custom-tools"></a>
## 包含自定义工具的完整事件循环

```python
import json


def run_custom_tool(tool_name: str, tool_input: dict) -> str:
    """Execute a custom tool and return the result."""
    if tool_name == "run_tests":
        # Your tool implementation here
        return "All tests passed."
    return f"Unknown tool: {tool_name}"


def run_session(client, session_id: str):
    """Stream events; answer custom tool calls and paused calls as they arrive."""
    with client.beta.sessions.events.stream(
        session_id=session_id,
    ) as stream:
        for event in stream:
            if event.type == "agent.message":
                for block in event.content:
                    if block.type == "text":
                        print(block.text, end="", flush=True)
            elif event.type == "agent.custom_tool_use":
                client.beta.sessions.events.send(
                    session_id=session_id,
                    events=[{
                        "type": "user.custom_tool_result",
                        "custom_tool_use_id": event.id,
                        "content": [{"type": "text", "text": run_custom_tool(event.name, event.input)}],
                    }],
                )
            elif (event.type == "agent.tool_use" or event.type == "agent.mcp_tool_use") and event.evaluated_permission == "ask":
                # Paused for your decision (always_ask, or auto with no determination)
                client.beta.sessions.events.send(
                    session_id=session_id,
                    events=[{
                        "type": "user.tool_confirmation",
                        "tool_use_id": event.id,
                        # you write approve(): ask a person or apply your own rule; deny when unattended
                        "result": "allow" if approve(event) else "deny",
                    }],
                )
            elif event.type == "session.status_idle":
                if event.stop_reason.type != "requires_action":  # requires_action: waiting on you, keep streaming
                    return
            elif event.type == "session.status_terminated":
                return
```

<a id="upload-a-file"></a>
## 上传文件

```python
with open("data.csv", "rb") as f:
    file = client.beta.files.upload(
        file=f,
    )

# Use in a session
session = client.beta.sessions.create(
    agent={"type": "agent", "id": agent.id, "version": agent.version},
    environment_id=environment.id,
    resources=[{"type": "file", "file_id": file.id, "mount_path": "/data.csv"}],
)
```

<a id="list-and-download-session-files"></a>
## 列出并下载会话文件

列出代理写入 `/mnt/session/outputs/` 的文件后下载。保存时不要直接信任代理生成的 `filename`，它可能包含路径。

```python
# List files associated with a session
files = client.beta.files.list(
    scope_id=session.id,
    betas=["managed-agents-2026-04-01"],
)
for f in files.data:
    print(f.filename, f.size_bytes)
    # Download each file and save to disk
    file_content = client.beta.files.download(f.id)
    file_content.write_to_file(f.id)  # not f.filename: the agent chose it, so it could be a path
```

`session.status_idle` 到输出文件出现在 `files.list` 之间可能有约 1–3 秒索引延迟；列表为空时可重试一两次。

<a id="session-management"></a>
## 会话管理

```python
# Get session details
session = client.beta.sessions.retrieve(session_id="sesn_011CZxAbc123Def456")
print(session.status, session.usage)

# List sessions
sessions = client.beta.sessions.list()

# Delete a session
client.beta.sessions.delete(session_id="sesn_011CZxAbc123Def456")

# Archive a session
client.beta.sessions.archive(session_id="sesn_011CZxAbc123Def456")
```

<a id="mcp-server-integration"></a>
## 集成 MCP 服务

```python
# Agent declares MCP server (no auth here - auth goes in a vault)
agent = client.beta.agents.create(
    name="MCP Agent",
    model="claude-opus-5-5",
    mcp_servers=[
        {"type": "url", "name": "my-tools", "url": "https://my-mcp-server.example.com/sse"},
    ],
    tools=[
        {
            "type": "agent_toolset_20260401",
            "default_config": {"enabled": True, "permission_policy": {"type": "auto"}},
            "configs": [
                {"name": "web_fetch", "enabled": False},
                {"name": "web_search", "enabled": False},
            ],
        },
        {"type": "mcp_toolset", "mcp_server_name": "my-tools"},
    ],
)

# Session attaches vault(s) containing credentials for those MCP server URLs
session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=environment.id,
    vault_ids=[vault.id],
)
```

创建凭据库与添加凭据的流程见 `shared/managed-agents-tools.md` 的凭据库部分。