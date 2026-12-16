# MCP 服务器评测指南

<!-- 已整理评测流程、命令示例和运行边界。 -->

示例答案仅用于展示格式，正式评测前须通过目标服务核实。运行与联网按当前任务授权执行。

<a id="overview"></a>
## 一、用途与评测目标

本指南用于编写 MCP 服务器评测，检验模型能否只依靠所提供的 MCP 工具，回答真实、复杂的问题。

衡量服务器质量，不能只看工具数量或功能是否齐全，还要看输入输出 schema、工具描述、参数说明及实际返回内容，能否帮助没有额外业务背景的模型完成困难的信息检索任务。

<a id="quick-reference"></a>
### 快速参考

- 正式评测集包含 **10 道人类可读的问题**。
- 每题必须独立，只需要**只读、非破坏、幂等**操作，不依赖其他题目或预先写入的数据。
- 每题需要多步探索和多次工具调用，复杂题可能需要数十次调用。
- 每题只有一个事先核实、长期稳定、可直接进行字符串比较的答案。
- 正式题目必须来自真实服务内容；仅有格式示例或想象出的答案，不能视为完成评测集。

<a id="output-format"></a>
### XML 契约速览

```xml
<evaluation>
   <qa_pair>
      <question>在这里填写问题，并明确需要的答案格式。</question>
      <answer>单一、可核实的答案值</answer>
   </qa_pair>
</evaluation>
```

标签必须保留为 `evaluation`、`qa_pair`、`question`、`answer`，不得翻译。正式文件在 `evaluation` 中放入 10 个 `qa_pair`；每对包含一个 `question` 和一个 `answer`。XML 文本中的 `&`、`<` 等保留字符须按 XML 规则转义。答案字段只写最终值，不写推理、解释或额外标签。

---

<a id="purpose-of-evaluations"></a>
<a id="evaluation-overview"></a>
## 二、题目设计要求

题目应真实、清楚、简洁，最终目标无歧义；其难度来自多步查找、关联和分析，而非缺少必要条件。出题者须提前找到唯一答案。

<a id="question-guidelines"></a>
<a id="core-requirements"></a>
### 独立性与只读要求

1. **每道题都必须独立。** 不依赖另一题的答案，也不假设其他题目已经创建、修改或删除过数据。同一道题内，后续步骤可以使用前序步骤发现的信息。
2. **只能使用只读、非破坏、幂等操作。** 不应要求通过修改状态获得答案，也不能用会产生业务副作用的调用代替查询。
3. **保持真实且复杂。** 题目应对应人类确实关心的任务，并需要多次工具调用，必要时可达数十次。

<a id="complexity-and-depth"></a>
### 探索深度与难度

4. **设计多跳问题。** 将大问题拆成需要依次解决的子问题，使每一步利用同一道题内前序步骤的结果。
5. **允许深入分页与历史查询。** 可以要求遍历多页结果，或从一至两年前的记录中找到不易发现的信息。
6. **要求理解上下文。** 可以使用需要证据支持的 True/False 判断，或需要分别检索多个假设的选择题，而不是只检索表面事实。
7. **避免一次关键词搜索就能解答。** 不直接给出目标内容的独特标题或精确关键词；使用同义表达、相关概念或转述，要求多次搜索、关联记录、提取上下文后推导答案。

<a id="tool-testing"></a>
### 工具覆盖与信息处理

8. **检验返回数据是否有用。** 题目可以涉及较大的 JSON 对象或列表，并要求模型处理不同形态的数据，例如：
   - ID 与名称；
   - 时间戳、日期时间、月份、日期、年份、秒数；
   - 文件 ID、名称、扩展名、MIME 类型；
   - URL、GID 等标识。

   重点是发现工具是否提供完成任务所需的信息，以及返回内容是否过多、难以处理。
9. **以真实人类用途为主。** 大多数题目应是用户确实会请模型协助完成的信息检索任务。
10. **允许数十次调用。** 这能检验有限上下文下的任务完成能力，也能帮助发现工具是否需要减少无关返回内容。
11. **保留需要判断的探索线索。** 可以让目标线索或工具选择具有一定歧义，检验模型的消歧能力；但题目最终仍须指向**唯一、可核实的答案**，不能留下多个同样成立的结果。

<a id="stability"></a>
### 稳定性与能力边界

12. **避免答案随时间变化。** 不依赖“当前状态”，例如某帖当前的反应数、某线程当前的回复数、某频道当前的成员数。优先使用已结束的讨论、已交付的项目、已完成的历史事件及固定时间窗口；仍需确认这些记录不会继续被修改。
13. **不要为了迁就工具而降低题目难度。** 可以保留有业务依据、但现有工具暂时无法回答的挑战题，用于暴露能力缺口。出题者仍须提前掌握可核实的真实答案，并在复核时标明缺口；不得用编造答案代替事实。题目可要求指定的日期时间、epoch 时间等格式，但最终结果仍应满足单值字符串契约。

---

<a id="answer-guidelines"></a>
## 三、答案要求

<a id="verification"></a>
### 可验证性

答案通过**直接字符串比较**判定。若同一答案可能有多种写法，必须在问题中约定唯一格式，例如：

- “使用 `YYYY/MM/DD` 格式。”
- “只回答 `True` 或 `False`。”
- “只回答 `A`、`B`、`C` 或 `D`，不要添加其他内容。”
- “只输出数字，保留两位小数，不要附带单位。”

答案应是一个可验证值，例如用户名、显示名、姓名、频道名称或 ID、消息文本或 ID、URL、标题、数字、时间戳、日期时间、布尔值、邮箱、电话号码、文件名或扩展名、选择题选项。一般不要求特殊排版或复杂结构。

<a id="readability"></a>
### 人类可读性

绝大多数答案应采用人类可读的形式，例如名称、日期时间、文件名、消息原文、URL、yes/no、true/false 或 a/b/c/d。允许使用不透明 ID，但不应让它们成为主要答案形式。

<a id="stability-1"></a>
### 稳定且唯一

- 从已结束、已交付、已有结论的内容中出题。
- 使用明确的历史范围和已封闭的事件，减少未来新增内容对答案的影响。
- 条件必须足够具体。例如查询论文名称时，应避免后续发表的同主题论文也符合题意。
- 确保答案清楚、唯一，并能通过 MCP 工具取得；工具缺口题按前述要求明确记录缺口。

<a id="diversity"></a>
### 多样性与结构限制

评测集应覆盖多种单值答案：用户相关的名称、邮箱或 ID；频道相关的名称、主题或 ID；消息相关的文本、时间戳、月份、日期或年份等。

通常不要使用列表、复杂对象、多个 ID 或字符串，也不要要求开放式自然语言论述。只有在结果能被稳定复现，并且顺序、格式都唯一、可直接比较字符串时，才考虑例外；优先将题目收敛成一个数字、名称或明确选项。

---

<a id="evaluation-process"></a>
## 四、创建评测的流程

以下步骤适用于未来真正创建评测集时。需要可访问的真实 API、MCP 服务及相应凭据；不能把示例数据当成真实服务证据。

<a id="step-1-documentation-inspection"></a>
### 第一步：阅读 API 文档

了解目标 API 的端点和功能。若文档存在歧义，在获准联网的环境中补充查阅资料。可并行安排独立的文档研究，但此阶段各执行者只读本地或网页文档。

<a id="step-2-tool-inspection"></a>
### 第二步：查看工具定义

列出 MCP 服务器暴露的工具，理解输入输出 schema、工具说明和参数描述。此阶段只查看定义，**不调用业务工具**。

<a id="step-3-developing-understanding"></a>
### 第三步：建立任务理解

反复执行前两步，逐步明确可设计的任务及工具边界。整个出题流程不阅读**被评测 MCP 服务器自身的实现代码**，以模拟没有额外实现背景的使用者。依据文档与工具定义，构思合理、真实且困难的任务。

此限制针对被评测服务器；本文件对随附评测运行器的参数和行为说明来自运行器源码，不等同于阅读被测服务器实现。

<a id="step-4-read-only-content-inspection"></a>
### 第四步：只读探索真实内容

理解 API 和工具后，才使用 MCP 工具探索真实数据：

- 只使用只读、非破坏、幂等操作，寻找可出题的具体用户、频道、消息、项目、任务等。
- 不调用任何修改状态的工具，不阅读被测服务器实现代码。
- 可以并行探索彼此独立的内容，但每个执行者都受相同的只读约束。
- 采用增量、小批量、有目标的调用，防止大量返回内容耗尽上下文。
- 工具提供 `limit` 时，将探索请求的 `limit` 设为小于 10，并通过分页逐步读取；不要凭空传入工具 schema 不支持的参数。

<a id="step-5-task-generation"></a>
### 第五步：生成 10 道题

完成真实内容探索后，按本指南编写 10 道人类可读的问题及已知答案。题目应能通过 MCP 工具解答；如特意保留能力缺口题，应明确其依据及现有工具缺口。

<a id="verification-process"></a>
### 第六步：独立核实答案

1. 检查 XML 结构及每题的输出格式约定。
2. 逐题重新尝试解答，使用真实 MCP 服务和工具核实正确答案；可并行解决独立题目。
3. 标记任何需要写入、破坏性操作或其他副作用的题目。
4. 汇总正确答案，修正答案字段中的错误。
5. 删除需要写入或破坏性操作的 `qa_pair`；补齐并核实替代题，使正式集合仍满足 10 题要求。

先汇总证据与答案，再统一更新文件。仅凭题面“看起来合理”不能代替真实服务验证。

<a id="tips-for-creating-quality-evaluations"></a>
### 质量提示

先思考并规划，再生成题目；有独立探索空间时合理并行；以真实用途为核心，保留足够难度；通过历史事件和封闭范围保证稳定性；亲自用 MCP 工具复核答案，并依据发现迭代题目和工具设计。

---

<a id="output-format-1"></a>
## 五、XML 结构与示例

以下样例只展示写法，**不是已在真实服务核实的正式题库**。每个 `answer` 保留上游原值，整理不表示已验证该值。涉及“最多”“最高”等比较的题目，正式使用前须核实范围、并列情况及历史数据稳定性；不能直接把持续变化的当前星标数当成稳定答案。

```xml
<evaluation>
   <qa_pair>
      <question>查找在 2024 年第二季度创建、已完成任务数最多的项目。项目名称是什么？</question>
      <answer>Website Redesign</answer>
   </qa_pair>
   <qa_pair>
      <question>搜索带有“bug”标签且于 2024 年 3 月关闭的问题。哪位用户关闭的问题最多？请提供其用户名。</question>
      <answer>sarah_dev</answer>
   </qa_pair>
   <qa_pair>
      <question>查找修改了 /api 目录下文件、且在 2024 年 1 月 1 日至 1 月 31 日期间合并的拉取请求。共有多少位不同的贡献者参与这些拉取请求？</question>
      <answer>7</answer>
   </qa_pair>
   <qa_pair>
      <question>在 2023 年之前创建的仓库中，查找星标数最多的仓库。仓库名称是什么？</question>
      <answer>data-pipeline</answer>
   </qa_pair>
</evaluation>
```

<a id="evaluation-examples"></a>
### 适合的题目示例

<a id="good-questions"></a>
**示例一：需要深入探索的多跳问题（GitHub MCP）**

```xml
<qa_pair>
   <question>查找在 2023 年第三季度被归档、且在此之前曾是组织内被 fork 次数最多的项目所在仓库。该仓库的主要编程语言是什么？</question>
   <answer>Python</answer>
</qa_pair>
```

它要求多次搜索归档仓库、判断归档前的 fork 排名，再读取仓库语言信息。结果是单一可验证值。正式使用时，需要服务确实提供可核实的归档前历史信息，不能以当前排名替代。

**示例二：需要理解上下文，不能只匹配关键词（项目管理 MCP）**

```xml
<qa_pair>
   <question>找到于 2023 年末完成、以改善客户入门体验为目标的项目。项目负责人在完成后创建了一份复盘文档。这位负责人当时的职位名称是什么？</question>
   <answer>Product Manager</answer>
</qa_pair>
```

它没有直接给出项目名称，需要按时间与目标找到已完成项目，结合复盘识别负责人及其当时的职位。答案人类可读，且以已完成工作和历史职位为依据。

**示例三：需要多步聚合（问题跟踪 MCP）**

```xml
<qa_pair>
   <question>在 2024 年 1 月报告且被标记为 critical 优先级的所有缺陷中，哪位处理人在 48 小时内解决其被分配缺陷的比例最高？请提供其用户名。</question>
   <answer>alex_eng</answer>
</qa_pair>
```

它要求按日期、优先级和状态筛选，按处理人分组计算解决比例，并通过时间戳判断 48 小时窗口；记录较多时还需分页。答案是单一用户名，范围限定在历史时期。实际出题还须明确统计口径并排除并列歧义。

**示例四：综合多种数据（CRM MCP）**

```xml
<qa_pair>
   <question>查找在 2023 年第四季度从 Starter 套餐升级到 Enterprise 套餐、且年度合同金额最高的客户。该客户属于哪个行业？</question>
   <answer>Healthcare</answer>
</qa_pair>
```

它要求理解套餐变更、找到指定时间段的升级事件、比较年度合同金额，再关联客户行业信息。答案简单可验证，依据是已完成的历史交易；行业信息也需确认符合题目要求的历史口径。

<a id="poor-questions"></a>
### 不适合的题目示例

**示例一：答案会变化**

```xml
<qa_pair>
   <question>目前有多少个未关闭的问题分配给工程团队？</question>
   <answer>47</answer>
</qa_pair>
```

创建、关闭、重新分配问题都会改变答案，题目依赖动态当前状态，不满足稳定性要求。

**示例二：精确关键词即可解决，难度不足**

```xml
<qa_pair>
   <question>找到标题为“Add authentication feature”的拉取请求，并告诉我是谁创建的。</question>
   <answer>developer123</answer>
</qa_pair>
```

按完整标题搜索即可解决，无需深入探索、上下文理解或综合分析。

**示例三：答案格式不唯一**

```xml
<qa_pair>
   <question>列出所有以 Python 为主要语言的仓库。</question>
   <answer>repo1, repo2, repo3, data-pipeline, ml-tools</answer>
</qa_pair>
```

列表顺序及 JSON、逗号分隔、换行等写法都可能不同，不利于直接字符串比较。更适合询问限定范围内的数量或唯一最值；使用星标等指标时仍须解决稳定性问题。

---

<a id="running-evaluations"></a>
## 六、运行评测

创建并核实评测文件后，可以使用随附的 `scripts/evaluation.py` 运行评测。以下是未来使用说明，不是本次整理要执行的命令。

<a id="setup"></a>
### 环境、依赖和凭据

运行器依赖 Python、Anthropic Python SDK 及 MCP Python SDK。源码使用 `str | None` 等语法，解释器至少需支持 Python 3.10；实际最低版本还受所安装依赖约束。

`requirements.txt` 声明：

```text
anthropic>=0.39.0
mcp>=1.1.0
```

依赖未锁定精确版本；源码导入了 `mcp.client.streamable_http.streamablehttp_client`，所装 MCP SDK 必须实际包含该接口。仅凭声明的版本下限不能保证所有版本均兼容。

从技能目录运行，安装命令为：

```bash
pip install -r scripts/requirements.txt
```

也可以手动安装：

```bash
pip install anthropic mcp
```

运行器直接创建 `Anthropic()` 客户端，默认读取运行器进程的 API 凭据。Bash 设置示例：

```bash
export ANTHROPIC_API_KEY=your_api_key_here
```

Windows PowerShell 设置示例：

```powershell
$env:ANTHROPIC_API_KEY = "your_api_key_here"
```

这与 MCP 服务自身的认证是两套配置。`-e` 给 stdio 子进程传环境变量；`-H` 给 SSE/HTTP 连接传请求头，均不替代运行器所需的 Anthropic 凭据。实际评测会向模型服务发请求并调用真实 MCP 工具，应准备可用模型、网络、服务和对应凭据。

源码默认模型为 `claude-3-7-sonnet-20250219`，可用 `-m MODEL_ID` 指定模型。该值是上游脚本默认值，不代表当前账号仍可使用；实际使用前按账号可用模型选择。每次模型请求的 `max_tokens` 固定为 `4096`，没有对应 CLI 参数。

<a id="evaluation-file-format"></a>
### 评测文件格式

使用前述 XML 契约，例如：

```xml
<evaluation>
   <qa_pair>
      <question>查找在 2024 年第二季度创建、已完成任务数最多的项目。项目名称是什么？</question>
      <answer>Website Redesign</answer>
   </qa_pair>
   <qa_pair>
      <question>搜索带有“bug”标签且于 2024 年 3 月关闭的问题。哪位用户关闭的问题最多？请提供其用户名。</question>
      <answer>sarah_dev</answer>
   </qa_pair>
</evaluation>
```

这段仅演示两题的结构；正式集合仍须包含 10 道已核实的真实题目。`scripts/example_evaluation.xml` 是上游的 5 道数学题格式样例，也不是完整的真实服务评测集。

<a id="running-evaluations-1"></a>
### 传输方式

运行器 CLI 支持 `stdio`、`sse`、`http` 三种传输。

- **stdio**：运行器通过 MCP SDK 自动启动并管理子进程，无须另外手动启动该服务。服务所需的 Python、Node 或其他运行时及业务依赖须已具备。
- **SSE/HTTP**：先单独启动 MCP 服务，运行器再连接指定 URL。`http` 对应 Streamable HTTP，不是任意 REST 端点。

下面的多行命令采用 Bash 的反斜杠续行语法。在 PowerShell 中应写成单行，或改用 PowerShell 自身的续行语法。

`-a`、`-e`、`-H` 都接受一个或多个值。为避免它们吞掉最后的 XML 文件路径，示例使用 `--` 分隔位置参数。同一选项应一次给出全部值：重复写 `-e` 或 `-H` 会仅保留最后一次的列表，不会累加。若服务参数本身以 `-` 开头，还需注意 argparse 的选项解析；当前脚本没有专门的参数透传分隔设计。

#### 本地 stdio 服务

运行器自动启动服务：

```bash
python scripts/evaluation.py \
  -t stdio \
  -c python \
  -a my_mcp_server.py \
  -- evaluation.xml
```

为服务子进程提供多个环境变量：

```bash
python scripts/evaluation.py \
  -t stdio \
  -c python \
  -a my_mcp_server.py \
  -e API_KEY=abc123 DEBUG=true \
  -- evaluation.xml
```

#### SSE 服务

先启动服务，再运行：

```bash
python scripts/evaluation.py \
  -t sse \
  -u https://example.com/mcp \
  -H "Authorization: Bearer token123" "X-Custom-Header: value" \
  -- evaluation.xml
```

#### Streamable HTTP 服务

先启动服务，再运行：

```bash
python scripts/evaluation.py \
  -t http \
  -u https://example.com/mcp \
  -H "Authorization: Bearer token123" \
  -- evaluation.xml
```

<a id="command-line-options"></a>
### 命令行参数

```text
usage: evaluation.py [-h] [-t {stdio,sse,http}] [-m MODEL] [-c COMMAND]
                     [-a ARGS [ARGS ...]] [-e ENV [ENV ...]] [-u URL]
                     [-H HEADERS [HEADERS ...]] [-o OUTPUT]
                     eval_file
```

| 参数 | 含义与约束 |
| --- | --- |
| `eval_file` | 必填位置参数：评测 XML 文件路径。 |
| `-h`, `--help` | 显示帮助。 |
| `-t`, `--transport` | `stdio`、`sse` 或 `http`；默认 `stdio`。 |
| `-m`, `--model` | 模型 ID；默认 `claude-3-7-sonnet-20250219`。 |
| `-c`, `--command` | stdio 服务启动命令，例如 `python`、`node`；选择 stdio 时必须提供。 |
| `-a`, `--args` | stdio 服务命令参数，一次接受一个或多个值。 |
| `-e`, `--env` | stdio 服务环境变量，一次接受一个或多个 `KEY=VALUE`。 |
| `-u`, `--url` | SSE/HTTP 服务 URL；这两种传输必须提供。 |
| `-H`, `--header` | SSE/HTTP 请求头，一次接受一个或多个 `Key: Value`，带空格时使用引号。长参数是单数 `--header`。 |
| `-o`, `--output` | Markdown 报告输出路径；不指定则打印到 stdout。 |

格式不正确的环境变量或请求头会打印提示并跳过；同名键后值覆盖前值。连接工厂内部另接受 `streamable_http`、`streamable-http` 别名，但 CLI 的 `--transport` 不接受这两个别名。

<a id="output"></a>
### 评测输出

报告包含：

- 准确率、平均任务耗时、平均每题工具调用次数、总调用次数。
- 每题问题、预期答案、实际答案、通过状态、耗时及工具调用明细。
- 模型给出的解题步骤摘要及工具反馈。

报告模板仍是上游英文。运行器还会输出连接与任务进度，所以 stdout 不只包含报告正文。指定 `-o` 只保存报告，进度仍写到 stdout。

<a id="save-report-to-file"></a>
保存报告示例：

```bash
python scripts/evaluation.py \
  -t stdio \
  -c python \
  -a my_server.py \
  -o evaluation_report.md \
  -- evaluation.xml
```

### 源码中的实际约束

以下行为根据 `evaluation.py` 与 `connections.py` 静态阅读确认，本次未运行：

- **只读是出题与服务权限要求，不是运行器的强制保护。** 运行器把 `list_tools()` 返回的全部工具交给模型，并按模型选择调用，没有只读白名单、工具注解过滤、写操作确认或权限降级。系统提示也没有强制只读规则。真实评测应由服务权限或仅暴露只读工具保证边界。
- **XML 解析宽于文档契约。** 解析器寻找后代 `qa_pair`，仅取含 `question`、`answer` 的条目，去掉两端空白；不校验根标签名称、恰好 10 题、唯一答案或题目只读性。缺少字段的条目会跳过，空字段不会被主动拒绝。XML 解析异常会打印错误并返回空题集。
- **比较是精确字符串相等。** 模型最终文本中的最后一组 `<response>...</response>` 内容会去掉两端空白，再与去掉两端空白后的 `answer` 比较；大小写、数字格式及内部空白不会归一化。模型还被要求输出 `<summary>` 和 `<feedback>`，无法解答时输出 `<response>NOT_FOUND</response>`。
- **按题串行执行，共用一个 MCP 连接。** 每题重新创建模型消息列表，但服务会话仍共享，因此独立性不能依靠进程重启保证。
- **工具清单和并行调用有既有限制。** 只调用一次 `list_tools()`，未处理工具列表游标分页；一轮模型回复包含多个 `tool_use` 时，只处理第一个，可能遗漏其余调用并导致后续请求不完整。工具结果直接转换为字符串，没有结果裁剪或上下文压缩。
- **没有任务级超时或调用次数上限。** CLI 没有 `--timeout`，代码也未设整题截止时间、最大工具轮数或自行配置重试；底层网络超时、重试和 stdio 关闭细节取决于安装的 SDK 版本。工具调用抛出的普通异常会作为错误文本交回模型；模型请求和连接异常没有统一的恢复流程。
- **退出码不是评测通过率。** 文件不存在、连接参数不完整时显式退出 `1`；argparse 参数错误通常退出 `2`。未捕获的连接、模型请求或报告写入异常会使进程异常退出。只要正常走完，即使有错题、全部错题，甚至解析失败形成空题集，也没有按失败分数设置非零退出码；空题集仍可生成 `0/0`、准确率 `0%` 的报告。
- **连接资源由 SDK 上下文管理。** 连接初始化失败时清理已进入的资源，正常或异常退出连接上下文时也调用 `AsyncExitStack` 清理。具体子进程终止等待和底层连接超时没有在脚本中配置，不能据此承诺固定退出时限。
- **平台和编码未做专门适配。** 脚本没有固定操作系统限制，但命令、服务运行时、网络和 SDK 必须在本机可用。`Path.write_text(report)` 未指定编码，也不创建父目录；报告路径应已有父目录。上游控制台输出含 Unicode 符号，Windows 非 UTF-8 环境可能遇到编码问题。Bash 的 `export` 和反斜杠续行不能原样用于 Windows PowerShell。

<a id="complete-example-workflow"></a>
## 七、完整使用示例

以下展示从文件到报告的流程。示例只有三题，需在未来实际使用时替换为 10 道经过真实服务核实的问题。

1. 创建 `my_evaluation.xml`：

```xml
<evaluation>
   <qa_pair>
      <question>查找在 2024 年 1 月创建问题最多的用户。其用户名是什么？</question>
      <answer>alice_developer</answer>
   </qa_pair>
   <qa_pair>
      <question>在 2024 年第一季度合并的所有拉取请求中，哪个仓库的合并数量最多？请提供仓库名称。</question>
      <answer>backend-api</answer>
   </qa_pair>
   <qa_pair>
      <question>查找于 2023 年 12 月完成、且从开始到完成历时最长的项目。该项目用了多少天？</question>
      <answer>127</answer>
   </qa_pair>
</evaluation>
```

2. 安装依赖并在运行器所在环境设置模型 API 凭据。以下为 Bash 示例：

```bash
pip install -r scripts/requirements.txt
export ANTHROPIC_API_KEY=your_api_key
```

3. 运行评测。stdio 服务由运行器启动；`GITHUB_TOKEN` 是该服务的业务凭据示例：

```bash
python scripts/evaluation.py \
  -t stdio \
  -c python \
  -a github_mcp_server.py \
  -e GITHUB_TOKEN=ghp_xxx \
  -o github_eval_report.md \
  -- my_evaluation.xml
```

4. 阅读 `github_eval_report.md`，检查通过与失败题目、模型对工具的反馈，以及描述、参数、返回内容的改进空间，再迭代 MCP 服务器设计。

<a id="troubleshooting"></a>
## 八、排查问题

<a id="connection-errors"></a>
### 连接失败

- stdio：确认启动命令、参数、服务依赖和子进程所需环境变量正确。
- SSE/HTTP：确认服务已启动、URL 可访问、请求头正确，传输类型与端点一致。
- 分别检查运行器的模型 API 凭据和 MCP 服务业务凭据，避免混淆两者。

<a id="low-accuracy"></a>
### 准确率低

阅读每题反馈，检查工具名称和描述是否清晰、参数文档是否完整、返回数据是否过多或过少、错误消息是否能指导下一步。也要复核题目范围、答案稳定性、格式约定及真实答案，避免将题库问题误判为工具问题。

<a id="timeout-issues"></a>
### 等待过久或底层超时

检查工具返回量和分页是否合理，并核对服务及 SDK 的超时行为。可按实际可用性选择更适合复杂任务的模型，或在保留评测目标的前提下收敛题目范围。当前运行器没有任务超时参数或最大调用轮数；不能把更换模型当成确定能解决超时的措施。