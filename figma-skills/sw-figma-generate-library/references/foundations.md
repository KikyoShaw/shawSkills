# 基础变量与代码映射

在创建/维护变量、模式、样式或映射 token 时读取。通用 API 与绑定方法见 [设计系统模式](../../sw-figma-use/references/design-system-patterns.md)，失败对账见 [恢复与状态](../../sw-figma-use/references/recovery-and-state.md)。

## 从输入确定资产规格

先做简洁的来源映射，避免把“源码里出现的数值”全部复制成 token：

| 信息 | 独立设计库 | 有代码来源 |
|---|---|---|
| 名称、用途与值 | 本次已确认的设计规格 | 实际声明、引用位置、默认值及覆盖规则 |
| 单位 | 明确 Figma 中的单位及意图 | 记录来源单位、转换基准；不能把 rem、dp、sp 直接当像素 |
| 模式 | 本次需要的主题与切换方式 | 核对真实主题覆盖和 fallback，不凭文件名推断 |
| codeSyntax | 没有代码平台就不设 | 逐项对应真实符号和平台表达式 |
| 组件消费 | 本次实际组件需求 | 实际组件属性、默认值、支持组合 |

相同名称但类型、语义或单位不同不能直接覆盖。变更值前检查直接绑定/别名消费者；集合与模式的增加、替换和删除按本次范围处理。导入外部变量要使用实际资产 key，不能把本地 ID 当库 key。

按语义、模式切换和团队使用方式划分集合；不设固定数量门槛。需要时采用原始值 → 语义别名 → 消费组件。小库不强求多层，已经有稳定 token 体系时沿用其结构。别名目标类型一致，无循环；每个要求支持的模式都要有值，跨集合别名还需考虑目标集合模式的继承/显式选择。

作用域按消费者选择，例如颜色的 `FRAME_FILL`、`SHAPE_FILL`、`TEXT_FILL`、`STROKE_COLOR`，数值的 `GAP`、`CORNER_RADIUS`、`FONT_SIZE`。`[]` 表示不在属性选择器中推荐的内部变量，不等于已从库发布中隐藏。不能只因所有值都是数值就统一设 `GAP`。

模式增加受当前能力和账户限制影响。错误时保留真实响应，先对账，不能写死套餐额度或把任意 `addMode` 错误都当套餐限制。需要替代主题方案且会改变交付时先解决重大取舍，不能默默删掉用户要求的模式。

## 代码语法与样式

`setVariableCodeSyntax` 当前平台名为 `WEB`、`ANDROID`、`iOS`，大小写须准确。

- 真实来源是 CSS 自定义属性时，WEB 值可以是 `var(--实际变量名)`；不能用 Figma token 名机械生成 CSS 变量。
- 来源是其他 Web 表达式或移动端符号时，保留已核实的实际表达式，不擅加 CSS wrapper。
- 无代码源、平台未知、符号不可确认时留空并在交付标明。独立库不因缺少 codeSyntax 判失败。
- 变量代码语法只是 Dev Mode 代码提示，不会创建源码声明、完成 Code Connect 或发布组件库。

文字样式包含真实字体族/样式、字号、行高、字距和必要变量绑定；先加载字体，再赋值。效果样式依据本次规格建立阴影/模糊，不凭主题名套某一 UI 框架。已有可复用样式优先沿用。遇到缺字体时说明影响，未授权的重要替换不能静默进行。

## 完整教学片段：浅深主题与按钮所需变量

**以下为教学输入与实现，未在编写任务中运行。** 颜色与数值只是此例的中性规格，不是其他任务的默认主题。此例明确要求浅深模式，创建三个集合、颜色原始值、语义别名和按钮所需数值；可衔接 [组件与文档](components-and-docs.md) 中的教学组件。

执行入口为 `use_figma.code`，环境为 **Figma Design Plugin API**，不是本机 CLI/Node.js。先加载当前工具要求的官方指引、建立文件会话并确认本次写入范围。下列顶层代码可以整段作为代码体，不使用模块 import 或插件结束函数。

输入 `input`：`names` 是本次允许创建的三个不同集合名；`codeSyntax` 是可选的真实 `变量名 → 平台 → 表达式` 映射，示例为空，不虚构平台符号。`metrics`、`palette`、`semantics` 是本例显式设计规格；替换时需同时核对类型、别名和消费者。

已有对象策略：发现任一同名本地集合即在写入前返回 `blocked` 及冲突 ID，不将未知对象当成自己的集合。不修改/合并旧集合；已明确属于上次任务时，先按返回 ID 读取，再另做定向补齐。

```js
const input = {
  names: { primitives: "教学 / Primitives", theme: "教学 / Theme", metrics: "教学 / Metrics" },
  codeSyntax: {}
};
const palette = [
  { name: "neutral/light", value: { r: 1, g: 1, b: 1 } },
  { name: "neutral/dark", value: { r: 0.12, g: 0.12, b: 0.12 } },
  { name: "neutral/soft", value: { r: 0.86, g: 0.86, b: 0.86 } }
];
const semantics = [
  { name: "color/surface", light: "neutral/light", dark: "neutral/dark", scopes: ["FRAME_FILL", "SHAPE_FILL"] },
  { name: "color/text", light: "neutral/dark", dark: "neutral/light", scopes: ["TEXT_FILL"] },
  { name: "color/action", light: "neutral/dark", dark: "neutral/soft", scopes: ["FRAME_FILL", "SHAPE_FILL"] },
  { name: "color/on-action", light: "neutral/light", dark: "neutral/dark", scopes: ["TEXT_FILL"] }
];
const metrics = [
  { name: "space/compact-x", value: 12, scopes: ["GAP"] },
  { name: "space/compact-y", value: 8, scopes: ["GAP"] },
  { name: "space/comfortable-x", value: 20, scopes: ["GAP"] },
  { name: "space/comfortable-y", value: 12, scopes: ["GAP"] },
  { name: "space/content", value: 8, scopes: ["GAP"] },
  { name: "radius/control", value: 8, scopes: ["CORNER_RADIUS"] },
  { name: "type/control-size", value: 16, scopes: ["FONT_SIZE"] }
];
const createdCollectionIds = [];
const createdVariableIds = [];
const collections = {};
const variables = {};
let step = "preflight";
try {
  const names = Object.values(input.names);
  if (names.some(n => typeof n !== "string" || !n.trim()) || new Set(names).size !== names.length) {
    return { status: "blocked", reason: "集合名必须非空且互不重复" };
  }
  const knownNames = new Set([...palette, ...semantics, ...metrics].map(s => s.name));
  for (const [name, syntax] of Object.entries(input.codeSyntax)) {
    if (!knownNames.has(name) || !syntax || typeof syntax !== "object") {
      return { status: "blocked", reason: "代码映射变量名或内容不符", name };
    }
    for (const [platform, value] of Object.entries(syntax)) {
      if (!["WEB", "ANDROID", "iOS"].includes(platform) || typeof value !== "string" || !value.trim()) {
        return { status: "blocked", reason: "代码语法平台或表达式不符", name, platform };
      }
    }
  }
  const local = await figma.variables.getLocalVariableCollectionsAsync();
  const conflicts = local.filter(c => names.includes(c.name));
  if (conflicts.length) {
    return { status: "blocked", reason: "先读取已有集合",
      conflicts: conflicts.map(c => ({ id: c.id, name: c.name })) };
  }
  for (const [role, modeNames] of [
    ["primitives", ["Value"]], ["theme", ["Light", "Dark"]], ["metrics", ["Value"]]
  ]) {
    step = "collection/" + role;
    const collection = figma.variables.createVariableCollection(input.names[role]);
    createdCollectionIds.push(collection.id);
    collections[role] = { id: collection.id, modeIds: {} };
    const firstModeId = collection.defaultModeId;
    collection.renameMode(firstModeId, modeNames[0]);
    collections[role].modeIds[modeNames[0]] = firstModeId;
    for (const modeName of modeNames.slice(1)) {
      collections[role].modeIds[modeName] = collection.addMode(modeName);
    }
  }
  const primitiveCollection = await figma.variables.getVariableCollectionByIdAsync(collections.primitives.id);
  const themeCollection = await figma.variables.getVariableCollectionByIdAsync(collections.theme.id);
  const metricCollection = await figma.variables.getVariableCollectionByIdAsync(collections.metrics.id);
  if (!primitiveCollection || !themeCollection || !metricCollection) throw new Error("创建后集合无法定位，需对账");
  for (const spec of palette) {
    step = spec.name;
    const variable = figma.variables.createVariable(spec.name, primitiveCollection, "COLOR");
    createdVariableIds.push(variable.id);
    variables[spec.name] = variable.id;
    variable.scopes = [];
    variable.setValueForMode(collections.primitives.modeIds.Value, spec.value);
  }
  for (const spec of semantics) {
    step = spec.name;
    const variable = figma.variables.createVariable(spec.name, themeCollection, "COLOR");
    createdVariableIds.push(variable.id);
    variables[spec.name] = variable.id;
    variable.scopes = spec.scopes;
    variable.setValueForMode(collections.theme.modeIds.Light,
      { type: "VARIABLE_ALIAS", id: variables[spec.light] });
    variable.setValueForMode(collections.theme.modeIds.Dark,
      { type: "VARIABLE_ALIAS", id: variables[spec.dark] });
  }
  for (const spec of metrics) {
    step = spec.name;
    const variable = figma.variables.createVariable(spec.name, metricCollection, "FLOAT");
    createdVariableIds.push(variable.id);
    variables[spec.name] = variable.id;
    variable.scopes = spec.scopes;
    variable.setValueForMode(collections.metrics.modeIds.Value, spec.value);
  }
  for (const [name, platforms] of Object.entries(input.codeSyntax)) {
    step = "codeSyntax/" + name;
    const variable = await figma.variables.getVariableByIdAsync(variables[name]);
    if (!variable) throw new Error("代码语法目标变量无法定位");
    for (const [platform, value] of Object.entries(platforms)) {
      variable.setVariableCodeSyntax(platform, value);
    }
  }
  return { status: "created", collections, variables, createdCollectionIds, createdVariableIds,
    codeSyntax: input.codeSyntax, pendingChecks: ["模式值、别名解析、消费者绑定及视觉"] };
} catch (error) {
  return { status: "needs-reconcile", step, error: String(error), collections, variables,
    createdCollectionIds, createdVariableIds };
}
```

输出 `collections` 含真实集合 ID 与 `modeIds`；`variables` 为变量名到实际 ID；`created*Ids` 用于后续对账。`created` 只表示执行到返回位置。`blocked` 停在预检；`needs-reconcile` 给出阶段、错误和已收集 ID，持久状态仍需读取确认。代码不执行清理、不声称事务性、不自动重试，也不保证中断后的完整 ID 账本。集合创建后的错误可能影响后续消费者，须读取模式与实际变量再补齐，不删除已成功的独立资产。

## 结构与绑定核对

按实际授权读取相关集合、变量和绑定，核对名称/类型/归属、模式 ID 与值、别名目标与循环、作用域，以及代码语法是否来自真实平台符号。主题效果需要在相应容器应用实际模式并查看真实结果；变量表存在不代表主题切换已正确。

新建变量并不会自动绑定组件。消费者必须实际调用对应绑定 API，不能把值相同或名称相近当成已连接。只做源码/内容分析时，报告检查方案与未知，不生成“全部通过”的结果。

## 教学输入到输出

输入：“创建独立库的浅深主题和上述按钮所需变量，无代码工程。”

预期交付：真实集合与变量 ID、模式名称到 ID、别名关系、用途说明；codeSyntax 未设置并说明无已确认代码来源。若只完成变量创建，组件和视觉检查仍标为待办，不能称整库完成。

输入：“按已给工程的现有 token 更新指定集合，仅 WEB 平台。”

预期交付：来源声明/单位 → 真实设计变量 → 已核实 Web 表达式的映射；列出实际更新和冲突项。尚未确认的表达式保持未知，不机械生成 `--token-name`。

内容维护记录：已调整模式、代码语法、对象定位与失败返回约定。
