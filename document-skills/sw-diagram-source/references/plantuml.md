# PlantUML 语言指引

维护说明：本文件补充图类、库和产物边界。引用的例库均未执行、未渲染；没有统一固定的 PlantUML 版本或已验证的兼容范围。

## 源语言与图类入口

Markdown 中使用 `plantuml` 围栏，独立源码通常保存为 `.puml`。包内 `.md` 是资料，一页可包含多个独立图块，不能把整页 Markdown 当作单张图输入。多数 UML 图使用成对的 `@startuml` / `@enduml`；专用图类可能使用其他入口，不能统一替换包装后直接渲染。

常规图类按需参考 [时序图](../examples/plantuml/sequence.md)、[活动图](../examples/plantuml/activity.md)、[状态图](../examples/plantuml/state.md)、[类图](../examples/plantuml/class.md)、[对象图](../examples/plantuml/object.md)、[组件图](../examples/plantuml/component.md)、[部署图](../examples/plantuml/deployment.md) 和 [用例图](../examples/plantuml/use-case.md)。完整分类见 [README](../README.md)。

| 专用分支 | 例库中的入口或写法 | 应确认的事项 |
| --- | --- | --- |
| [甘特图](../examples/plantuml/gantt.md) | `@startgantt` / `@endgantt` | 日期、任务持续时间、依赖和宿主支持 |
| [思维导图](../examples/plantuml/mindmap.md)、[WBS](../examples/plantuml/wbs.md) | `@startmindmap` / `@endmindmap`；`@startwbs` / `@endwbs` | 层级标记和各自入口，不混用节点语法 |
| [JSON / YAML](../examples/plantuml/json-yaml.md) | `@startjson` / `@endjson`；`@startyaml` / `@endyaml` | 数据自身格式、缩进与目标引擎支持 |
| [ditaa](../examples/plantuml/ditaa.md)、[Salt](../examples/plantuml/salt.md) | `@startditaa` / `@endditaa`；`@startsalt` / `@endsalt` | 字符对齐、专用语法及渲染后端支持 |
| [EBNF](../examples/plantuml/ebnf.md)、[正则](../examples/plantuml/regex.md) | 专用语法分支 | 选择对应入口和引擎版本，不能把语法示意当作实际匹配或语法解析结果 |
| [数学公式](../examples/plantuml/math.md) | `@startmath` / `@endmath`；`@startlatex` / `@endlatex` | AsciiMath 与 LaTeX 的区别，以及目标分发包所需的公式渲染组件 |
| [SDL](../examples/plantuml/sdl.md) | 例库使用 `@startsdl` / `@endsdl` | 此写法未验证，不能仅凭文件存在认定目标引擎支持；须按目标版本选择支持的 SDL 表达方式 |
| [编年图](../examples/plantuml/chronology.md) | 例库使用 `@startuml` | 文件名不证明使用原生 chronology 入口；按实际正文与目标版本选择 |
| [网络图](../examples/plantuml/network.md) | 例库使用 `@startuml`、`network`、`node` 等写法，文档指向 nwdiag | 示例未验证，不能视为 nwdiag 的可用模板；原生 nwdiag 有自己的块结构与入口，需针对目标引擎确认 |
| [ER 图](../examples/plantuml/er.md)、[Chen 表示法](../examples/plantuml/er-chen.md)、[信息工程表示法](../examples/plantuml/ie.md) | 按各文件实际正文区分 | 图的命名、表示法和原生 Chen / IE 语法支持分别确认；不要从文件名推断引擎版本或直接交换关系符号 |
| [时序状态图](../examples/plantuml/timing.md) | UML 包装下的时间与状态表达 | 区分真实时间尺度、约束及普通消息顺序 |

表中的“应确认”是针对实际任务的选型提示，不是要求自动运行示例。未执行时只报告静态判断，不宣称解析通过。

## C4：单独处理库依赖

[C4 例库](../examples/plantuml/c4.md) 使用 `@startuml`，并通过远程 `!include` 引入 C4-PlantUML。四个例子分别引用该库 `master` 分支的 `C4_Context.puml`、`C4_Container.puml`、`C4_Component.puml` 和 `C4_Deployment.puml`，使用 `Person`、`System`、`Container`、`Component`、`Deployment_Node`、`Rel` 等宏。

处理顺序：

1. 先确认要表达的 C4 视角与边界。系统上下文、容器、组件和部署分别建模，不能只改标题。
2. 确认目标环境已经具备什么库和版本。包内只有说明与图块，没有附带这些 `.puml` 库文件；也不能假定宿主自带 C4。
3. 已安装且获准使用的标准库或本地 C4 库优先复用。使用本地路径时保持随交付迁移的相对布局，库及其传递依赖都必须实际存在；不要编造一个 include 路径。
4. 只有网络访问已授权时才处理远程 include。`master` 是浮动引用，后续需要可复现结果时记录实际使用的发布版本或提交，保留必要的依赖说明；没有取到依赖时明确标为未获取。
5. Mermaid 的 `C4Context` 等入口与 PlantUML 的库宏是不同实现。跨语言转换需重新映射元素、边界和关系，不复用 `!include`。

远程库的内容和传递引用属于外部资源；允许渲染不自动允许获取它们。已有授权足够时继续，授权不足时保留完整源码及依赖清单，不以自动安装或在线上传绕过。

## ArchiMate：标准库与语义分开确认

[ArchiMate 例库](../examples/plantuml/archimate.md) 使用 `!include <archimate/Archimate>`，这是标准库引用形式，不是本包内相对路径，也不是例库随附了标准库的证明。先确认目标 PlantUML 分发版本是否包含该入口及所需元素，缺失时如实报告。

例库展示业务、应用、技术层及普通箭头。实际建模应明确元素类型和关系类型；“服务”“实现”“分配”“流”等含义不能仅靠层的颜色或无标签箭头猜测。未经语义核对与实际渲染，不宣称符合全部 ArchiMate 规则或已成图。

## 渲染环境与产物

- 本包不包含 PlantUML 引擎、Java、Graphviz、字体或其他渲染组件。实际需求由所选图类、版本和后端决定，不把所有环境都写成需要同一套工具。
- `!include` 可能引用本地文件、标准库或网络资源；逐类说明，不能看到 include 就一律联网，也不能把标准库路径当作本包文件。
- 字体、图标、sprite、图片和库各有分发与许可条件。需要新增依赖时按实际授权获取，不能默认本机或包内存在。
- SVG、PNG、PDF 等输出格式以实际渲染器、图类和配置支持为准；源码文件并非图片。没有执行或工具不可用时交付 `.puml` 或源码围栏，并写明未渲染。
- 在线 PlantUML 服务可能接收完整源码；编码进 URL 的内容也属于对外发送，不能因 URL 看似短或经过压缩就忽略授权。

## 修改、失败与续接

修改优先保留稳定标识和事实关系，只调整当前请求涉及的源码。不同连线在 UML 中可能分别表示继承、实现、依赖、关联、聚合和组合；改变箭头会改变含义，不能作为纯布局操作处理。

发生实际渲染错误时保存原始源码、库引用、实际版本及错误信息，再定位入口、宏缺失、版本、字体或布局依赖等原因。未执行时只标为待确认，不制造日志。回退到普通方框、去掉库或更换图类可能损失语义，须说明差异并保留上一份源码。

续接交代源码位置或完整内容、图类、已确认关系、目标版本或未知状态、依赖来源与是否已具备、实际运行状态和剩余问题。成图路径与可访问链接仅在产物真实存在后交付。

许可见 [LICENSE.txt](../LICENSE.txt)。外部库、引擎、图标和字体遵循各自条款；远程引用不等于这些资源已经随本包提供或已取得使用授权。
