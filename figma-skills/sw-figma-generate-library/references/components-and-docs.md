# 组件、文档与交付核对

创建或修改组件、变体与使用文档时读取。一般导入、属性与绑定方法见 [设计系统模式](../../sw-figma-use/references/design-system-patterns.md)，失败续接见 [恢复与状态](../../sw-figma-use/references/recovery-and-state.md)。

## 定义真实组件能力

从本次设计规格或实际代码组件列出：用途、内容、默认值、尺寸、视觉/交互状态、可选元素、支持组合、依赖与不支持项。有源码时核对真实 props/参数与默认行为；独立设计库可直接按已确认规格设计，不需要虚构代码组件。

选择属性模型时保持功能完整：

| 能力 | 可用表达方式 | 核对点 |
|---|---|---|
| 文案 | TEXT 属性连接真实文字层 | `addComponentProperty` 返回的完整 key 实际写入引用 |
| 可选内容 | BOOLEAN 属性连接真实层的 `visible` | 默认值和隐藏后的布局符合规格 |
| 可替换图标/内容 | INSTANCE_SWAP 连接真实嵌套实例 | 使用真实组件，不拿空框充当图标实现 |
| 尺寸、风格或互斥状态 | 真实变体或可组合子组件 | 只枚举支持组合，状态在视觉或结构上确实有差异 |
| 主题 | 变量集合模式及语义别名 | 不为每个颜色值重复创建变体 |

不要自动生成所有属性的笛卡尔积，也不要设置固定 cap 截断用户要求。组合过多时按真实独立能力拆为嵌套组件、属性或分组，保留所有有效状态并说明组合方式。不得为减少数量删掉已承诺功能。

先建立被消费的必要资产。文件内嵌套本地组件实例不要求先发布整个库；发布是独立动作。远程实例可继续复用，是否允许修改远程源以实际权限为准。

## 完整教学片段：两种尺寸的按钮

**以下是教学输入与完整最小实现，未在本次编写任务中运行。** 本例规格只有 Compact/Comfortable 两种尺寸和 Label 文案属性，确实创建文本、Auto Layout、主题与数值绑定；不包含图标、禁用/悬停状态或原型交互。实际需求包含其他能力时必须完成那些能力，不能把本例当成通用按钮的完整实现。

执行入口为 `use_figma.code`，环境为 **Figma Design Plugin API**，不是本机 CLI、Node.js 或浏览器脚本。先加载官方指引、建立会话。前置资产来自 [基础变量](foundations.md) 的教学片段；读取其真实输出与当前文件对象后，才能使用这里的名称。

输入 `input`：`themeName`、`metricsName` 为本次已确认资产的确切集合名；名称必须唯一。`modeName` 是真实已存在模式，例子使用 Light。`pageName` 是已授权新页面名；`setName` 是组件集名；`font` 是可加载的字体。正式维护已有库时优先使用已读取 ID，本例只实现新页面创建；发现同名页面/集合歧义立即 `blocked`，不覆盖或假装更新成功。

```js
const input = {
  themeName: "教学 / Theme",
  metricsName: "教学 / Metrics",
  modeName: "Light",
  pageName: "教学 / Button",
  setName: "Button",
  font: { family: "Inter", style: "Regular" }
};
const createdPageIds = [];
const createdNodeIds = [];
let page = null;
let componentSet = null;
let step = "preflight";
try {
  const allCollections = await figma.variables.getLocalVariableCollectionsAsync();
  const themes = allCollections.filter(c => c.name === input.themeName);
  const metrics = allCollections.filter(c => c.name === input.metricsName);
  if (themes.length !== 1 || metrics.length !== 1 || themes[0].id === metrics[0].id) {
    return { status: "blocked", reason: "两个确切集合必须存在、不同且唯一",
      collections: [...themes, ...metrics].map(c => ({ id: c.id, name: c.name })) };
  }
  const theme = themes[0];
  const metric = metrics[0];
  const modes = theme.modes.filter(m => m.name === input.modeName);
  if (modes.length !== 1) return { status: "blocked", reason: "主题模式不存在或不唯一" };
  const required = [
    { name: "color/action", type: "COLOR", collectionId: theme.id },
    { name: "color/on-action", type: "COLOR", collectionId: theme.id },
    ...["space/compact-x", "space/compact-y", "space/comfortable-x", "space/comfortable-y",
      "space/content", "radius/control", "type/control-size"]
      .map(name => ({ name, type: "FLOAT", collectionId: metric.id }))
  ];
  const allVariables = await figma.variables.getLocalVariablesAsync();
  const tokens = {};
  for (const spec of required) {
    const found = allVariables.filter(v => v.name === spec.name && v.variableCollectionId === spec.collectionId);
    if (found.length !== 1 || found[0].resolvedType !== spec.type) {
      return { status: "blocked", reason: "变量缺失、重复或类型不符", token: spec.name };
    }
    tokens[spec.name] = found[0];
  }
  const conflicts = figma.root.children.filter(p => p.name === input.pageName);
  if (conflicts.length) {
    return { status: "blocked", reason: "先读取已有页面，定向续接",
      conflictIds: conflicts.map(p => p.id) };
  }
  await figma.loadFontAsync(input.font);
  step = "page";
  page = figma.createPage();
  createdPageIds.push(page.id);
  page.name = input.pageName;
  await figma.setCurrentPageAsync(page);
  const components = [];
  const labels = [];
  const specs = [
    { size: "Compact", x: "space/compact-x", y: "space/compact-y" },
    { size: "Comfortable", x: "space/comfortable-x", y: "space/comfortable-y" }
  ];
  for (const spec of specs) {
    step = "variant/" + spec.size;
    const component = figma.createComponent();
    createdNodeIds.push(component.id);
    page.appendChild(component);
    component.name = "Size=" + spec.size;
    component.layoutMode = "HORIZONTAL";
    component.primaryAxisSizingMode = "AUTO";
    component.counterAxisSizingMode = "AUTO";
    component.primaryAxisAlignItems = "CENTER";
    component.counterAxisAlignItems = "CENTER";
    component.setBoundVariable("paddingLeft", tokens[spec.x]);
    component.setBoundVariable("paddingRight", tokens[spec.x]);
    component.setBoundVariable("paddingTop", tokens[spec.y]);
    component.setBoundVariable("paddingBottom", tokens[spec.y]);
    component.setBoundVariable("itemSpacing", tokens["space/content"]);
    for (const corner of ["topLeftRadius", "topRightRadius", "bottomLeftRadius", "bottomRightRadius"]) {
      component.setBoundVariable(corner, tokens["radius/control"]);
    }
    component.fills = [figma.variables.setBoundVariableForPaint(
      { type: "SOLID", color: { r: 0, g: 0, b: 0 } }, "color", tokens["color/action"]
    )];
    const label = figma.createText();
    createdNodeIds.push(label.id);
    component.appendChild(label);
    label.name = "Label";
    label.fontName = input.font;
    label.characters = "继续";
    label.textAutoResize = "WIDTH_AND_HEIGHT";
    label.setBoundVariable("fontSize", tokens["type/control-size"]);
    label.fills = [figma.variables.setBoundVariableForPaint(
      { type: "SOLID", color: { r: 1, g: 1, b: 1 } }, "color", tokens["color/on-action"]
    )];
    components.push(component);
    labels.push(label);
  }
  step = "combine-and-properties";
  componentSet = figma.combineAsVariants(components, page);
  createdNodeIds.push(componentSet.id);
  componentSet.name = input.setName;
  componentSet.description = "教学按钮：Compact / Comfortable；Label 为文案属性。主题由变量模式控制，未包含其他状态或交互。";
  componentSet.setExplicitVariableModeForCollection(theme, modes[0].modeId);
  const labelProperty = componentSet.addComponentProperty("Label", "TEXT", "继续");
  for (const label of labels) {
    label.componentPropertyReferences = { characters: labelProperty };
  }
  let nextX = 24;
  let maxHeight = 0;
  for (const variant of components) {
    variant.x = nextX;
    variant.y = 24;
    nextX += variant.width + 24;
    maxHeight = Math.max(maxHeight, variant.height);
  }
  componentSet.resize(nextX, maxHeight + 48);
  componentSet.x = 40;
  componentSet.y = 40;
  return { status: "created", pageId: page.id, componentSetId: componentSet.id,
    variantIds: components.map(c => c.id), labelProperty,
    createdPageIds, createdNodeIds,
    tokenIds: Object.fromEntries(Object.entries(tokens).map(([name, variable]) => [name, variable.id])),
    mode: { collectionId: theme.id, modeId: modes[0].modeId },
    pendingChecks: ["实际属性与变量绑定", "长文案与尺寸", "浅深模式视觉"] };
} catch (error) {
  return { status: "needs-reconcile", step, error: String(error),
    pageId: page ? page.id : null, componentSetId: componentSet ? componentSet.id : null,
    createdPageIds, createdNodeIds };
}
```

输出含实际页面、组件集、每个变体、相关变量和模式 ID，以及 `addComponentProperty` 返回的完整 Label key。`created` 不代表核对完成；`needs-reconcile` 表示先读实际对象，不能整段重跑创建或删除同一批次中成功变量。本例没有自动续建、发布、源码同步或通用清理功能。

## 文档组织与变更兼容性

文档是范围内的真实交付：

- foundation：用途、值/单位、语义别名、模式切换、代码语法来源和例外。
- component：使用场景、默认值、实际属性 key、支持状态/组合、布局约束、实例示例及不支持项。
- 维护记录：哪些既有属性/变体/变量受影响，消费者需要怎样迁移，哪些保持兼容。

小库可将说明放在组件描述与同页示例；复杂库按用途组织页面，不机械创建空封面、空文档框或每组件一页。文档要求含模式/变体示例时应生成真实实例并应用实际状态，不能仅列名字。文字页先确认字体与布局，记录创建的相关 ID。

删除/改名属性或变体前读取使用处和已有覆盖值；变更定义不等于迁移了实例。不能为了整洁自动重建组件集，让旧实例失去链接。重要接口取舍尚未决定时交付具体冲突，其他独立工作继续。

## 按能力与授权选取核对

| 核对面 | 证据 | 不能据此声称 |
|---|---|---|
| 结构 | 相关页面/节点的真实层级、布局与尺寸 | 截图和所有主题正常 |
| 变体 | 实际支持组合逐项对应定义，无重复/缺项 | 数量相等就代表组合正确 |
| 属性 | 定义、完整 key、真实子层引用和实际实例覆盖 | 只有定义即文案可编辑 |
| 绑定 | 对应字段的实际变量 ID、类型、别名解析与模式 | 同色、同名即绑定成功 |
| 视觉 | 目标模式/状态截图及必要局部细节 | 所有状态或无障碍全面通过 |
| 可访问性 | 实际颜色对/字号、目标尺寸、焦点表现等有依据检查 | 未测对比度就给出精确比率 |
| 代码映射 | 已存在实现及工具实际保存回执 | 自动同步源码或已发布库 |

本次没有执行权限时可做结构/API 源码推演与待检查清单，不能把表格当成已完成检查。图像工具不可用时，交付结构与绑定读取结果并列出视觉未知；需要验证真实交互时另按本次授权处理。

## 教学输入到输出

输入：“独立设计库，只建浅深变量与两种尺寸的按钮，Label 可编辑，不含图标或交互；不发布。”

预期交付：“提供真实集合 ID、组件集链接、两个尺寸的变体 ID 与实际 Label key；说明继承/显式选择的主题模式。报告实际做过的结构、绑定或截图检查及未做项，资产仍在当前文件草稿中。”此例不伪造 ID、链接、检查结果或发布记录。

输入：“源码支持少数组合，维护已有组件集，保留实例。”

预期交付：“按实际支持组合列出本次补齐/修改项、属性迁移影响和相关真实 ID；复用原组件身份，未确定的组合不擅自生成，也不靠固定上限丢弃能力。”

内容维护记录：已调整真实组件内容、属性连接、变体范围及核对证据说明。
