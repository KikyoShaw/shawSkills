---
name: sw-statistical-power
description: >-
  当用户在实验开始前规划样本量、统计功效、MDE、目标精度、分配比例、实验时长或复杂设计可行性时使用。
  依据已冻结或待冻结的研究问题、estimand、主要终点和规划参数，选择适用的解析计算或模拟方法，
  处理失访、聚类、重复测量、生存、多重性、序贯规则和交互效应，输出可复现的 power plan、敏感性情景和分析交接规格。
  不分析当前实验结果，不做 observed/retrospective power，不把分析结果反向写入规划。
---

# 统计功效与样本量规划

本技能负责数据收集前的设计计算。它回答“需要多少样本、能检测多大的效果、在给定约束下设计是否可行”，并把规划结果冻结为后续分析可以读取的规格。它不替代 `sw-ab-testing` 的实验假设、变体、指标、埋点和上线门禁，也不替代 `sw-statistical-analysis` 的数据分析与结论报告。

## 适用请求

```text
/sw-statistical-power 为注册流程实验计算样本量，目标 power=0.8，MDE=3 个百分点。
/sw-statistical-power 比较 1:1 和 2:1 分流对样本量与实验时长的影响。
/sw-statistical-power 这个聚类随机试验需要多少用户，考虑 ICC、失访和多重终点。
/sw-statistical-power 用历史基线率和成本上限评估实验是否可行，并给出敏感性情景。
```

已有当前实验结果、观察效应、p 值、置信区间或“实验是否赢了”的请求，应转到 `sw-statistical-analysis`。如果用户同时要求实验设计和样本量，沿用 `sw-ab-testing` 的假设、变体、指标与分流信息，再由本技能完成统计功效规划。

## 阶段门槛

先明确当前状态：

- `prospective`：实验尚未开始，或当前数据没有用于本次规划；允许执行。
- `future_planning`：规划未来实验；允许执行，并在结果中标明未来规划。
- `interim_with_protocol`、`post_experiment` 或 `exploratory`：任务含当前数据分析，应转给 `sw-statistical-analysis`。
- 阶段、数据是否揭盲、参数来源不清：返回缺失项，不能猜测阶段或把当前结果当成历史基线。

任何阶段都禁止用当前实验的观察效应、显著性或中途结果反推样本量、目标 power 或 MDE。历史数据、外部数据和 pilot 数据可以作为规划假设，但必须记录来源、时间、适用人群和不确定性，并明确它们不是本实验结果。

## 输入契约

开始计算前提取以下信息。核心字段缺失时不静默填默认值：

| 类别 | 必要输入 |
|---|---|
| 研究目标 | 研究问题、目标 `estimand`、比较方向、主要终点及量纲 |
| 实验设计 | 随机化单位、分析单位、臂数、对照/变体、分配比例、分层或阻塞规则 |
| 统计目标 | `alpha`、单侧/双侧检验、目标 `power`，以及 MDE 或目标精度 |
| 基线假设 | 基线均值/方差、比例、事件率、风险率、ICC、重复测量相关性或其他 nuisance 参数 |
| 假设来源 | 数据集或报告来源、数据版本、时间窗、与目标人群的适用性、输入数据哈希（可用时） |
| 数据损耗 | 失访、不合格、曝光缺失、删失或不可用样本比例及其依据 |
| 复杂设计 | 聚类、重复测量、生存、分层、协变量调整、交互效应、自适应或序贯规则 |
| 多重性 | 多个终点、多个比较、多个臂、亚组、alpha 分配或 alpha-spending 规则 |
| 约束 | 招募上限、流量、成本、实验周期、最小可行臂样本量和整数限制 |
| 可复现性 | 解析公式或模拟方法、软件/包版本、模拟次数、随机种子和计算环境 |

如果用户只给了“通常按 0.05 和 0.8 算”之类的常见值，先标记为待确认的默认候选；不能把它们伪装成已批准的 protocol 参数。MDE、目标 power、主要终点或关键基线参数没有来源时，状态至少为 `blocked` 或 `conditional`，不能输出无条件的单点样本量。

## 核心流程

### 1. 固定 estimand 与设计

先写清目标是均值差、比例差/比值、率比、风险比、时间差、相关系数、回归系数、交互效应或其他可估计量；同时写清主要终点、观察窗口、分析单位和比较方向。不要因为预期某个 p 值更容易显著而改变 estimand 或选择方法。

检查随机化单位是否与分析单位一致。用户以用户、账户、设备、会话、门店或集群为单位时，明确重复观察和相关性；不能把行数直接当成独立样本数。

### 2. 选择计算方法

方法由设计、终点和 estimand 决定：

- 简单两臂连续结果、二项比例、事件率或有明确适用条件的生存设计，可以使用解析公式；列出公式、参数、近似条件和取整方式。
- 聚类随机试验、重复测量、复杂协变量、非标准分布、稀有事件、删失、非线性模型、序贯/自适应设计或交互效应，优先使用有依据的专用方法或 Monte Carlo 模拟。
- 需要模拟时固定生成机制、分析模型、停止规则、模拟次数、随机种子和收敛/Monte Carlo 误差检查；模拟中的分析模型应与计划分析规格一致。
- 失访或不可用样本应在明确计算顺序后膨胀样本量，并对整数取整、各臂最低样本量和总样本量分别记录。
- 不确定的基线率、方差、ICC、相关性或失访率应做情景网格；敏感性情景是条件结果，不是一个被挑选出来的“真实”样本量。

复杂设计不能用简单两比例公式代替后再补一个笼统的“考虑设计效应”。如果只能做粗略近似，标记适用边界和需要专业复核的部分。

### 3. 检查可行性与敏感性

至少比较用户给定约束下的：

- 每臂和总样本量；
- 失访/不可用膨胀前后样本量；
- 不同 MDE、基线、ICC、相关性、失访率或分配比例的情景；
- 预计招募时长及其所依赖的流量假设；
- 达不到约束时可以调整的目标：MDE、power、alpha、分配比例、招募周期、实验臂数或设计。

不能为了满足招募上限而偷偷降低 power、放宽 alpha 或选择有利情景。每个调整都要写出影响和是否仍符合原始研究问题。

### 4. 冻结规划

在用户确认或现有 protocol 已明确时，生成不可随分析结果自动改变的 `power_plan` 和 `analysis_spec`。如果参数仍在讨论，输出 `conditional` 草案并列出待冻结字段；不要称为最终样本量。

## 失败处理与状态

使用以下状态描述交付：

- `complete`：核心输入、方法适用性、敏感性和可复现信息齐全，结果已冻结或明确批准。
- `conditional`：可以给出情景或范围，但关键假设、模拟误差或外部参数仍有限制。
- `blocked`：缺少核心输入、阶段不明、参数非法、设计与方法不匹配或无法复现计算。
- `infeasible`：方法可用，但在招募、成本或周期约束下达不到目标；列出调整选项。

处理规则：

| 情形 | 处理 |
|---|---|
| 当前请求带有实验结果或观察显著性 | 停止 power 计算，说明阶段冲突并转给 `sw-statistical-analysis` |
| 缺少 MDE/精度、alpha、目标 power、主要终点或关键基线参数 | `blocked`，列出缺口；不替用户猜定数值 |
| 比例超出 `[0,1]`、方差非正、ICC 不在合法范围等 | `blocked`，报告具体约束 |
| 历史/外部假设与目标人群不匹配 | `conditional`，要求情景或补充来源 |
| 解析近似不适用 | `blocked` 或 `conditional`，改用模拟/专用方法并说明边界 |
| 模拟不收敛、Monte Carlo 误差过大或种子/版本缺失 | `conditional` 或 `blocked`，不输出伪精确单点 |
| 目标 N 超出招募/成本/周期 | `infeasible`，比较 MDE、power、alpha、分流或时长调整 |

所有输出都必须标注“prospective planning result（实验前规划结果）”，不能写成实验结果、胜负判断或实际效果。

## 交付物

### 机器可读 `power_plan`

至少包含：

```text
schema_version
experiment_id
protocol_version
phase: prospective | future_planning
estimand
primary_endpoint
design
randomization_unit
analysis_unit
arms
allocation
alpha
sidedness
target_power
mde_or_precision
assumptions
assumption_provenance
method
multiplicity
attrition
n_per_arm
total_n
sensitivity_scenarios
feasibility_constraints
analysis_spec_ref
analysis_spec_version
analysis_spec_hash
power_plan_version
power_plan_hash
software_version
seed
simulation_count
result_type: point | range | unavailable
feasible: true | false | unknown
status
limitations
frozen_at
```

`n_per_arm` 和 `total_n` 必须遵守状态语义：`complete` 且 `result_type=point` 时才表示可执行的最终单点；`conditional` 可以是区间或情景数组，单点必须标注其假设；`blocked` 时应为 `null`/省略并写明缺口；`infeasible` 可以保留计算出的 N，但 `feasible=false`，不得被下游当作批准的招募量。`analysis_spec_ref`、版本和哈希必须与交付的冻结 `analysis_spec` 绑定，并使用同一 `experiment_id` 与 `protocol_version`。

### 人读规划说明

说明研究目标、主要终点、计算方法、关键假设来源、每臂/总样本量、失访膨胀、敏感性情景、预计时长、可行性和 `go` / `adjust` / `blocked` 建议。`go` 表示按已冻结条件执行规划，不表示实验已经成功。

### 交接给 `sw-statistical-analysis` 的 `analysis_spec`

至少冻结：

- 主要终点、estimand、观察窗口和分析人群；
- 派生变量与数据清洗规则；
- 主模型、比较、协变量、聚类/重复测量处理；
- 主模型失败时的预设 fallback 模型、诊断触发条件、选择顺序和不可用时的降级状态；
- 缺失、失访、删失和协议偏离策略；
- 多重性、亚组、期中查看、alpha-spending 和停止边界；
- 结果需要报告的效应量、置信区间和样本量口径；
- data lock、protocol version 和需要校验的字段；
- `analysis_spec_version`、`analysis_spec_hash` 及其与 `power_plan` 的引用关系；
- `power_plan_ref` 及 `power_plan` 的版本/哈希，确保分析读取的是同一份冻结规划。

### 可复现材料

保留公式或模拟代码、输入数据/摘要哈希、日志、随机种子、软件和包版本、执行环境、参数表及其来源，并把 `power_plan`、`analysis_spec`、`experiment_id`、`protocol_version`、`analysis_spec_version` 和哈希绑定在同一交付记录中。数据无法共享时至少保留聚合输入、生成方式和哈希，不能声称已完成可复现验证。

## 与其他技能的关系

- `sw-ab-testing`：假设、变体、指标、流量、埋点、上线门禁和业务决策。
- `sw-statistical-power`：实验前样本量、MDE、power、精度和复杂设计模拟。
- `sw-statistical-analysis`：数据锁定后的正式、期中和探索分析。
- `sw-performance-monitor`：需要客户端性能指标作为实验终点或护栏时负责采集口径；本技能只使用已明确来源的规划参数。
- `sw-product-docs`、`sw-internal-comms`：把已形成的计划或结果整理为产品文档和汇报。

这些技能不是硬依赖。没有统计软件或模拟环境时，可以交付设计、公式、输入缺口和执行方案，但不能伪造样本量或模拟结果。

## 防混淆检查表

交付前逐项检查：

- 当前阶段是否明确为实验前/未来规划，而不是当前结果分析？
- 是否只使用规划参数、历史数据、外部数据或明确标记的 pilot 数据？
- 是否记录了 estimand、主要终点、分析单位、alpha、目标 power、MDE/精度和分配比例？
- 是否考虑了失访、聚类、重复测量、删失、多重性和复杂设计？
- 是否给出假设来源、敏感性情景、取整规则、seed、版本和模拟误差？
- 是否拒绝 retrospective/observed power？
- 是否把不确定或不可行结果标为 `conditional` / `blocked` / `infeasible`？
- 是否生成了供分析技能读取的冻结 `analysis_spec`？
- 是否没有把任何当前分析结果反向写回 `power_plan`？

## 示例

以下为教学示例，数字和场景是假设输入，不代表真实实验、已执行的计算或已批准的样本量。

**输入：**“准备一个两臂注册实验。主要终点是 7 日内完成注册，历史对照率约 20%，希望检测绝对提升 3 个百分点，双侧 alpha=0.05，power=0.8，预计失访 8%，流量上限每天 1 万用户。”

**处理：**确认历史率的来源与适用性，固定用户级随机化和主要终点，使用适用的两比例方法，计算失访膨胀后的每臂/总样本量，按流量估算时长，并给出基线率、MDE 和失访率的敏感性表。若用户没有确认 alpha、power 或主要终点已冻结，结果标为 `conditional`。

**交付：**`power_plan`、规划说明和 `analysis_spec`；所有数字标为实验前规划结果，不报告实验胜负。

## 完成标准

只有在阶段、estimand、主要终点、设计、目标、关键假设、方法适用性、敏感性、可行性和可复现信息已说明时，才能报告规划完成。未执行的模拟、未获得的参数来源和未冻结的字段必须单独列出；没有真实输入时只输出模板或待补信息，不用示例数字代替实际计算。
