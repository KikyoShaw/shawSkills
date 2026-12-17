<a id="upgrading-the-anthropic-python-sdk-0x---1x"></a>
# `anthropic` Python SDK：从 0.x 升级到 1.x

> 通过 `/sw-claude-api upgrade` 进入时，按下述顺序执行实际升级，不要只复述步骤。修改任何文件前先执行步骤 0。本文档中的运行步骤仅用于用户授权的升级任务。

`anthropic` 1.x 相对最后一个 0.x 版本改动较小：既有方法未重新组织，也无须引入新模式；移除了长期弃用接口，HTTP 层从 `httpx` 迁至持续维护的分支 `httpx2`，最低 Python 版本提高到 3.10。多数修改是机械替换，安装 1.x 后可用 `pyright` / `mypy` 辅助核对。

权威清单是 SDK 仓库的 `MIGRATION.md`，获取位置见 `shared/live-sources.md` 的 SDK 大版本升级指南。可访问时先读取；如有冲突，以该指南为准并在报告中说明。本技能其他 Python 文件可能仍包含 0.x 细节；项目使用 1.x 时，优先遵循本文件。

<a id="step-0-confirm-scope-current-version-and-target"></a>
## 步骤 0：确认范围、现版本和目标版本

**范围：** 已明确的范围直接沿用；否则在修改前一次询问整个工作目录、指定子目录或指定文件，并等待选择。只有 `upgrade`、`upgrade python` 或“升级到 anthropic v1”仍不明确；`upgrade python src/` 中的路径就是范围。所选代码上层的根依赖清单和锁文件（`pyproject.toml`、`requirements*.txt`、`setup.py` / `setup.cfg`、`Pipfile`、`uv.lock`、`poetry.lock`）随代码纳入范围，确认时说明。

**现版本：** 读取声明依赖；环境可用且获准运行时，用 `python -c "import anthropic; print(anthropic.__version__)"` 查看已安装版本。已为 1.x 则只清理调用点，不重复提升依赖。裸脚本目录或传递依赖未声明 `anthropic` 时，不凭空新建清单；修改代码并在报告中给出安装命令。

**目标版本：** 本文件只升级至发送 API 版本 `2023-06-01` 的 1.x。发送 `2026-10-21` 的 2.x 应走 `shared/api-version-migration.md`；该流程保留 1.x 时再回到这里。写精确版本前，用 `pip index versions anthropic` 或 `curl -s https://pypi.org/pypi/anthropic/json` 的 `releases` 确认 1.x 已发布，选择查到的最新 1.x。不存在则停止并说明，不能写不可安装依赖；离线无法核实时用 `>=1,<2`，在报告列明未核实的版本约束。

范围位于 Git 仓库时，编辑前查看 `git status`；意外变化可能来自并发操作，应先查明再继续。

<a id="step-1-inventory-the-call-sites"></a>
## 步骤 1：清点调用点

在范围内按下表搜索，字面量用 `rg -n -F`，排除虚拟环境、`.git`、构建产物和第三方副本。保存命中清单，供实施和末尾复核使用。

| 搜索信号 | 目的 | 对应步骤 |
|---|---|---|
| 清单、CI、`tox.ini`、`noxfile.py`、`.python-version`、`Dockerfile` 中的 `requires-python`、`python_requires`、`python-version`、`py39`、`3.9` | Python 3.9 下限 | 2 |
| 清单 / 锁文件中的 `anthropic`；`httpx-aiohttp`、`httpx_aiohttp` | 待调整的依赖 | 2 |
| `import httpx`、`from httpx` | 可能向 SDK 传入 HTTP 对象的模块 | 3 |
| `respx`、`pytest_httpx` / `httpx_mock`、`vcr`、`MockTransport`；`HTTPXClientInstrumentor` / `opentelemetry.instrumentation.httpx`、`HttpxIntegration` | 会静默失去 SDK 流量的 HTTP 模拟和追踪 / APM | 3 |
| `with_raw_response` | 原始响应调用 | 4 |
| `LegacyAPIResponse`、`_legacy_response` | 已删除类的导入 / 注解 | 4 |
| `completions.create`、`HUMAN_PROMPT`、`AI_PROMPT`、`max_tokens_to_sample` | 已移除 Text Completions API | 5 |
| `temperature`、`top_p`、`top_k` 的关键字参数和字典键 | 被移除的采样参数，仅计算传入 SDK 的命中 | 6 |
| `output_format` | 区分原始字典与保留的 `output_format=Model` | 6 |
| `BetaBase64PDFBlockParam`、`READ_MAX_BYTES`、从 `anthropic` 导入的 `ProxiesTypes` / `Transport`、从 `anthropic._types` 导入的 `AsyncTransport` / `ProxiesDict` | 重命名 / 删除的导出 | 7 |
| 传入 `stream=` 的 `.parse(` | `messages.parse(stream=...)` | 8 |
| `compaction_control` | 运行器客户端压缩 | 8 |
| `client.get` / `post` / `put` / `patch` / `delete` 中值为 `bytes` 的 `body=`，包括 `b"..."`、`.encode()`、字节变量 | 原始请求体 | 8 |
| 针对 `Stream` / `AsyncStream` 的 `isinstance(` | 消息流类型检查 | 8 |
| `default_headers`、`extra_headers`、`ANTHROPIC_CUSTOM_HEADERS` | 请求头大小写重复 / `bytes` 值 | 9 |
| `AnthropicBedrock(`、`AsyncAnthropicBedrock(` | 依赖旧区域回退的客户端 | 10 |

逐项分类后修改：SDK 调用点；无关同名用法（其他服务的 `httpx`、`urllib.parse`、Pydantic `.parse_obj`、温控变量等，保留）；测试（同步修改且保留测试意义）；范围内文档、README、notebook（同步修改，`.ipynb` 须编辑单元源和 `%pip install`，保持 JSON 有效）。不修改已安装包或第三方副本。

<a id="step-2-environment---python--310-and-the-dependency-pins"></a>
## 步骤 2：Python ≥3.10 与依赖约束

- **需决策：Python 下限。** 1.x 要求 3.10+。项目仍声明 / 测试 3.9 时，将下限和 CI 矩阵调整作为独立改动提出，不能静默修改；涉及 `requires-python`、分类器、tox/nox 环境、CI 矩阵、`python:3.9` 镜像。Python 3.9 上 `pip` 仍解析到最后一个 0.x，直到迁移环境才受影响。
- **破坏性变化：`anthropic` 依赖。** 保持清单原风格：范围用 `anthropic>=1,<2`，兼容版本用 `anthropic~=1.0` 或 Poetry `^1.0`，精确固定则使用步骤 0 实查的最新 1.x。`[bedrock]`、`[vertex]`、`[aiohttp]` extras 不变。可执行时用项目工具重建锁文件（`uv lock`、`poetry lock`、`pip-compile`、`pipenv lock`），否则给出准确命令。
- **`httpx-aiohttp`：** 若仅为 `DefaultAioHttpClient()` 而固定，可移除；aiohttp 传输现已包含在 SDK 内，extra 只安装 `aiohttp`。
- **`httpx2` / `httpx`：** 直接导入 `httpx2` 的项目应显式声明它。版本线从 2.0 开始，用 `httpx2>=2.0` 或 SDK 实际解析版本，不能照抄旧 `httpx` 的 `>=0.27`。仅项目仍用于其他服务时保留 `httpx`。

Pydantic v1 / v2 均继续支持，其余环境要求不变。

<a id="step-3-httpx---httpx2-only-where-objects-cross-the-sdk-boundary"></a>
## 步骤 3：跨 SDK 边界的 `httpx` 对象迁至 `httpx2`

`httpx2` 是保持类与行为兼容的持续维护分支。只影响传给 SDK 或从 SDK 返回的 HTTP 对象；`timeout=30.0`、`max_retries=3` 等普通值无须修改。

- **传入对象：** `Timeout`、`Limits`、`HTTPTransport` / `AsyncHTTPTransport` / `MockTransport`、作为 `http_client=` 的 `Client` / `AsyncClient` 必须来自 `httpx2`。旧客户端会在构造时报 `TypeError`。同时迁移自定义中间层：`TracingTransport(httpx.BaseTransport)`、委托的内部传输、`httpx.Auth`、`event_hooks` 注解，否则内部仍可能产出旧 `httpx.Response`。模块仅为 SDK 使用 HTTP 库时可写 `import httpx2 as httpx`；混用其他服务则同时导入，只迁移 SDK 对象。可优先使用保持原名且已采用 httpx2 的 `anthropic.Timeout`、`DefaultHttpxClient`、`DefaultAsyncHttpxClient`、`DefaultAioHttpClient`。

```python
# Before
import httpx
from anthropic import Anthropic, DefaultHttpxClient

client = Anthropic(
    timeout=httpx.Timeout(60.0, connect=5.0),
    http_client=DefaultHttpxClient(proxy="http://proxy.example", transport=httpx.HTTPTransport(retries=1)),
)

# After
import httpx2 as httpx
from anthropic import Anthropic, DefaultHttpxClient

client = Anthropic(
    timeout=httpx.Timeout(60.0, connect=5.0),
    http_client=DefaultHttpxClient(proxy="http://proxy.example", transport=httpx.HTTPTransport(retries=1)),
)
```

- **另一方案，需决策：应用全进程别名。** 应用与其他代码共享客户端、传输、异常类型，或依赖修补 `httpx` 的追踪 / 模拟工具时，可在入口最开头调用 `httpx2.alias_httpx()`。它必须早于任何 `httpx` / `httpcore` 导入，否则抛出 `RuntimeError`；重复调用无效。仅应用可选，库不能替用户修改整个进程，应在库中改导入。报告说明选择及原因。

```python
# the very first lines of the application's entry point
import httpx2

httpx2.alias_httpx()

import httpx  # now the httpx2 module: httpx.Client is httpx2.Client
```

- **返回对象：** `APIStatusError.response`、`APIConnectionError.request`、原始 / 流式响应上的 `.http_response` / `.headers` / `.url`、HTTP 钩子参数，以及底层方法的 `cast_to=httpx.Response` 都变为同属性的 `httpx2` 类型。只需调整对应 `isinstance` 和类型注解。
- **已移除导出：** `anthropic.Transport` / `ProxiesTypes`、`anthropic._types.AsyncTransport` / `ProxiesDict` 改用 `httpx2.BaseTransport`、`AsyncBaseTransport`、`Proxy` 或代理 URL 字符串。
- **追踪与测试：** `HTTPXClientInstrumentor`、Sentry HTTP 集成、`respx`、`pytest-httpx`、`vcrpy` 仍能导入，但因修补旧包而静默看不到 SDK 请求。应用入口先调用 `alias_httpx()`；pytest 用尽早加载的插件，早于这些依赖及测试模块。不要凭空依赖 `*-httpx2` 包；必须先核实真实有效发布。

```python
# tests/_alias_httpx.py
import httpx2

httpx2.alias_httpx()  # `import httpx` / `import httpcore` now resolve to httpx2 / httpcore2
```

```toml
# pyproject.toml
[tool.pytest.ini_options]
addopts = "-p tests._alias_httpx"
pythonpath = ["."]
```

合并已有 `addopts`，不要覆盖；`pytest.ini` / `setup.cfg` / `tox.ini` 等价配置同理。传输级模拟如 `httpx2.Client(transport=httpx2.MockTransport(handler))` 只需更换导入和处理器 `Request -> Response` 类型。

<a id="step-4-with_raw_response-returns-apiresponse--asyncapiresponse"></a>
## 步骤 4：`.with_raw_response` 返回 `APIResponse` / `AsyncAPIResponse`

原来两种客户端均返回 `LegacyAPIResponse`，现在与 `.with_streaming_response` 使用相同类型。异步客户端读取响应体须 `await`；应依据实际客户端或调用点的 `await` 判断，不能只看外层函数。

| 0.x：`LegacyAPIResponse` | 1.x 同步 | 1.x 异步 |
|---|---|---|
| `r.parse()` | `r.parse()` | `await r.parse()` |
| `r.text` | `r.text()` | `await r.text()` |
| `r.content` | `r.read()` | `await r.read()` |
| 仅 `r.http_response.json()` | `r.json()` | `await r.json()` |
| 仅 `r.http_response.iter_bytes()` 等 | `r.iter_bytes()` / `.iter_text()` / `.iter_lines()` | `async for chunk in r.iter_bytes():` 等 |
| `.headers`、`.status_code`、`.url`、`.request_id`、`.retries_taken`、`.http_response`、`.elapsed` | 不变 | 不变，普通属性不 `await` |

```python
# Before (async client)
raw = await client.messages.with_raw_response.create(...)
print(raw.headers["request-id"], raw.text)
message = raw.parse()

# After
raw = await client.messages.with_raw_response.create(...)
print(raw.headers["request-id"], await raw.text())
message = await raw.parse()
```

沿变量、返回值和 fixture 确认来源确实为 `.with_raw_response.`，只改对应 `.parse()` / `.text`，避免重复 `await`。旧类型导入 / 注解改为 `anthropic.APIResponse` / `AsyncAPIResponse`。原 `.http_response` 读取仍可用，无须强改；`.with_streaming_response` 不变。

<a id="step-5-text-completions---messages-the-one-non-mechanical-change"></a>
## 步骤 5：Text Completions 迁至 Messages

已删除 `client.completions.create()`（`/v1/complete`）、`Completion` 类型、`anthropic.HUMAN_PROMPT` / `AI_PROMPT`，包括 Bedrock 对应接口。迁至 `client.messages.create()`：

- 提示串改为 `messages=[{"role": "user", "content": "..."}]`；首个 `HUMAN_PROMPT` 之前的指令改为 `system=`，交替标记改为 user / assistant 消息。
- `max_tokens_to_sample=` 改为 `max_tokens=`；保留 `stop_sequences=`；采样参数按步骤 6。
- `completion.completion` 改为拼接 `message.content` 的文本块。`stop_sequence` / `max_tokens` 仍可用，正常结束变为 `end_turn`。
- 流式 completions 改为 `client.messages.stream(...)` 和 `text_stream`。

```python
# Before
from anthropic import AI_PROMPT, HUMAN_PROMPT

completion = client.completions.create(
    model="claude-2.1",
    max_tokens_to_sample=256,
    prompt=f"{HUMAN_PROMPT} Why is the sky blue?{AI_PROMPT}",
)
print(completion.completion)

# After
message = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=256,
    messages=[{"role": "user", "content": "Why is the sky blue?"}],
)
print("".join(block.text for block in message.content if block.type == "text"))
```

**模型需决策：** 仍在服务的模型保持不变；已退役的 `claude-2.x`、`claude-instant-*` 与 SDK 无关，始终可能 404。该流程原定退役模型替换目标为 `claude-opus-5-5`，更换必须在报告突出说明，并指向 `/sw-claude-api migrate` 核对新模型提示词，见 `shared/prompt-audit.md`；不能只因升级 SDK 就擅自提升仍有效的模型。

<a id="step-6-removed-request-parameters"></a>
## 步骤 6：移除的请求参数

**采样参数：** `temperature`、`top_p`、`top_k` 已从 `messages.create()` / `.stream()` / `.parse()`、beta 对应接口和 `tool_runner()` 签名删除，传入为 `TypeError`。批次 `params` 类型也不再声明这些键，类型检查会报错，运行时仍会透传。一般应删除，但须区分 SDK、API 日期和模型三层约束：

- API `2023-06-01` 本身未移除这些参数；API `2026-10-21` 在所有模型上拒绝，见 `shared/api-version-migration.md`。
- Opus 4.7 及以后传入任意值（含默认值）返回 400；Claude Sonnet 5.5/5、Claude Haiku 5.5 拒绝非默认值。
- 更早且仍在服务的模型接受，包括 Opus 4.6、Sonnet 4.6、Haiku 4.5，以及 2027-01-22 退役前的 Opus 4.5。Bedrock / Vertex AI 更早模型按平台自己的退役日历。
- **需决策：** 升级后仍发送 `2023-06-01`、固定模型接受参数、且代码有确定性要求或 temperature 对照等明确依赖时，通过 `extra_body={"temperature": 0.2}` 保留；批次则保留 `params` 中的键并说明透传。在报告列出这些例外。已退役模型先走 `migrate`，由替换模型决定参数去留。
- 仅为断言采样参数透传的测试，应改为断言仍存在的 `stop_sequences`、`metadata`、`service_tier`、`max_tokens`，保持测试意义。

```python
# Before
client.messages.create(..., model="claude-sonnet-4-6", temperature=0.2)

# After (only when the pinned model accepts it, the code depends on it, and the code sends 2023-06-01)
client.messages.create(..., model="claude-sonnet-4-6", extra_body={"temperature": 0.2})
```

**原始 `output_format` 字典：** `beta.messages.create()`、`beta.messages.count_tokens()`、批次参数已移除该字段；此前接受字典的 `messages.stream()` / `.count_tokens()` / `beta.messages.stream()` 现在也会对字典抛 `TypeError`。迁为 `output_config={"format": {...}}`，与已有 effort 等配置合并。辅助接口的 `output_format=SomeModel` 类参数仍保留：包括 `parse()`、`stream()`、`tool_runner()`、非 beta `messages.count_tokens()`。`beta.messages.count_tokens()` 过去只接受字典，现在完全无此参数。必须按值是字典还是类来区分。

```python
# Before
client.beta.messages.create(..., output_format={"type": "json_schema", "schema": Order.model_json_schema()})

# After
client.beta.messages.create(..., output_config={"format": {"type": "json_schema", "schema": Order.model_json_schema()}})
# or, usually better: client.beta.messages.parse(..., output_format=Order)
```

<a id="step-7-renamed-and-removed-names-pure-renames"></a>
## 步骤 7：名称替换

替换导入和全部引用；对应替代类型相同。

| 已删除名称 | 替代 |
|---|---|
| `anthropic.types.beta.BetaBase64PDFBlockParam` | `anthropic.types.beta.BetaRequestDocumentBlockParam` |
| `anthropic.Transport` / `ProxiesTypes`，`anthropic._types.AsyncTransport` / `ProxiesDict` | `httpx2.BaseTransport` / `Proxy` / `AsyncBaseTransport` |
| `anthropic.HUMAN_PROMPT` / `AI_PROMPT` | 无直接替代，按步骤 5 |
| `anthropic.lib.tools.agent_toolset.READ_MAX_BYTES` | `anthropic.lib.tools.agent_toolset.DEFAULT_MAX_FILE_BYTES` |

<a id="step-8-removed-helper-arguments-and-behaviour"></a>
## 步骤 8：辅助参数和行为变化

`messages.parse(..., stream=True)` 及 beta 对应参数已删除，此前也不会真正流式输出。用支持相同结构化类型的流式辅助接口；`stream=False` 则仅删除参数。

```python
# Before
result = client.messages.parse(..., output_format=Order, stream=True)

# After
with client.messages.stream(..., output_format=Order) as stream:
    order = stream.get_final_message().parsed_output
```

`tool_runner(compaction_control=...)` 客户端压缩已删除，改为服务端压缩。沿用旧阈值；API 最低 50,000，小于此值时提高并在报告说明。

```python
# Before
runner = client.beta.messages.tool_runner(..., compaction_control={"enabled": True, "context_token_threshold": 100_000})

# After
runner = client.beta.messages.tool_runner(
    ...,
    betas=["compact-2026-01-12"],
    context_management={"edits": [{"type": "compact_20260112", "trigger": {"type": "input_tokens", "value": 100_000}}]},
)
```

自行重建 `messages` 的外层循环必须追加完整 `message.content`，包括压缩块，见 `python/claude-api/README.md`。

底层 `client.get/post/put/patch/delete` 的 `body=` 现始终 JSON 序列化；原始字节和上传流迭代器改用 `content=`。

```python
# Before
client.post("/v1/example", body=b"raw payload", cast_to=httpx.Response)

# After
client.post("/v1/example", content=b"raw payload", cast_to=httpx2.Response)
```

针对 `client.messages.stream()` 的 `isinstance(x, anthropic.Stream)` / `AsyncStream` 现为 `False`，兼容层与弃用警告已删除。应检查 `anthropic.lib.streaming.MessageStream` / `AsyncMessageStream`；只有原始 `create(stream=True)` 返回值继续用 `Stream`。

<a id="step-9-header-names-are-matched-case-insensitively"></a>
## 步骤 9：请求头不区分大小写

`default_headers`、`extra_headers`、`with_options(default_headers=...)` 和 `ANTHROPIC_CUSTOM_HEADERS` 合并时不区分大小写，后值覆盖前值，包括 SDK 自带请求头；`omit` 同样处理。通常无须改。仅处理两类命中：依赖不同大小写同时发出同一请求头的情况，需决策合并为逗号连接值；`bytes` 值现会报错，需 `.decode()`。

<a id="step-10-bedrock---a-region-is-required"></a>
## 步骤 10：Bedrock 必须指定区域

`AnthropicBedrock()` / `AsyncAnthropicBedrock()` 未配置区域时，以前警告并回退 `us-east-1`，现在构造即抛 `ValueError`。解析顺序为 `aws_region=` → `AWS_REGION` / `AWS_DEFAULT_REGION` → boto3 会话 / `aws_profile` 中的区域，现已支持 profile 区域读取。检查环境文件、Dockerfile、部署清单和仓库内 AWS 配置，已能证明提供区域则不改；无法确认时列为待补 `aws_region=` 或 `AWS_REGION`，不能猜区域。只有用户确认旧隐式默认确为实际区域时才固定 `us-east-1`。

Bedrock 未识别的流事件现会跳过；已知案例为 `amazon-bedrock-invocationMetrics`。仅过滤它的代码可删，实际消费指标的代码在 1.x 会失去数据，必须在报告列明；SDK 建议此类用户提交 issue。

<a id="step-11-verify"></a>
## 步骤 11：验证

仅在实际升级任务且执行已获授权时进行：

1. 重跑步骤 1 搜索，逐项解释残余命中，如无关 `httpx`、`Raw*` 名称、保留的 `output_format=Model`。
2. 执行 `python -m compileall -q <scope>`；配置了类型检查器则运行，1.x 漏改大多会报类型错误。测试套件可在无凭据条件运行时再执行。
3. 已安装 1.x 时，运行 `python -c "import anthropic, httpx2; print(anthropic.__version__)"`。

<a id="step-12-report"></a>
## 步骤 12：报告

先给结果，再列按步骤归类的修改数量和关键文件；明确需用户决策的 Python 下限 / CI、导入或全进程别名、采样依赖、Completions 模型、重复请求头、Bedrock 区域和指标。若引入 `httpx2`，说明它是 SDK 自身使用的 HTTP 依赖，由原作者维护、Pydantic 发布的 httpx 分支（`github.com/pydantic/httpx2`），版本线为 2.x，以便审查供应链。

列明未核实内容，如离线无法查看 PyPI、无类型检查器、测试或 hooks 依赖尚未安装；给出准确安装 / 锁文件命令，必要时包括 `pip uninstall httpx-aiohttp`，不能把未执行写成通过。

<a id="checklist"></a>
## 检查清单

- [ ] `anthropic` 按原风格迁至 1.x，锁文件已更新或给出命令。
- [ ] Python ≥3.10 和 CI 矩阵作为独立决策说明。
- [ ] SDK 边界对象（自定义传输、认证、钩子）均使用 httpx2，或应用入口先启用别名；覆盖 HTTP 模拟 / 追踪；处理 `httpx-aiohttp`，直接导入时声明 `httpx2>=2.0`。
- [ ] 原始异步响应体读取正确 `await`，同步 / 异步 `.text` 与 `.content` 改为方法，替换旧类型。
- [ ] Completions 迁至 Messages，并说明模型选择。
- [ ] 采样参数删除或仅在满足 API 日期、模型与业务依赖时透传；所有原始 `output_format` 字典迁移，辅助类参数保留。
- [ ] PDF 类型、传输 / 代理导出、`READ_MAX_BYTES` 全部替换。
- [ ] `parse(stream=)`、客户端压缩、字节 `body=`、流类型检查均处理。
- [ ] 重复大小写请求头和字节值已处理。
- [ ] Bedrock 未知区域明确列出，未猜测；指标消费者已说明。
- [ ] 如实记录步骤 11 的实际执行情况，并完成步骤 12 报告。
