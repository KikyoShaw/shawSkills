# README 模板选择与适配

> 变更说明：按项目证据选用模板，移除无法复核的资料统计，将执行检查改为按当前授权进行。

仅在创建或维护项目 README 时读取。README 先让新读者理解项目，再提供最短成功路径；复杂实现、字段级契约和运维细节用链接导航，避免把最大模板整份复制。

## 选择器

| 主要读者路径 | 模板 | 独特内容 |
|---|---|---|
| Java library/SDK/starter/framework、多模块 | [Java](../templates/readme/README-Java项目模板.md) | JDK/Maven、BOM、模块依赖、Starter/自动配置、配置前缀、维护版本线 |
| Rust crate/Cargo Workspace | [Rust](../templates/readme/README-Rust项目模板.md) | crate map、features、MSRV/edition/resolver、targets、unsafe/FFI、Cargo 与发布；再按 [Rust 剖面](../templates/readme/rust-profiles/README.md) 选领域 |
| 由宿主加载的 plugin/connector/adapter/bridge | [插件](../templates/readme/README-插件项目模板.md) | 插件身份、宿主兼容、生命周期、输入输出、ACK、重试、幂等、状态和恢复 |
| Agent Skill 包或技能目录 | [技能目录](../templates/readme/README-技能包与生态目录模板.md) | 源码/目录边界、安装矩阵、触发、支持环境、渐进加载、包审查 |
| 其他 service、CLI、desktop、library、example | [通用参考](../templates/readme/README模板.md) | 25 节可选章节库；只保留实际有读者价值的内容 |

混合项目按主要成功路径选一个母模板：Java 宿主插件通常从插件模板开始，借用 Java 构建章节；Rust CLI 从 Rust 模板开始，借用命令与分发章节。不要同时复制两套共同章节。

## 首屏与阅读路径

先回答：项目是什么、适合谁、解决什么、能力边界、输入处理输出、最小使用路径、运行时/包/版本/许可，以及深读入口。

推荐顺序为：定位 → 一眼看懂 → 架构与核心流程 → 能力与边界 → 快速开始 → 配置 → 运维/排错 → 验证记录与深链接。首屏可用窄屏可读的 fenced `text` 展示输入、项目边界、主要阶段和输出；关系复杂且确有帮助时才加 Mermaid，缺少渲染支持也能读懂。

| 类型 | 应优先保留 | 可裁剪 |
|---|---|---|
| library/SDK | 要求、安装、最小例、API、错误、兼容、测试定义/结果、发布策略 | 不承担运行时的服务部署与 SLO |
| Java framework | 定位、层级依赖、模块表、BOM/版本线、sample、架构测试资料 | 营销清单 |
| Rust workspace | 状态、crate、features、工具链、target、unsafe、示例、发布 | 不承担的服务部署 |
| plugin | 身份、宿主、流程、职责、安装、配置路径、安全与恢复 | 无关生态目录 |
| CLI/desktop | demo、安装、命令、配置、平台、数据路径、排错、升级/卸载 | 不存在的公开 SDK API |
| service | 要求、架构、配置、部署、健康、观测、备份、回滚、安全 | 与项目无关的包管理说明 |
| example | 场景、前提、命令、预期、清理、限制 | 大篇治理与架构宣言 |
| catalog | 定位、目录、安装矩阵、包布局、发现、贡献、许可 | 虚构本地源码/运行步骤 |

## 各类型证据

- **Java**：从 `pom.xml`、Gradle、wrapper、Enforcer 和 CI 确认坐标/基线；目录名不证明已发布。区分 BOM、API、core、adapter、starter、runtime 与 sample，明确依赖方向和真实配置前缀；多维护线给出版本矩阵。
- **Rust**：从 Cargo manifests、工具链、CI、crate roots 确认 crate/version/member/default features/rust-version/edition/resolver、public exports、`no_std` 与 unsafe policy。区分已实现/实验/计划。没有 `Cargo.toml` 或可构建实现时用设计阶段剖面，去除安装成功、crates.io 徽章和测试结果。
- **Rust 剖面**：6 个领域分别为文档与格式（读/写/编辑/保真/恶意输入）、上游兼容移植（权威版本/映射/统计分母）、大型工具箱（facade/feature 成本/多 crate 发布）、认证安全（token/session/授权/存储/威胁）、纯设计、多语言。按事实组合，设计阶段替代安装/运行成功章节。
- **插件**：从 manifest 与宿主 SDK 定位 ID、入口、权限、兼容范围；跟踪输入、生命周期、目标调用、ACK、输出，以及认证、重试、去重、状态与清理责任。兼容声明分清设计支持与实际测试，构建成功不等于宿主兼容。
- **技能目录**：区分只提供索引与真正承载源码；技能数量按可安装包、manifest 和目录交叉核对。条目写触发条件；按需核对引用资源、脚本接口、安装方法、适配输出和幂等性。安装或模型评价依据当前任务授权，不自动发生。

## 防止事实漂移

| README 主张 | 首选资料 |
|---|---|
| 包名/版本 | manifest、发布元数据 |
| 工具链/兼容 | build、toolchain、CI matrix、兼容测试资料 |
| 模块/依赖 | workspace、build、source imports |
| API/用法 | public exports、API 文档、示例与实际测试记录 |
| 配置/环境变量 | schema、loader、源码与部署 manifest |
| 构建/测试/发布命令 | scripts、CI 工作流；单独记录是否执行 |
| 许可/支持/安全渠道 | LICENSE、治理与安全政策 |

找不到依据则标为推断、假设或待确认；不以模板创建徽章、覆盖率、成本或性能结果。健康、日志、监控、备份、升级/回滚仅在项目承担相应责任时保留。

## 多语言与维护

沿用仓库既有语言布局，不强制改名。分文件时保持章节、导航、命令、包名、版本、ID、路径、配置键一致；翻译说明而非标识符，两份分别核对锚点。可使用 Rust 多语言剖面处理标准双文件、旧命名和单文件双语。

维护前盘点原有标题、表、FAQ、配置、协议、排错和示例；整理阅读路径时移动并链接独特内容，避免删除。有生成器时只管理明确标记的区块，区块外人工内容保留；在已授权执行的任务中可二次生成比较幂等性，未执行则提供方法而不写通过。

交付检查包括一个围栏外 H1、代码块语言、占位处理、真实秘密与机器路径、相对链接、命令前提/副作用/预期、事实与观察边界、可发现的许可和深读入口。可选 `git diff --check` 等命令仅在当前任务授权下运行；源码自检与实际执行分别记录。