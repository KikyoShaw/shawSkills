# Shaw Skills

面向前端设计与交互原型、网页交互检查、文档与演示制作、内部沟通、MCP 与 Claude API 开发的 Skills 集合。

## 技能

| 技能 | 作用 | 说明 |
|---|---|---|
| [sw-frontend-design](sw-frontend-design/SKILL.md) | 设计页面的配色、字体、布局、动效和文案，支持新建页面、原型及已有界面调整 | 根据产品主题设计，尊重已有品牌、设计稿和组件 |
| [sw-skill-creator](sw-skill-creator/SKILL.md) | 创建、精简和改进 Skill，支持效果对比、人工评审、盲评、触发优化与打包 | 工具依赖与运行限制见 [使用说明](sw-skill-creator/README.md) |
| [sw-doc-coauthoring](sw-doc-coauthoring/SKILL.md) | 协作撰写需求文档、技术方案、提案与决策记录，支持分章节迭代和读者检查 | 复用已有材料和模板，支持直接起草及局部修订 |
| [sw-mcp-builder](sw-mcp-builder/SKILL.md) | 设计、实现和改进 MCP 服务器，支持 TypeScript、Python 及工具效果评测 | 按项目 SDK 版本选择指南，处理鉴权、分页和资源生命周期 |
| [sw-webapp-testing](sw-webapp-testing/SKILL.md) | 使用 Playwright 检查本地网页交互、采集截图和控制台日志 | 支持静态 HTML、已运行应用及单个或多个开发服务 |
| [sw-claude-api](sw-claude-api/SKILL.md) | 接入和维护 Claude API、官方 SDK、工具调用与 Managed Agents | 支持多语言开发、版本迁移、缓存、成本与延迟优化及评测 |
| [sw-internal-comms](sw-internal-comms/SKILL.md) | 撰写 3P 周报、公司简报、FAQ、管理层更新及事件通报 | 按沟通类型选择格式，依据已有材料生成可审阅草稿 |
| [sw-web-artifacts-builder](sw-web-artifacts-builder/SKILL.md) | 构建多组件 React 交互产物，并按需打包为单个 HTML | 包含初始化、UI 组件和打包脚本，执行需具备相应环境与授权 |
| [sw-discernment-nudge](sw-discernment-nudge/SKILL.md) | 为可能用于行动的答案追加具体复核追问，帮助检查事实、推理和缺失背景 | 每次会话最多一次，用户已要求核实、审查或简短答复时跳过 |
| [sw-docx](sw-docx/SKILL.md) | 创建、读取和编辑 Word 文档与模板，处理排版、图片、修订和批注 | 保留 OOXML 工具与 schema，区分结构校验和逐页视觉检查 |
| [sw-pdf](sw-pdf/SKILL.md) | 读取、提取、创建和处理 PDF，支持表格、OCR、表单和页面转换 | 保留表单坐标、边界框和脚本工具契约，执行需具备相应依赖与授权 |
| [sw-pptx](sw-pptx/SKILL.md) | 创建、读取和编辑演示文稿与模板，处理主题、版式、原生图表及备注 | 保留配套工具与 schema，区分内容、结构和逐页视觉检查 |

## 安装与使用

将需要的**整个技能目录**复制到 Claude Code 用户级目录 `~/.claude/skills/`；Windows 通常为 `%USERPROFILE%\.claude\skills\`。未识别时重新打开会话或刷新技能列表。

```text
/sw-frontend-design 开发一个UI样式，先给配色、字体和布局方案。
/sw-skill-creator 把已确认的工作流程整理成skills，只编写文件，不运行评测。
/sw-doc-coauthoring 根据已有材料写技术方案，读者是研发和测试，先不做独立读者检查。
/sw-mcp-builder 为内部工单 API 设计 MCP 工具，先分析鉴权、分页和返回结构，不运行服务。
/sw-webapp-testing 检查本地页面的搜索和分页，使用已经运行的服务，保留截图和控制台错误。
/sw-claude-api 为现有 TypeScript 服务设计 Claude 流式接口，保留依赖和模型，先给方案，不调用 API。
/sw-internal-comms 根据提供的工作记录写一份 3P 周报，面向研发负责人，只生成草稿。
/sw-web-artifacts-builder 为资料浏览原型编写搜索、筛选和详情弹窗，只生成源码，先不构建。
/sw-discernment-nudge 根据现有信息建议一份季度计划，适用时在结尾补充具体复核追问。
/sw-docx 修改提供的 Word 合同条款，保留格式并记录修订，另存文件，不覆盖原稿。
/sw-pdf 从这个 PDF 提取正文和表格，先说明扫描件或文本型处理方式。
/sw-pptx 按提供的模板制作项目汇报，保留可编辑图表与演讲备注，另存新文件。
```

请求中说明目标、输入材料、已有约束和预期交付。自然语言也可用于选用技能，具体取决于宿主机制；实际执行遵循项目规则和已有授权。

## 维护与参考

- [Skills 编写指南](Skills编写指南.md)：新增或维护技能时参考，并同步更新本页索引。
- 各技能的具体用法与执行规则见对应的 `SKILL.md`。
- 参考项目：[Anthropic Skills](https://github.com/anthropics/skills)。借鉴其技能设计与工作流程，结合实际使用场景持续整理与完善。
