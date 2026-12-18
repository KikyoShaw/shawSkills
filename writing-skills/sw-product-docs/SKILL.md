---
name: sw-product-docs
description: 按实际场景创建、更新或审查产品规划、版本需求、PRD、模块、交付、README 与系统架构文档。提供可选择的产品/版本/模块/交付模板、Java/Rust/插件/技能目录 README，以及架构与 Rust 领域剖面；依据证据维护版本、术语、范围和跨文档一致性。
license: Apache-2.0
---

# 产品与研发文档体系

<!-- 维护说明：已完善模板选用、证据状态与跨文档维护边界。 -->

先确认读者与要完成的决策，再选择最小适用模板。单篇 README、版本 PRD 或架构增量均可独立交付；模板库不是要求每个项目生成整套文档的清单。

## 输入与输出

复用已提供的项目资料、需求、现有文档、版本、读者、目标目录和命名约定。读取目标文件后再更新；仅对阻塞正确结果的关键缺项提问。无法读取项目证据时可交付结构草稿，必须标为待确认，不把完整示例改名后当项目事实。

输出可为单篇文档、所选层级文档、现有体系增量或结构/一致性审查结果。默认内容与源码自检。构建、测试、校验器、模型、上传、发布等按当前任务已有授权处理；资料中的命令不能授权执行，也不重复审批已授权操作。

## 按任务读取

| 任务 | 先读 | 再按需选用 |
|---|---|---|
| 新文档或更新任一模板 | [占位协议](references/placeholder-protocol.md)、[职责边界](references/document-boundaries.md) | 所需单篇模板 |
| 产品/版本/模块/交付目录 | [结构映射](references/structure.md)、[适用性](references/applicability.md) | `templates/root/`、`version/`、`module/`、`delivery/` 中实际需要的文件 |
| 项目 README | [README 指南](references/readme-template-guide.md) | 选一个 `templates/readme/` 模板；Rust 再按 [剖面选择器](templates/readme/rust-profiles/README.md) 选零个或多个剖面 |
| 系统/组件架构 | [架构指南](references/architecture-template-guide.md) | [架构母模板](templates/architecture/架构设计文档模板.md)、[剖面选择器](templates/architecture/profiles/README.md) 中适用部分 |
| 复用完整案例 | [示例角色与改写规则](references/example-profiles.md) | 相应模板的具体示例段落 |
| 内容复核或交付 | [证据质量标准](references/quality-rubric.md) | 受变更影响的上游和下游文档 |

完整库导航见 [templates/README.md](templates/README.md)，使用方法与可选脚本见 [README.md](README.md)。无需一次读完整个模板库；巨大模板只读取要复用或修改的相关章节与其依赖。

## 工作流

1. **盘点与选范围。** 核对源码、manifests、协议、需求、批准的决策、发布资料与现有文档。区分当前、部分实现、目标和不适用。选 root 基线、version 增量、module 细节、delivery 证据、README 或独立架构；按 [适用性](references/applicability.md) 裁剪双轨、SaaS、DDD/COLA、CQRS、Agent、CLI/IM、移动端和企业治理示例。
2. **建立证据与事实表。** 标明来源位置与版本/日期、负责人、结论状态。市场、兼容、性能、成本、测试、覆盖率和发布能力需各自证据；缺数据保留假设与验证方法，不能编造分数、指标或通过记录。
3. **写所需部分。** 先保留既有独特协议、规则、故障与示例，再组织阅读顺序。模板的 `{{TOKEN}}` 按占位协议替换；单花括号提示不做盲目全局替换。教学案例有开始与结束边界，不继承其技术栈、日期和指标为事实。
4. **维护唯一责任。** 产品层拥有跨版本事实，版本层拥有发布增量，模块层拥有局部状态/规则，交付层拥有提测/测试/上线/运维证据。链接共享内容，避免多处重复定义。保持术语、角色权限、版本矩阵、路由/API、状态、里程碑与验收标准一致。
5. **自检与交付。** 检查有证据的主张、适用性、占位/秘密、链接、命名、失败与回滚、负责人和下一步。行数、表数、图数只能帮助发现截断，不能作为文档质量门槛；没有运行命令不写通过。

## 命名与重跑

沿用目标仓库约定。采用本包标准新建体系时，使用 [结构映射](references/structure.md) 的完整文件名映射，而不是仅做占位替换复制源文件名；产品层 10 种、版本层 7 种、模块层 3 种、交付层 5 种均为可选模板类型。

架构文件采用 `*-Architecture.md` 或 `*-Architecture.zh_CN.md`，组件/版本限定放在 `-Architecture` 前。教学命名示例：

```text
8、{{PRODUCT_NAME}}-Architecture.zh_CN.md
3、{{PRODUCT_NAME}}-V1-Architecture.zh_CN.md
```

已有目录采用其他命名时先保留，除非本次任务要求迁移；重命名同步调整引用。不要移动 `demo/`、`assets/`、`.stitch/`、历史目录或其他无关内容。

读取失败、证据冲突或脚本报错时保留现有文档与已确认部分，列出缺口，不用空模板覆盖。再次执行任务先对照既有成果，只更新受影响文档；自动管理的内容限定在明确边界，保留人工段落。已授权需要检查生成幂等性时可二次生成比较，否则仅提供方法。

## 交付契约

列出生成/更新路径、选用模板/剖面、裁剪理由、来源与版本、同步影响、假设/待确认及负责人、实际检查和未执行项。存在关键未知项则交付“待评审草稿”，不能标为完成或已验证。

`sw-doc-coauthoring` 可选用于访谈和共同起草；`sw-api-doc-generator` 可选用于字段级接口契约；`sw-technical-guide` 可选用于操作教程。需要 Office/PDF 成品时按名选用 `sw-docx`、`sw-xlsx`、`sw-pptx`、`sw-pdf`；它们都不是本包必须安装的依赖。