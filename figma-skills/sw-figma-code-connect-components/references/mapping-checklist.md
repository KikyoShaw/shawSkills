# Code Connect 映射核对

用于候选匹配、属性模板和不确定写入的对账。以当前工具声明和真实返回为准；本文件不代替账户权限检查，也不授予发布或工程写入权限。

## 节点与代码身份

1. 从用户提供的 Design 节点链接或已读响应提取文件与节点。分支链接使用分支 fileKey；省略节点的文件链接不能当成组件节点。
2. 将普通节点的 URL 形式 `数字-数字` 转为工具形式 `数字:数字`；已有冒号形式保持原样。只处理提取出的节点字段，不全局替换 URL，也不按输入格式反向切换。
3. 当前映射工具接受普通节点 ID。遇到实例后代的复合 ID，从实际响应定位对应主组件或组件集；不能截断复合 ID、改写为猜测 ID，或把选区容器 ID 用作每个组件 ID。
4. 读取已有映射并核对框架标签。已有映射与本次目标一致时复用；不同映射属于冲突，不能自动覆盖或删除。
5. 读取真实代码实现及调用位置，确认代码符号、导出或注册方式、来源路径、用途、属性与默认值。名称相同不足以证明组件相同。来源按当前工具接受的形式填写，并说明相对路径的工程根；不上传作者机器绝对路径、凭据或临时资源 URL。

规范化不需要额外命令或脚本。源输入不符合当前工具的 ID 格式时保留原值、说明缺项，继续已有材料支持的匹配分析。

## 框架标签

当前映射工具的 `label` 枚举如下。调用前再以宿主声明核对；不要用任意框架名替换枚举，也不要因为某个标签缺失而假冒另一框架。

| 领域 | 可用标签 |
|---|---|
| Web 与组件展示 | `React`、`Web Components`、`Vue`、`Svelte`、`Storybook`、`Javascript` |
| Apple 平台 | `Swift`、`Swift UIKit`、`Objective-C UIKit`、`SwiftUI` |
| Android | `Compose`、`Java`、`Kotlin`、`Android XML Layout` |
| 跨平台与文档 | `Flutter`、`Markdown` |

`clientFrameworks`、`clientLanguages` 是工具接收的工程上下文字符串，按实际工程填写；确实未知时使用工具允许的 `unknown`。它们与映射的 `label` 职责不同。

## 简单映射与属性模板

| 用户目标 | 所需证据与写入 |
|---|---|
| 关联设计组件与现有代码组件 | 核对 `nodeId`、`componentName`、`source`、`label`；创建简单映射，不声称已经转换属性 |
| 在 Figma 展示带属性的代码用法 | 先用 `get_context_for_code_connect` 读取组件属性定义、变体选项、后代与属性引用；再提供完整受支持的 `template` 和必要的 `templateDataJson` |
| 本地 Code Connect 模板文件 | 这是额外的工程产物。仅在当前任务授权覆盖时按真实 SDK、工程格式和安装状态处理，不把远端映射回执说成本地文件已生成或已发布 |

当前 `add_code_connect_map` 和 `send_code_connect_mappings` 的每个映射项均支持模板字段。提供 `template` 会创建完整模板记录，省略则是简单组件映射。`template` 是可执行的 Code Connect JS 模板内容；不是 Figma Plugin API 画布脚本，也不是本机 CLI 命令。

只有已核实的模板语法、属性绑定方式及完整内容才能进入写入。可参考本次工程已有有效模板或当前宿主提供的 Code Connect 指引；没有依据时先交付属性对应表和缺项，不臆造模板 SDK 调用。用户要求属性模板而暂时只能建立简单映射时，不能把降级结果算作全部完成。

`templateDataJson` 是 JSON 字符串，而非任意对象；当前声明提及 `isParserless`、`imports`、`nestable`、`props`。只填写当前模板确实需要且语义已核实的字段。不得用空模板或教学占位内容发起写入。

逐项核对属性：

- 设计属性的真实名称、类型、默认值、变体范围及属性引用。
- 代码公开属性的名称、类型、默认值和合法取值；含义相同才连接。
- 布尔值、枚举、文本、嵌套实例和插槽按实际能力分别处理；遗漏、不可表达或需组合的对应明确列出。
- 不为了映射擅自重命名设计属性或修改代码公开接口；这类变更需要属于本次任务范围。

## 调用数据形态

以下是教学用参数形态，不是可直接执行的脚本。`ctx`、`approved` 均表示已核实的本次数据，不包含虚构文件或节点 ID。

```text
get_code_connect_map({
  fileKey: ctx.fileKey,
  nodeId: ctx.scopeNodeId,
  codeConnectLabel: ctx.label,
  sessionId: ctx.sessionId
})

add_code_connect_map({
  fileKey: ctx.fileKey,
  nodeId: approved.componentNodeId,
  componentName: approved.codeSymbol,
  source: approved.source,
  label: approved.label,
  sessionId: ctx.sessionId
})

send_code_connect_mappings({
  fileKey: ctx.fileKey,
  nodeId: ctx.scopeNodeId,
  mappings: approved.mappingItems,
  clientFrameworks: ctx.frameworks,
  clientLanguages: ctx.languages,
  sessionId: ctx.sessionId
})
```

`send_code_connect_mappings.nodeId` 标识读取建议时的目标范围，`mappings[].nodeId` 标识各实际组件。模板分支在对应映射项内增加完整 `template` 与必要的 `templateDataJson`。已有准确指定的单个对应关系可走 `add_code_connect_map`；发现多个候选时使用建议、用户选择和批量保存流程。

## 写入前与失败后

写入前应有可审阅的对应关系：设计组件链接及 ID、代码位置及符号、框架标签、匹配依据、简单映射或模板、未覆盖属性。用户已明确确定这些对应时直接沿用；尚有实质歧义时只询问该项选择。

失败、超时或批量响应不完整后：

1. 保留已返回的组件 ID、回执与每项状态，不假定整批回滚或整批残留。
2. 用相同目标和框架标签读取映射，逐项对账。不能因建议列表少了一项就断言保存成功。
3. 映射读取若只返回 `codeConnectSrc` 与 `codeConnectName`，只能核对这些字段；不能据此确认模板内容、属性绑定或模板版本。
4. 已确认一致的成功项保留。只有已确认未写入、原因已解决且仍在原授权内的项才重试；无法确认的项标为结果未知，停止该项重写。
5. 权限或资格错误时按实际错误及 `whoami` 结果解释；不根据源文档预设固定套餐，不把资产错误一律归因于代码路径。

交付按组件区分已创建、已存在且一致、待选择、失败与结果未知。映射只记录对应关系或展示代码用法，不自动改动、同步或发布双方源码。

<!-- 维护标记：2026-12-17，更新节点规范化、属性模板与部分写入对账约定。 -->
