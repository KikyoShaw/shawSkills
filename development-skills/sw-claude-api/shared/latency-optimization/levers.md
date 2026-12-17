<a id="latency-levers---what-each-one-moves-and-what-it-risks"></a>
# 延迟调节手段：影响位置与代价

`shared/latency-optimization.md` 的按需参考，每项对应一个标题。整理本页不启动真实测量。

<a id="how-to-use-an-entry"></a>
## 如何使用条目

提出具体方案前，从 `shared/live-sources.md` 对应条目核对可用性、参数、头、限制和价格；仅列无这些数值的选项无需联网，只给链接则确认可读。失败要说明；本条目明确引用本地文档时可用其信息并标“快照，未核实”，否则只给大／中／小量级。以下仅说明方向，具体秒数由模型、流量、时段和网络决定；官方建议与本方法不同应说明并让 eval 判定。

无指定顺序时依次测：请求／显示设置（缓存、streaming、display）→ 改输入／循环／输出 → 费用或能力取舍（fast、effort、模型、关闭 thinking、限制）。所有类别都需质量检查，计时路径见 measuring 的 The cheapest route that can see a change。

<a id="input-tokens---give-the-model-less-to-read"></a>
## 输入 token：减少阅读量

每个未缓存输入 token 都影响 TTFT；若主要看整任务，往往生成占更大比例，缩 prompt 主要省费用。

- **裁剪**：删任务不使用的部分；旧模型指令／skill／工具描述可按 `shared/prompt-audit.md`，但审查也可能补足过短工具描述，仍需计时。图像采用任务所需分辨率（Vision）。长历史可用服务端 Context Editing，清除点后缓存会重建，应批量清理并在 eval 检查召回；thread 兼容性见下节。
- **延迟加载**：Tool Search 将未发现的工具 schema 暂不送入上下文；Skills 对指令同理。
- **高效取数据**：工具只返回所需页／字段；表格可经 Code Execution 在沙箱查询。

减少内联输入可能增加后续检索轮次或其他 token，是否保留由 eval 判断。这些项会改 system／tools，应在会话之间调整。

<a id="prompt-caching-and-an-append-only-prefix"></a>
## Prompt caching 与只追加前缀

位置与设计按 `shared/prompt-caching.md`，当前 TTL／限额／价格查 Prompt Caching 官方条目。

- Cache read 跳过前缀重处理，主要缩 TTFT；长前缀潜力大，短前缀即使省钱也可能测不到省时。仅成本受益交由 cost-optimize 判断。
- 稳定内容在前、变化内容在后；重排也改变 prompt，须过 eval。
- 用户能感知空闲后首请求时才预热；长 TTL／keep-alive 处理同类空档，三者都计费，费用与省时一起列。
- 固定模型、工具、请求设置，历史只追加。使用中途 system 消息、消息级 effort 代替改旧值。必须缩历史时，服务端 context editing／compaction 仅在清理／压缩时重建，客户端逐轮裁剪可能每轮重建。发现改旧历史可提供 preserved-thinking-migration；实际检查范围见 Preserved Thinking。
- 通过 usage 验证，不凭代码推定命中；不明失效查 Cache Diagnostics。

<a id="message-threads---stop-re-sending-the-conversation"></a>
## Message threads：减少重复上传

缓存免模型重读，但普通请求仍反复上传、验证整个历史。Thread 后续只发新消息；请求／固定字段／错误／SDK helper 见 `shared/message-threads.md` 与 Message Threads 官方页。提案同时说明 retention，由用户选择。

- 先看实际发出的请求，helper／tool runner 可能已经启用 thread。
- 影响会话首轮之后客户端所见 TTFT，模型仍读取整个历史；thread 本身不提供缓存，应在两侧开启缓存后比较。
- 适合多轮、增长且只追加的历史、轮间空档短于有效期，以及长 prompt／大 payload／慢上传。不影响单轮任务、首调用等待或重建历史的代码；短 prompt 可能无法判断。
- 固定字段会与模型路由、顶层 effort／thinking 改变、system／tools 编辑或重复同调用的 hedge／retry 冲突，逐项核对字段表。
- 必需 lever 与 thread 不兼容时（如 context editing／compaction），作为替代组合比较；替代方式改变模型输入，重新检查召回。
- Continue 失败可能由 helper 静默重放全历史或降级，甚至比无 thread 慢。统计首轮后大请求数量，连同字节数和计时报告。
- 计整个会话，不能用单形状 probe，因为 continue 需上一响应 ID。先确认第二请求字节数表明已接受 thread；从发送前计时，走生产上传链路。首轮后 TTFT 必须包含失败 continue／retry，字节数比秒数噪声小。

<a id="agent-loop-efficiency---fewer-calls-and-calls-that-overlap"></a>
## Agent 循环：减少调用与重叠执行

多轮任务常由调用次数主导，每次都有 TTFT。

- 预取应用已能预测的首轮工具结果，放首 user 回合；会增加后续输入或触发前置思考，检查中位／尾部和首可见输出。
- 扩大分页或一次查多 ID，减少调用，同时评估输入与上下文增长。
- Job 可并行独立任务或每请求多项，但受 Rate Limits 约束，合并输入后检查逐项质量。
- 模型一次请求多个独立工具时，应用并发执行，并在一个 user 消息中先放齐所有 tool_result 再放文本；不要禁并行。有副作用／顺序依赖则按业务串行。
- 流式响应中每个 `content_block_stop` 后可提前启动独立只读工具，这是“先查最终 stop_reason 再执行”的有意例外，严格限只读。先按 schema 验证已解析输入；最后若 max_tokens／refusal，丢弃结果。
- 独立子任务可子 agent 并行，分别用上下文且只回传发现，任务等最慢项而非总和；model／effort 按子任务选，按整个任务质量／时间／费用判定。每个子 agent 重读自己的上下文会加费；同时发起请求不能读尚未写完的共享缓存。
- 格式转换、按 key 查询、算术等确定操作移应用代码。无须逐步推理的连续调用可 PTC 脚本一次组合；固定开销使少量小调用或每步需理解上一步的任务受益有限。
- 缓存重复工具结果、设 timeout、在允许时移出关键路径。
- Compaction 的摘要生成本身耗时，重点是哪个回合等待它。token 阈值触发时当前请求先等摘要；若官方支持按需后台形式，可在还有空间时另发请求。必须过召回 eval；thread 兼容性见上节。

<a id="output-tokens---less-to-wait-for"></a>
## 输出 token：减少等待生成的内容

生成逐 token 进行，减少文本与 thinking 都可能减少完成时间。

- 明确输出结构并给示例；agent 最紧凑的方式是用 schema 定义的最终提交工具。用户要用的内容前置，但不可删必需信息。多轮 agent 的短回复会改变后续用户行为，eval 用户回合须能响应实际回复。
- 结构化输出可减少开场和解析；新 schema 编译有一次延迟，缓存仅在最后使用后一段时间有效，保持 schema／工具稳定，不逐请求生成。中途换格式也可能使 prompt 缓存失效。
- 无人阅读的工具间旁白可试删，但旁白可能帮助长任务保持方向，需 eval。部分模型进度以 thinking 返回，先读目标迁移节。
- “show your thinking”或输出 schema 中推理字段会增加 token，部分模型可能 refusal；替代见 prompt-audit。

<a id="fast-mode---faster-output-for-dollars"></a>
## Fast mode：付费加快输出

同模型使用 `speed`，以费用换速度。先查 Fast Mode：影响哪段、限流、standard／fast 是否共缓存、429 降级是否冷读、价格倍率和互斥项。按本工作负载测量，费用计入每任务上限；报告同时显示不增加成本的最佳结果。回答是否值得时也简短列出减少输出结构／effort 等作用于同一生成项的方案，均需 eval。

<a id="effort---how-much-the-model-works"></a>
## Effort：控制模型投入

影响 thinking、文本、工具 token 的比例及总调用数；降低可能以能力换更少 token，生成速度本身大致不变。按 cost-optimization 的 Effort and budgets sweep，时间上交错，不逐档整批跑完。

只测当前 thinking 配置接受的等级，默认上下都包括；显式设置 effort，因为各模型默认不同。提高等级增加的每任务费用同样受上限约束。回合难度不同时可用 Per-message Effort，仅难回合提高而保留前缀；由应用任务类型或分类器决定，分类器自身等待与误判也计入。生效点和限制按官方页。

<a id="model-selection---a-different-speed-a-different-ceiling"></a>
## 模型选择：速度与能力上限

候选来自本次 Models Overview，当前模型上下都看。小模型通常 TTFT 短、生成快，但若多写 token／多走轮次、先思考，完整任务或首可见输出反而慢；强模型也可能少轮完成。按整任务秒数、输出数、质量和费用比较，大模型成本受上限约束。

按会话选择模型；不同流量可不同模型，同会话路由会重建缓存，许多组合还会丢前模型 thinking，见 causes 的 Switching models mid-conversation，优先考虑回合级 effort。候选计时前在 runner／开关后应用目标模型 breaking changes；真正上线选择后再走完整 migrate。

<a id="thinking-off---the-steepest-capability-trade"></a>
## 关闭 thinking：最大的能力取舍

哪些模型／effort 接受 disabled 或关闭前置思考，哪些直接拒绝，查 Thinking 和 `SKILL.md`。可能减少 thinking token，也可能把推理搬到可见回复，应同时看 output。仅关闭前置思考主要影响首可见输出，只有原来先长思考的请求受益，仍可能降质量；和 per-message effort 的组合限制见官方页。

<a id="limits-retries-and-hedges---bounding-the-slowest-tasks"></a>
## 限制、重试与 hedge：控制最慢任务

先按 measuring 判断慢尾来自长工作、采样差异还是外部阻塞。Stop 是代码／API 强制、模型不可见；signal 是可见提示、模型自我调节但不强制。

| 计量 | Stop | Signal |
|---|---|---|
| Token | API 的每响应 `max_tokens` | 跨循环 task budget。 |
| 调用 | 代码中的每任务调用上限 | 最后一次调用提醒。 |
| 秒数 | 任务 timeout | 展示已用时间。 |

两者配合：stop 单独会截断答案，signal 单独挡不住停滞。按问题选秒／调用／token，将阈值设在健康任务之上；先在已记录任务统计会截断多少、其中多少原本正确，再过 eval。此类 stop 常不影响 p50／p90，按最坏情况评判。添加模型可见提示前读目标迁移节，某些模型会把 tool_result 内／后 harness 文本当潜在注入。

- `max_tokens` 是兜底，不是日常调节旋钮；含 thinking／tool token，过低可能无答案。即使 Reduce Latency 页建议也按兜底使用。
- Task budget 为整循环可见倒计时，间接限制秒数；太紧会早停或缩范围，中途改变会使缓存失效，较适合无人值守。
- 调用上限前一轮提醒下一次是最后一次。新增消息，或仅放本轮每个 tool_result 末尾，不改旧内容。
- 告知时间重要并展示已用时，影响典型任务；放在最新 user 之后，支持时用中途 system，否则用官方页的回合内末尾形式，旧时钟原样保留。摆放不同于官方测量时，其数字不可直接沿用。
- 核对 SDK timeout／retry 与目标（Client config、Errors），留 Rate Limits 余量，防 429 成为慢尾。
- Hedge 在截止点另起一次尝试，取先完成者；主要针对采样差异／阻塞，长工作第二次可能同样长。达到截止点的任务都增加费用，取消慢者可能少些，仅用于可安全重复执行的操作。

<a id="what-the-user-sees-while-waiting---streaming-and-thinking-display"></a>
## 等待期间的展示：streaming 与 display

这些项主要改善感知，仍一起测首可见、首文本和完成时间，display 可能让最终答案更晚，也要过 eval。

- 交互请求使用 Streaming，让用户从首可见而非完成时开始读。
- Thinking display 可无可读内容、显示摘要，或部分模型的工具间进度。省略显示不等于没思考；不同值的模型／默认见 Thinking。应用也可显示当前工具状态，语音产品在工具开始时播放简短等待语。
- 用户工具的 eager input streaming 可边生成边展示长输入，但可能是无效 JSON；执行前遵循 `SKILL.md` Defaults 的解析／schema／stop_reason 规则，提前展示只用于可撤回动作。

<a id="levers-this-file-doesnt-name"></a>
## 本页尚未列出的能力

用户探索、问还剩什么或要搜索时，按授权查看 Release Notes（从当前模型发布日期起）及 Features Overview，寻找减少轮次、TTFT、输出、生成时间或模型外等待的新能力。长页面使用定向提取／保存后搜索，避免全文载入。新候选同样读专页、按机制分组并通过 eval；记录实际查过页面与日期范围。
