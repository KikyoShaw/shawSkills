# 图表源码协作

将事实、流程、实体和系统关系写成可编辑的 Mermaid 或 PlantUML 图源码，支持选型、编写、讲解和已有源码修订。技能入口为 [SKILL.md](SKILL.md)。

维护说明：本次补充中文入口、图类导航和语言指引。现有例库作为语法资料保留，所有示例均未执行、未渲染，未作版本兼容性验证；例中的业务名称、数值和效果描述不能作为实际业务事实。

## 使用方式

1. 给出要表达的问题、读者、已知元素与关系；已有源码时一并提供。
2. 说明目标宿主及已知版本、需要的语言和产物。版本未知也可以先交源码，但须保留兼容性待确认项。
3. 按下表选择图类，只读取对应例子和 [Mermaid 指引](references/mermaid.md) 或 [PlantUML 指引](references/plantuml.md)。
4. 根据真实事实替换示例内容，交付源码及语义说明；渲染与执行按实际授权另行处理。

可用请求包括：“把这些已确认步骤写成 Mermaid 流程源码并标出失败出口”“讲解这段 PlantUML 的组合与依赖区别”“修订已有 C4 源码，保留系统边界并说明缺少的库”。这些请求示意未执行，不代表已生成任何业务图。

## Mermaid 图类导航

以下链接均指向包内资料。一个文件可能包含多份独立源码与替代写法，不应整页作为单张图渲染。

| 要表达的关系 | 例库文件 | 选择提示 |
| --- | --- | --- |
| 步骤、判断和分支 | [流程图](examples/mermaid/flowchart.md) | 先明确条件和出口；图标、图片、动画另有版本与资源要求 |
| 角色间消息和调用顺序 | [时序图](examples/mermaid/sequence.md)、[ZenUML](examples/mermaid/zenuml.md) | ZenUML 是独立语法分支，需确认宿主集成 |
| 状态与事件转移 | [状态图](examples/mermaid/state.md) | 关注初终态、触发条件和取消或失败路径 |
| 类型与实体关系 | [类图](examples/mermaid/class.md)、[ER 图](examples/mermaid/er.md) | 区分继承、组合、关联与实体基数 |
| 服务、资源、模块和架构层级 | [架构图](examples/mermaid/architecture.md)、[块图](examples/mermaid/block.md)、[C4](examples/mermaid/c4.md) | 架构、块图、C4 是不同语法；C4 不直接执行 PlantUML 库宏 |
| 任务计划与事件时间 | [甘特图](examples/mermaid/gantt.md)、[时间线](examples/mermaid/timeline.md) | 任务持续时间与事件顺序分开表达 |
| 工作组织与用户体验 | [看板](examples/mermaid/kanban.md)、[用户旅程](examples/mermaid/journey.md) | 分值、负责人和状态必须有依据 |
| 思路与需求追踪 | [思维导图](examples/mermaid/mindmap.md)、[需求图](examples/mermaid/requirement.md) | 层级整理与需求满足、验证关系分别建模 |
| 版本分支与协议字段 | [Git 图](examples/mermaid/gitgraph.md)、[报文图](examples/mermaid/packet.md) | Git 图是提交关系示意；报文需明确位宽和偏移 |
| 构成、规模和流量 | [饼图](examples/mermaid/pie.md)、[矩形树图](examples/mermaid/treemap.md)、[桑基图](examples/mermaid/sankey.md) | 需要真实值、单位、统计口径和非颜色识别方式 |
| 数值趋势与多维比较 | [XY 图](examples/mermaid/xychart.md)、[象限图](examples/mermaid/quadrant.md)、[雷达图](examples/mermaid/radar.md) | 说明坐标、量纲、阈值和归一化，不虚构评分 |

## PlantUML 图类导航

| 要表达的关系 | 例库文件 | 选择提示 |
| --- | --- | --- |
| 交互与状态 | [时序图](examples/plantuml/sequence.md)、[状态图](examples/plantuml/state.md)、[时序状态图](examples/plantuml/timing.md) | 消息顺序、生命周期和随时间变化的状态分别选型 |
| 流程与系统用途 | [活动图](examples/plantuml/activity.md)、[用例图](examples/plantuml/use-case.md) | 活动图表达步骤；用例图表达参与者与系统能力 |
| 静态模型 | [类图](examples/plantuml/class.md)、[对象图](examples/plantuml/object.md) | 类型结构与实例快照分开 |
| 模块、运行节点与网络 | [组件图](examples/plantuml/component.md)、[部署图](examples/plantuml/deployment.md)、[网络图](examples/plantuml/network.md) | 网络文件不可直接当作 nwdiag 的语法证明，见语言指引 |
| 软件与企业架构 | [C4](examples/plantuml/c4.md)、[ArchiMate](examples/plantuml/archimate.md) | C4 示例使用远程库；ArchiMate 示例引用标准库 |
| 实体关系的不同表示 | [ER 图](examples/plantuml/er.md)、[Chen 表示法](examples/plantuml/er-chen.md)、[信息工程表示法](examples/plantuml/ie.md) | 按实际正文及引擎支持识别语法，不仅根据文件名选择 |
| 计划、时间与任务分解 | [甘特图](examples/plantuml/gantt.md)、[编年图](examples/plantuml/chronology.md)、[WBS](examples/plantuml/wbs.md) | 不同图类有独立入口，编年图示例入口需特别确认 |
| 层级与结构化数据 | [思维导图](examples/plantuml/mindmap.md)、[JSON / YAML](examples/plantuml/json-yaml.md) | 思维层级与结构化数据原文分开处理 |
| 文本方框与界面草图 | [ditaa](examples/plantuml/ditaa.md)、[Salt](examples/plantuml/salt.md) | 用于示意，字符对齐和专用入口影响结果 |
| 语言与形式化表达 | [EBNF](examples/plantuml/ebnf.md)、[正则表达式](examples/plantuml/regex.md)、[数学公式](examples/plantuml/math.md)、[SDL](examples/plantuml/sdl.md) | 专用语法与渲染支持按目标引擎确认 |

## 源码与成图的边界

- 包内 `.md` 是说明和例库；实际 Mermaid 源码通常交付为 `.mmd` 或 `mermaid` 围栏，PlantUML 源码通常为 `.puml` 或 `plantuml` 围栏。
- 源码可编辑不等于已解析、已渲染或已得到图片。没有渲染器时可完整交付源码，并明确“未渲染”。
- SVG、PNG、PDF 等产物格式由实际渲染器及图类支持决定；有真实产物才提供其路径，有真实可访问地址才提供成图链接。
- 不预装任何渲染器、外部库、图标或字体。远程 include、图片、官方文档和在线服务都可能需要网络；本包只保留参考信息，不自动访问。
- 安装、执行、远程 include 和向在线服务上传内容按实际授权分别处理。例子中的命令或链接不提供授权，已有授权可沿用。
- 宿主另有可视化指引时按其要求加载。数据图需要真实数据、单位和口径，并用标签、符号、线型或配套数据表补充颜色编码。

## 兼容性与维护

语言分支指引记录例库中可见的语法入口、版本提示和依赖。例库部分说明使用英文，源码关键字保持原语言；中文导航用于选型和解释，不批量重写稳定例子。例中“所有版本兼容”等表述不是本包的兼容性承诺。

未知版本、未安装的标准库、未注册图标、特殊图类及外部链接均保留为待确认项。维护时只修复有明确目标的内部失效路径；外部地址未联网核查，不据此断言有效或失效。内部资源通过相对路径定位，可随整个目录迁移，不依赖某台机器、某个工程或临时来源。

## 许可

随包保留 [LICENSE.txt](LICENSE.txt)，其内容为 Apache License 2.0。再分发须保留适用的许可、版权、归属及 NOTICE，修改文件使用中性的显著维护说明。本包的许可不覆盖另行获取的渲染器、外部库、图标包、字体或在线服务；这些资源遵循各自条款。文档和模板不承诺执行结果或业务效果。