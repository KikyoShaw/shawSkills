# 架构模板使用指南

> 变更说明：整理可组合剖面、证据与执行边界，移除无法复核的来源统计。

仅在系统/组件架构、产品架构补充或版本架构增量任务中读取。[母模板](../templates/architecture/架构设计文档模板.md) 提供通用合同，[剖面选择器](../templates/architecture/profiles/README.md) 提供 6 种领域差异；不默认复制全部章节。

## 范围与命名

产品基线拥有跨版本边界和原则；版本架构记录增量、迁移和版本验收；系统/组件架构描述一个有界或可部署对象。字段级 API、协议、部署/runbook 用独立资料链接，避免重复定义。

新建并采用本包约定时用 `<Stem>-Architecture.md` 或 `<Stem>-Architecture.zh_CN.md`，组件、平台、版本限定在 `-Architecture` 前，例如 `ExamplePlatform-Gateway-Architecture.zh_CN.md`。双语 stem 大小写一致，中文为 `zh_CN`。`Architecture_CN.md`、`.zh-CN`、小写 `architecture`、空 stem 不符合此约定。已有项目命名无迁移要求时保留。

可选 `scripts/validate_architecture_filenames.py <paths...> [--require-pairs]` 只检查名字，不证明文件存在或正文合格；接口见 [使用说明](../README.md)。默认可人工核对，不自动运行。

## 核心写法

从问题、读者、不可妥协目标、兼容义务、平台约束与非目标开始，再把意图落实到组件、模块、合同、状态归属、协议、源码位置和验收证据。避免只有框架清单或无法约束依赖的比喻。

复杂或未完整实现的能力分别描述：

| 视图 | 内容 |
|---|---|
| 目标态 | 最终希望满足的合同与预算 |
| 当前骨架/部分实现 | 当前模块、路径、测试定义和已观察行为 |
| 平台边界 | 有意委托、裁剪、不支持或无法实现的部分 |

沿共同阅读路径组织：文档状态 → 摘要 → 驱动/约束/非目标 → 上下文和信任边界 → 当前/目标/差距 → 原则和 ADR → 层次/组件/依赖 → 运行时/主链 → 数据/协议/配置 → 安全/可靠性/资源 → 部署/观测/扩展 → 兼容/验收/风险/演进。

## 剖面选择

| 系统事实 | 选用剖面 | 保留的独特合同 |
|---|---|---|
| server/JVM/native/local runtime | [运行时与应用平台](../templates/architecture/profiles/运行时与应用平台架构剖面.md) | 技术栈、进程模块、bootstrap、并发、部署形态 |
| 通过宿主合同加载扩展 | [插件与扩展体系](../templates/architecture/profiles/插件与扩展体系架构剖面.md) | 扩展点、manifest、生命周期、隔离、兼容 |
| 硬件或严格资源预算 | [边缘与嵌入式](../templates/architecture/profiles/边缘与嵌入式架构剖面.md) | CPU/RAM/Flash、任务/连接/电源/网络、HAL、自主、OTA、重连 |
| broker/stream/event | [消息与事件驱动](../templates/architecture/profiles/消息与事件驱动架构剖面.md) | topic/schema、ACK、顺序、幂等、重试、DLQ、背压 |
| model/Agent/tool/memory/RAG | [AI-Agent 与 RAG](../templates/architecture/profiles/AI-Agent与RAG架构剖面.md) | 主链、确定性边界、上下文、记忆、RAG、工具合同与评价方法 |
| telemetry/policy/desired state | [可观测性与控制面](../templates/architecture/profiles/可观测性与控制面架构剖面.md) | 指标基数、遥测缓冲、期望/实际状态、命令回执、漂移 |

一般选一个主剖面，再添加实际存在的横切能力。MCU 不保留服务器集群和动态类加载示例，普通同步 API 不强加 ACK/DLQ，监控插件不自动拥有业务权威状态。剖面内模型与工具示例不授权调用模型或外部服务。

## 主链、失败与运维

按实际系统覆盖入站/出站、同步/异步、数据/控制/观测、本地/上游委托；成功、校验失败、超时、重试、取消和恢复；启动、稳定运行、排空、停止、升级与回滚。写清状态与资源所有权、重放/幂等、兼容和逆向条件。

资源约束要可衡量：服务器可用并发、延迟、吞吐、队列和状态预算；边缘设备可用 CPU/RAM/Flash/功耗/网络；监控需基数和缓冲。每个数字注明预算/假设/测量以及来源，不能把目标写成实测。

运维也是合同：配置优先级、启动报告、健康语义、status/doctor、迁移 dry-run、诊断、logs/metrics/traces/audit、升级与回滚。提供命令不表示已运行或已授权运行。

## 证据映射

| 主张 | 首选证据 |
|---|---|
| 模块与依赖 | manifests、workspace、imports、架构测试定义/结果 |
| 进程、并发、生命周期 | 入口、bootstrap、进程配置、实际 trace |
| 配置/默认 | schema、loader、环境映射、启动观察 |
| 数据归属/一致性 | schema、repository、transaction、outbox/inbox、状态测试 |
| 协议/错误 | schema、公有类型、handler、契约测试 |
| 安全/权限 | policy、manifest、sandbox、威胁模型与测试 |
| 故障/恢复 | retry/replay、runbook、事件证据、已执行的故障测试 |
| 性能/资源 | 可复现方法、目标硬件与真实测量记录 |
| 部署/兼容 | deployment、CI matrix、迁移/升级测试与产物 |

## 图示与既有文档维护

每幅图先有问题：上下文边界、模块依赖、参与者时序、状态转换、数据所有权、部署或故障恢复。首屏可用 fenced `text`；深入关系可选 Mermaid。图示不能替代职责、约束和失败说明。

先盘点现有章节、协议、图、附录和历史锚点，标注当前/目标/部分/非目标再重排，保留独特资源、安全与失败材料。拆分详细规范时保证链接和责任明确。有生成器只改明确边界；二次生成与 diff 等检查按当前任务已有授权，不自动触发。

交付自检：命名（仅适用本包约定时）、一个 H1、代码围栏语言、占位与秘密、当前/目标图示区分、主链失败恢复、数字证据、双语链接、术语与源码/配置/协议一致。实际执行与资料自检分开报告，未做的检查列明。