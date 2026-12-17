# 工具调用概念

<!-- 已整理工具机制与使用说明。 -->

本文说明 Claude API 工具的定义、调用、回传和执行边界。具体代码见对应语言目录，工具面、长任务与缓存设计见 [agent-design.md](agent-design.md)。版本、平台与规格值按目标依赖和官方现行文档核对。

<a id="user-defined-tools"></a>
## 自定义工具

<a id="tool-definition-structure"></a>
### 定义结构

每个工具提供名称、用途说明和输入 JSON Schema：

```json
{
  "name": "get_weather",
  "description": "Get current weather for a location",
  "input_schema": {
    "type": "object",
    "properties": {
      "location": {
        "type": "string",
        "description": "City and state, e.g., San Francisco, CA"
      },
      "unit": {
        "type": "string",
        "enum": ["celsius", "fahrenheit"],
        "description": "Temperature unit"
      }
    },
    "required": ["location"]
  }
}
```

Tool Runner 的类型化 helper 可从 Python 函数、TypeScript Zod、Java 注解、Go struct tag 或 Ruby BaseTool 生成 schema；手动循环、PHP BetaRunnableTool 和其他原始 schema 接口仍需显式定义。

- 名称清楚且动作明确，如 get_weather、search_database、send_email。
- 描述不仅解释功能，也说明何时调用；每个字段写清含义。
- 固定取值使用 enum；真正必需的参数进入 required，其余按业务设置可选与默认值。

<a id="eager-input-streaming-default-for-streaming-requests-with-client-tools"></a>
### 工具输入流式传输

API 默认先缓冲并校验单个工具参数，再发送 input_json_delta。大文件、代码或文档参数可能因此出现长时间无增量的情况。工具设置 `eager_input_streaming: true` 后，参数生成时即开始传输，事件仍为 content_block_start、input_json_delta 和 content_block_stop，但校验责任转移到客户端。

流式请求包含自定义客户端工具，且客户端能处理无效输入时，可以给这些工具启用该字段。非流式请求不需要；web_search、code_execution、mcp_toolset 等服务端工具不接受它。自定义代理、网关或旧 Bedrock 部署可能拒绝该字段，未确认兼容时不要直接加入。

```json
{
  "name": "write_file",
  "description": "Write text to a file",
  "eager_input_streaming": true,
  "input_schema": {
    "type": "object",
    "properties": {
      "path": {"type": "string"},
      "contents": {"type": "string", "description": "Full file contents"}
    },
    "required": ["path", "contents"]
  }
}
```

Python 使用 `@beta_tool(eager_input_streaming=True)`。TypeScript 的 betaZodTool 与 betaTool 在 SDK 0.136.0 起接受该选项；较旧版本可按其类型将字段展开到返回的工具对象。其他语言对应 EagerInputStreaming、eagerInputStreaming 等字段，查本语言资料。

**处理不完整或无效输入：**

1. 宽容的增量 JSON 解析器可能静默返回截短对象，例如字符串被未转义引号提前结束，不一定抛异常。执行前始终按工具 schema 校验。类型化 helper 会阻止不合格输入调用 run；TypeScript betaTool 和 PHP BetaRunnableTool 等原始 JSON Schema 包装不提供同等运行时校验，应在 run 内校验或关闭 eager 模式。手动循环自行校验，raw SSE 严格解析后再校验。
2. 只有 `stop_reason == "tool_use"` 才执行客户端工具。max_tokens 时参数可能截断；model_context_window_exceeded 需要调整上下文；refusal 应停止；pause_turn 应继续该轮而不运行未完成工具。
3. 仍需捕获实际解析异常。Python 可能从流迭代器抛 ValueError；TypeScript 错误可能出现在 for-await 消费或 finalMessage，因此保护完整消费过程。Tool Runner 同样保护迭代。只捕获解析错误，类型化 API 错误继续按鉴权、限流等分支处理；重试有上限。
4. 若已持有 tool_use block，校验失败时不要执行工具，返回带原始输入的错误结果：

```json
{
  "type": "tool_result",
  "tool_use_id": "toolu_01...",
  "is_error": true,
  "content": "{\"INVALID_JSON\": \"<the unparseable input you received>\"}"
}
```

错误包装用 JSON 库生成，避免再次产生转义问题。若异常发生在 block 完成前，没有可回传的 tool_use_id，则重新发出请求。缓冲模式可能把同样错误参数作为一个字符串返回；eager 模式改变的是责任位置，并非制造新的失败来源。

各平台范围见 [platform-availability.md](platform-availability.md)。部分旧 Bedrock 部署已出现字段被拒绝的情况；自定义 base_url 也需核实上游。

<a id="tool-choice-options"></a>
### 工具选择

| tool_choice | 行为 |
|---|---|
| `{"type": "auto"}` | 模型决定是否调用，默认方式 |
| `{"type": "any"}` | 至少调用一个工具，仅适用于支持强制选择的模型 |
| `{"type": "tool", "name": "..."}` | 调用指定工具，同样需模型支持 |
| `{"type": "none"}` | 不调用工具 |

支持时可附 `disable_parallel_tool_use: true`，每次最多一个调用。

Fable 5.2／5.1、Mythos 5.2／5.1、Opus 5.5、Sonnet 5.5 拒绝 any 和 tool，包括计数与 Batches 请求；Fable 5 和 Opus 5 的支持不同。使用 auto，在提示中明确预期，检查是否真的调用；需要时有界重试。`strict: true` 保证参数 schema，不能保证发生调用；仅为提取 JSON 而强制工具的情况可改为结构化输出。详见模型迁移指南。

<a id="tool-runner-vs-manual-loop"></a>
### Tool Runner 与手动循环

Messages API 自定义工具代理优先考虑 Tool Runner：SDK 负责请求、执行工具、回传并继续到最终响应。Python、TypeScript、Java、Go、Ruby、PHP、C# 提供相应 beta helper。Python 还有 `anthropic.lib.tools.mcp` 转换工具、提示和资源，见本语言 tool-use.md。

Runner 每轮暴露消息及干预点，并非只能当作黑盒：

- 可检查工具结果、拦截错误或提前结束。
- 可修改结果，例如加入 cache_control 或转换输出。
- 可修改下一轮参数、有界重试截断响应，并限制总迭代。
- 支持流式与服务端压缩。阈值压缩使用 compact-2026-01-12；按需压缩 helper `compact_before_next_turn()`／`compactBeforeNextTurn()` 的版本与 beta 不同，应查语言指南和官方 compaction-on-demand 页面。旧客户端压缩选项在相关新 SDK 中已移除。
- 需要人工许可时，手动循环最直接。使用 Runner 时可在实际工具函数中检查许可并返回拒绝结果；部分 SDK 支持从外层接管，但不能跨语言假定相同。

| SDK | 接管方式 | 是否阻止原函数执行 |
|---|---|---|
| TypeScript | runner.pushMessages，放入 assistant 与全部 tool_result | 是；只放 assistant 不会阻止 |
| Java | runner.setNextParams | 是 |
| PHP | runner.pushMessages，放入 assistant 与全部 tool_result | 是；必须回答全部调用 |
| Ruby | each_message 内 runner.feed_messages | 是；这些轮次需自行计数，max_iterations 不涵盖 |
| Python | runner.append_messages | 否；break 可停止，但调用待处理，退出前 runner.close |
| C# | runner.PushMessages | 否；应在 Run 中设置许可检查 |
| Go | AppendMessages 不接管 | 否；应在 handler 内检查 |

Helper 方法以对应语言文档或 SDK 源码为准。Runner 不强制使用 Zod／Pydantic，也可接受原始 schema；它通常能直接提供最终消息，且有 until_done、runUntilDone、RunToCompletion 等一次完成 helper。

人工审批、定制日志、条件执行、特殊传输、SDK 不能表达的请求或不适用 beta 的情况，可使用手动循环。单纯拦截错误或转换结果不必重写整个循环。工具执行前始终核对 stop_reason，回传完整 response.content，并匹配 tool_use_id。

**服务端工具的 pause_turn：**响应暂停时，追加该响应为新的 assistant 消息后继续请求，不添加“继续”用户消息；每次暂停响应都保留，后续结果可能引用先前调用。设置继续次数上限：

```python
# Put this block right after every request, before other stop_reason checks
for _ in range(5):  # cap the resumes to prevent infinite loops
    if response.stop_reason != "pause_turn":
        break
    messages.append({"role": "assistant", "content": response.content})
    # Make another API request - server resumes automatically
    # (once a response has a container, also pass container=<last container.id>)
    response = client.messages.create(
        model="claude-opus-5-5", max_tokens=16000, messages=messages, tools=tools
    )
if response.stop_reason == "pause_turn":
    raise RuntimeError("giving up: turn still paused after 5 resumes")
```

Python anthropic 1.1.0、TypeScript SDK 0.121.0 起的 Runner 会自动继续 pause_turn，继续也占迭代次数；较旧版可能把暂停当作最终结果且不报错。已有手动处理无需再叠加上面的循环，但仍需设上限。

一旦得到 container.id，后续包括继续请求都带上最新已知 ID；某次响应没有 container 不代表应清掉已保存 ID。Skills 使用包含 id 和 skills 的 container 对象。不复用会丢失暂停前的文件。进一步参见 `https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons`。

<a id="handling-tool-results"></a>
### 回传结果

执行有效 tool_use 后，将结果作为 tool_result 回传，再继续会话。失败设 `is_error: true` 并提供可处理的原因。一次响应有多个调用时，完整处理后在**同一条 user 消息**回传全部结果，不丢弃失败项。

Runner 自动调用工具不代替应用授权；发送、修改数据或交易等副作用仍在实际函数或手动循环内检查许可。

<a id="server-side-tools-code-execution"></a>
## 服务端代码执行

工具在服务端容器内运行，客户端不执行代码，只声明工具并处理结果。容器规格与计费随版本变化；此组资料描述为 1 CPU、5 GiB 内存、5 GiB 磁盘、Python 3.11，无互联网，可保留复用 30 天。与网页搜索／抓取同时使用时有对应免费规则；其他情形描述为每组织每月 1,550 免费小时后每小时 $0.05，实际使用前按价格页面核对。

```json
{
  "type": "code_execution_20260120",
  "name": "code_execution"
}
```

模型据此使用 bash_code_execution 和 text_editor_code_execution，不需要自定义 schema。

<a id="pre-installed-python-libraries"></a>
### 预装库与文件

- 数据：pandas、numpy、scipy、scikit-learn、statsmodels。
- 画图：matplotlib、seaborn。
- 文件：openpyxl、xlsxwriter、pillow、pypdf、pdfplumber、python-docx、python-pptx。
- 数学：sympy、mpmath。
- 工具：tqdm、python-dateutil、pytz、sqlite3。

该容器没有互联网，不假定可以运行时安装其他包。可上传 CSV、Excel、JSON、XML，JPEG／PNG／GIF／WebP，文本、Markdown、代码等类型。

<a id="container-reuse"></a>
### 容器与响应

通过响应中的 container.id 复用文件；程序化工具调用场景还可保留 Python 变量。

| 响应块 | 内容 |
|---|---|
| text | 模型文字 |
| server_tool_use | 服务端动作 |
| bash_code_execution_tool_result | 执行结果，检查 return_code |
| code_execution_tool_result | 其他工具允许 code execution 为 caller 时可能出现；加密结果用 encrypted_stdout |
| text_editor_code_execution_tool_result | 文件操作结果 |

下载文件写入专用输出目录。文件名来自外部时先取安全 basename，再检查目标位置，不能直接拼接任意路径。

<a id="server-side-tools-web-search-and-web-fetch"></a>
## 网页搜索与抓取

工具在服务端执行，客户端声明后读取相应结果：

```json
[
  { "type": "web_search_20260318", "name": "web_search" },
  { "type": "web_fetch_20260318", "name": "web_fetch" }
]
```

<a id="dynamic-filtering-claude-46-and-later-models-fable-and-mythos-included"></a>
### 动态过滤

20260209 及以后的 search／fetch 变体在支持的 Claude 4.6+、Fable 与 Mythos 模型上使用代码过滤中间数据，结果进入上下文前可被精简，不需另声明 code_execution 或额外 beta。web_fetch_20260309 起接受 `use_cache: false`，仅需新鲜内容时使用。

```json
{
  "tools": [
    { "type": "web_search_20260318", "name": "web_search" },
    { "type": "web_fetch_20260318", "name": "web_fetch" }
  ]
}
```

不需动态过滤时还有 web_search_20250305。应用自身需要执行代码时可以同时声明 code_execution_20260120 或更新版本；这些网页工具与更旧代码执行变体一起会被拒绝。平台与模型范围另查支持表。

<a id="server-side-tools-programmatic-tool-calling"></a>
## 程序化工具调用

普通工具每次结果进入模型上下文，链式调用增加往返与 token。PTC 让模型在容器中写程序组合调用；调用时容器暂停，结果返回程序继续过滤处理，只有程序最终结果进入模型上下文。适合多步组合或大量中间数据。

完整配置与兼容条件：`https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling`。

<a id="server-side-tools-tool-search"></a>
## 工具搜索

大量工具中每次只用少数时，允许模型搜索并按需加载 schema。发现结果追加到已有定义，不替换旧前缀，有利于保留缓存。详见 `https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool`。

<a id="mid-conversation-tool-changes-beta"></a>
## 会话内改变工具集合

适用 beta 为 inline-tools-2026-09-15，或仅按引用增删的 mid-conversation-tool-changes-2026-07-01。Bedrock Mantle 与 Vertex 只提供后者；型号范围见平台支持表。作用是通过追加消息改变工具可见性，而不直接编辑最前面的 tools 前缀。

变更块放在追加的 system 消息中：

```python
# Removal - must sit immediately before an assistant message, or last in messages.
{"role": "system", "content": [
    {"type": "tool_removal", "tool": {"type": "tool_reference", "name": "get_weather"}},
]}

# Addition - surfaces a tool declared up front with defer_loading.
{"role": "system", "content": [
    {"type": "tool_addition", "tool": {"type": "tool_reference", "name": "get_forecast"}},
]}
```

按引用添加的工具必须预先存在于 tools，初始隐藏时设 defer_loading：

```python
tools = [
    {"name": "get_weather", "description": "Get weather",
     "input_schema": {"type": "object", "properties": {"city": {"type": "string"}}}},
    {"name": "get_forecast", "description": "Get 5-day forecast",
     "input_schema": {"type": "object", "properties": {"city": {"type": "string"}}},
     "defer_loading": True},
]
```

inline-tools beta 在所支持的第一方、AWS、托管 Google Cloud、Foundry 上还允许 `tool_addition.tool` 使用 `{"type":"tool_definition","definition":{...}}`，从该位置替换同名定义，最初 tools 数组仍不改。计算机／浏览器工具暂不接受这种按值定义，应预先声明并按引用增加。

没有相应 beta 时不能借追加块改同名定义，应冻结工具文字或启新会话。直接修改 tools 会破坏缓存与后续 thinking 的前缀检查；在强制检查的模型上可能返回 400。旧 preview 头和块形状已废弃，不混用。类型定义可能落后，只有文档确认形状时才按字典或适当类型豁免表达。

工具搜索解决模型自主发现；会话内工具变更解决应用显式控制，例如模式切换、能力撤回与资源新增。

<a id="agent-skills-messages-api"></a>
## Messages API 的 Agent Skills

Skills 通过 container.skills 与代码执行启用，不使用 Managed Agents 的 agents／sessions／environments 接口：

```python
response = client.messages.create(
    model="claude-opus-5-5", max_tokens=16000,
    container={"skills": [{"type": "anthropic", "skill_id": "pptx", "version": "latest"}]},
    tools=[{"type": "code_execution_20260521", "name": "code_execution"}],
    messages=[{"role": "user", "content": "Create a 3-slide presentation on X"}],
)
```

该版本使用普通 Messages 接口，不需 Skills beta 头；平台与 SDK 版本仍需核实。产物在容器中写成文件，响应提供 file_id，经 Files API 下载。可用 Skills 经 GET /v1/skills 查询。

<a id="mcp-connector-beta"></a>
## MCP Connector

Messages API 可由服务端连接远程 MCP。使用 `client.beta.messages.create` 与 mcp-client-2025-11-20；同时提供：

- mcp_servers：服务器的 type、url、name 和可选 authorization_token。
- tools：每个服务器恰有一个匹配 name 的 mcp_toolset；只声明服务器而不配工具集合会被拒绝。

```python
client.beta.messages.create(
    model="claude-opus-5-5", max_tokens=1024,
    betas=["mcp-client-2025-11-20"],
    mcp_servers=[{"type": "url", "url": "https://example/sse", "name": "example-mcp"}],
    tools=[{"type": "mcp_toolset", "mcp_server_name": "example-mcp"}],
    messages=[...],
)
```

Go 使用 AnthropicBetaMCPClient2025_11_20，旧 2025_04_04 已弃用。toolset 可用 default_config 设置默认、configs 逐工具覆盖。

<a id="tool-use-examples"></a>
## 工具输入示例

input_examples 展示可选参数、格式和嵌套输入，无需 beta：

```json
{
  "name": "get_weather",
  "description": "Get the current weather for a location",
  "input_schema": {
    "type": "object",
    "properties": {"location": {"type": "string"}, "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}},
    "required": ["location"]
  },
  "input_examples": [{"location": "San Francisco, CA", "unit": "fahrenheit"}, {"location": "New York, NY"}]
}
```

自行按 schema 核对每个示例。API 通常拒绝无效示例，但含 pattern 等情况不保证都检查。自定义及部分内置客户端工具支持，服务端工具、computer／browser toolset 不支持。示例会增加提示 token，简单平面项约 100、嵌套项约 200，按实际输入测量。详见 `https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools.md`。

<a id="client-side-tools-computer-use"></a>
## 客户端计算机操作

应用提供桌面环境并执行截图、鼠标与键盘动作，模型处理图像及动作请求。环境应放在低权限专用 VM 或容器中，不将本地执行位置误认为服务端托管。

有两种不能混用的请求形状：

- **Computer toolset**：`{"type":"computer_toolset_20260801"}`，不含 name 或显示尺寸，无 beta。17 个成员默认开启，可用 configs 关闭，例如 zoom。调用块的 name 是 screenshot、left_click、type 等成员，带 `toolset_name: "computer"`；下一条 user 消息逐项回传同样 toolset_name 的 tool_result。screenshot／zoom 返回图像，其余可返回 OK。坐标基于完整截图像素，即使发生 zoom 也不改变坐标空间；截图需已符合图像尺寸限制。
- **旧 computer_20251124**：beta computer-use-2025-11-24，name 为 computer，附 display_width_px／display_height_px，动作在 input.action。只在仍支持它的型号和平台使用。

Opus 5.5、Sonnet 5.5 在 Claude API 和 Google Cloud 只接受 toolset，Bedrock 仍可能接受旧工具。Fable／Mythos 5.2 除 Bedrock 外拒绝 computer_20251124，并在所有平台拒绝 computer_20250124；Sonnet 5.5 同样不接受 20250124。具体迁移与验证见目标模型迁移章节。成员、批动作与尺寸：`https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool.md`。

<a id="client-side-tools-browser-use"></a>
## 客户端浏览器操作

浏览器由应用运行。Python、TypeScript 可先查看 SDK browser toolset beta helper；手动处理时声明 `{"type":"browser_toolset_20260801"}`，不加 name 或 beta。支持范围见平台表，不能直接用于 Managed Agents。

模型可能一轮返回 navigate、read_page、left_click、type、screenshot 等多个成员调用，每项带 `toolset_name: "browser"`。按顺序执行，在下一条 user 消息逐项回传带同样 toolset_name 的 tool_result；不能遗漏调用。某项失败时返回该项错误并停止后续动作，后续每项都返回 `is_error: true` 及精确文字 `Not executed: an earlier action in this turn failed.`。

javascript_exec、file_upload、read_console、read_network 默认关闭。仅执行器已实现且任务需要时用 configs 开启；javascript_exec 拥有页面完整权限，只在没有凭据的会话中使用。

- SDK：`https://platform.claude.com/docs/en/agents-and-tools/tool-use/browser-use-sdk.md`。
- 成员、坐标、标签页与批动作：`https://platform.claude.com/docs/en/agents-and-tools/tool-use/browser-use-tool.md`。

<a id="context-editing"></a>
## 上下文编辑

上下文编辑删除旧工具结果或 thinking，而压缩是摘要替换，两者不同。使用 beta context-management-2025-06-27，在 context_management.edits 中配置 clear_tool_uses_20250919 或 clear_thinking_20251015；前者还有 clear_tool_inputs。不要与 compact_20260112／compact-2026-01-12 混用。细则：`https://platform.claude.com/docs/en/build-with-claude/context-editing`。

<a id="server-side-tools-advisor-beta"></a>
## Advisor

请求 model 是 executor，工具定义中的 model 是 advisor；executor 生成大部分内容，advisor 提供策略意见。平台支持见对应表：

```json
{
  "type": "advisor_20260301",
  "name": "advisor",
  "model": "claude-opus-4-8"
}
```

可选参数：

- max_uses：每请求调用上限，超限通过 advisor_tool_result_error 返回 max_uses_exceeded。
- max_tokens：每次 advisor 的 thinking 加文字上限；达到时 stop_reason 为 max_tokens，并有截断说明与剩余 token 提示。
- caching：`{"type":"ephemeral","ttl":"5m"}` 或 1h，默认 TTL 5m；省略则不缓存 advisor 提示。保持同一会话配置稳定。

<a id="advisor-model-pairings"></a>
### 型号配对

以下为文档适用快照的配对表，正式使用按平台与现行 API 核对。不能仅凭型号数字推断支持。

| Executor | 可用 Advisor |
|---|---|
| `claude-haiku-4-5` / `claude-sonnet-4-6` | `claude-mythos-5-2`, `claude-fable-5-2`, `claude-mythos-5-1`, `claude-fable-5-1`, `claude-mythos-5`, `claude-fable-5`, `claude-opus-5-5`, `claude-opus-5`, `claude-opus-4-8`, `claude-opus-4-7`, `claude-opus-4-6`, `claude-sonnet-5-5`, `claude-sonnet-5`, `claude-haiku-5-5`, `claude-sonnet-4-6` |
| `claude-sonnet-5` / `claude-haiku-5-5` | `claude-mythos-5-2`, `claude-fable-5-2`, `claude-mythos-5-1`, `claude-fable-5-1`, `claude-mythos-5`, `claude-fable-5`, `claude-opus-5-5`, `claude-opus-5`, `claude-opus-4-8`, `claude-opus-4-7`, `claude-sonnet-5-5`, `claude-sonnet-5`, `claude-haiku-5-5` |
| `claude-opus-4-6` | `claude-mythos-5-2`, `claude-fable-5-2`, `claude-mythos-5-1`, `claude-fable-5-1`, `claude-mythos-5`, `claude-fable-5`, `claude-opus-5-5`, `claude-opus-5`, `claude-opus-4-8`, `claude-opus-4-7`, `claude-opus-4-6`, `claude-sonnet-5-5`, `claude-sonnet-5`, `claude-haiku-5-5` |
| `claude-opus-4-7` / `claude-opus-4-8` | `claude-mythos-5-2`, `claude-fable-5-2`, `claude-mythos-5-1`, `claude-fable-5-1`, `claude-mythos-5`, `claude-fable-5`, `claude-opus-5-5`, `claude-opus-5`, `claude-opus-4-8`, `claude-opus-4-7`, `claude-sonnet-5-5` |
| `claude-opus-5-5` / `claude-opus-5` / `claude-fable-5` / `claude-mythos-5` | `claude-mythos-5-2`, `claude-fable-5-2`, `claude-mythos-5-1`, `claude-fable-5-1`, `claude-mythos-5`, `claude-fable-5`, `claude-opus-5-5`, `claude-opus-5` |
| `claude-fable-5-1` / `claude-mythos-5-1` | `claude-mythos-5-2`, `claude-fable-5-2`, `claude-mythos-5-1`, `claude-fable-5-1` |
| `claude-fable-5-2` / `claude-mythos-5-2` | 仅 `claude-mythos-5-2` / `claude-fable-5-2` |
| `claude-sonnet-5-5` | `claude-mythos-5-2`, `claude-fable-5-2`, `claude-mythos-5-1`, `claude-fable-5-1`, `claude-mythos-5`, `claude-fable-5`, `claude-opus-5-5`, `claude-opus-5`, `claude-sonnet-5-5` |

无效配对返回 400。拒绝强制 tool_choice 的 executor 通过提示引导调用；Sonnet 5.5 所接受的 advisor 均返回加密意见。

响应 block 始终是 advisor_tool_result，内部 content 为判别联合：

| content.type | 字段 | 含义 |
|---|---|---|
| advisor_result | text、stop_reason | 明文意见，例如 Opus 4.8 |
| advisor_redacted_result | encrypted_content、stop_reason | 加密意见，如 Opus 5.5／5、Fable／Mythos 各 5 系列、Sonnet／Haiku 5.5 |
| advisor_tool_result_error | error_code | max_uses_exceeded、prompt_too_long、too_many_requests、overloaded、unavailable、execution_time_exceeded、model_not_found |

按 content.type 分支，不无条件读 text；加密内容只回放，不自行读取或重造。

使用 `client.beta.messages.create` 与 advisor-tool-2026-03-01。每轮回传完整 content。没有待处理 advisor 调用时，可在保留 beta 头的后续请求不提供 advisor 工具，历史结果块本身不会被拒绝；但修改 tools 会影响缓存与 preserved thinking。存在待处理调用时撤掉工具会返回 400；强制前缀检查下改 model、caching 或删除工具也可能 400。需要 drop_block 时按对应 beta 与后续持续配置处理，不能只改一次。通常在新会话改变配置。

Managed Agents 使用 multiagent 块中的 advisor 配置，不是此工具定义；不提供相同的 max_uses／max_tokens／caching，意见作为线程事件，见 managed-agents-multiagent.md。

<a id="client-side-tools-memory"></a>
## 客户端内存工具

应用管理 /memories 的持久存储，支持 view、create、str_replace、insert、delete、rename。Python、TypeScript、Java 提供 helper。

不要存密钥、口令或 token。涉及个人信息时遵循适用的数据约定；参考实现没有内置多用户访问控制，需要在工具 handler 中隔离目录与鉴权。实现：`https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool.md`。

<a id="client-side-tools-bash-and-text-editor"></a>
## 客户端 Bash 与文本编辑

它们是内置、无自定义 schema 的工具。仅声明固定 type 和 name，不添加 input_schema；自己创建名为 bash 的普通工具是另一种接口。执行与文件状态由应用维护，Anthropic 不为这些客户端动作提供沙箱。

<a id="bash-tool-declaration"></a>
### Bash

```json
{"type": "bash_20250124", "name": "bash"}
```

| 语言 | 声明 |
|---|---|
| Python / TypeScript / Ruby / cURL | 普通 type／name 对象 |
| Go | `anthropic.ToolUnionParam{OfBashTool20250124: &anthropic.ToolBash20250124Param{}}` |
| Java | `.addTool(ToolBash20250124.builder().build())`，com.anthropic.models.messages |
| C# | `Tools = [new ToolBash20250124()]`，Anthropic.Models.Messages |
| PHP | `tools: [new \Anthropic\Messages\ToolBash20250124()]` |

input 含 command 字符串或 restart。先处理 restart 并回传重置确认，否则执行命令并返回 stdout 与 stderr。命令属于外部输入，应在隔离环境中执行，限制可执行项与 shell 操作符，设置超时及资源边界并记录动作；不能只靠黑名单。

<a id="text-editor-tool-declaration"></a>
### 文本编辑

```json
{"type": "text_editor_20250728", "name": "str_replace_based_edit_tool"}
```

可用 max_characters 限制 view 长度。各语言准确类型见其 tool-use.md，不从 Java 类名推断其他语言。

所有路径先规范化并确认仍在固定工程根内；处理 ..、符号链接、根外绝对路径和编码后的路径越界。不要直接用模型给出的路径执行 open、writeFile 或 unlink。

| command | 参数 | 行为 |
|---|---|---|
| view | path、可选 view_range | 读取文件或目录 |
| create | path、file_text | 创建或覆盖；已有文件先按约定保护 |
| str_replace | path、old_str、new_str | 精确替换一处，0 或多匹配报错 |
| insert | path、insert_line、insert_text | 在指定行后插入，0 为开头 |

两种工具出错均回传匹配 ID 的 tool_result，设置 is_error，不吞掉失败。

<a id="structured-outputs"></a>
## 结构化输出

通过 JSON 输出 output_config.format 或严格工具参数 strict，约束响应及参数，不是另一种工具。支持型号与 CMEK 等条件查平台和模型资料：CMEK 组织的 Fable／Mythos 不提供严格工具与 JSON 输出，应省略对应参数并在应用校验。

SDK 支持时优先 `client.messages.parse()` 自动校验。直接 create 使用 output_config.format；部分 helper 的 output_format 是便利参数，不能当作所有端点都支持的顶层字段。

<a id="json-schema-limitations"></a>
### Schema 边界

支持 object、array、string、integer、number、boolean、null，以及 enum、const、anyOf、allOf、$ref／$def；字符串格式包括 date-time、time、date、duration、email、hostname、uri、ipv4、ipv6、uuid。对象要求 additionalProperties 为 false。

不支持递归、数值 minimum／maximum／multipleOf、字符串 minLength／maxLength、复杂数组约束或其他 additionalProperties 值。Python、TypeScript helper 可移除服务端不支持的约束并在客户端校验；不能假定所有 SDK 都执行相同转换。

<a id="important-notes"></a>
### 结果处理

新 schema 首次有编译延迟，同 schema 的编译缓存按资料描述为 24 小时。refusal 可能不符合 schema，max_tokens 可能截断，均需处理。引用和消息 prefill 与其不兼容；批处理、流式、计数和 thinking 的组合仍按版本与平台确认。

<a id="tips-for-effective-tool-use"></a>
## 使用检查

1. 描述说明何时调用，名称与参数清楚。
2. 执行前校验输入并处理访问边界。
3. 失败回传可理解的结果，允许模型调整。
4. 工具集合聚焦当前任务，大规模集合按需发现。
5. 在已有授权内检查真实调用、组合与异常场景；定义了工具不等于已经执行验证。

完整文档：`https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview`。
