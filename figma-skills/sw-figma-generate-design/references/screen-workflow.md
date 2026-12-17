# 页面工作流与教学片段

仅在生成/更新页面或需要对应示例时读取。文件/会话/API/恢复通则以 [基础工具契约](../../sw-figma-use/references/tool-contract.md)、[Plugin API](../../sw-figma-use/references/plugin-api.md) 和 [恢复与状态](../../sw-figma-use/references/recovery-and-state.md) 为准。

## 选择来源和交付路径

| 输入与条件 | 动作与结果 |
|---|---|
| 描述，无工程源码 | 提炼内容层级、尺寸和状态，在已授权文件内创作；设计假设可见 |
| 源码，不能运行或没有运行授权 | 读取实际入口、组件默认值、主题和资源，用 `use_figma` 构建；报告未观察原页面 |
| 首次导入可运行 Web 页面，具有明确运行/访问/捕获授权 | 按当前 `generate_figma_design` 契约捕获布局，同时用 `use_figma` 复用资产并构建可编辑页面；依据捕获结果调整 |
| 已有 Figma 页面与新描述/源码 | 读取已有子树，用 `use_figma` 更新相关节点；不重新捕获或重建整页 |
| 非 Web 或当前捕获工具不支持 | 按描述、源码和已提供视觉材料构建；不能假设 Web 捕获兼容其他平台 |
| 仅要求代码导入为可运行 code layer | 按当前代码导入工具与其官方指引执行；其产物不等于原生可编辑设计节点，重大交付歧义须明确 |

首次 Web 捕获需要已存在的设计文件；新文件先创建，再建立会话。当前捕获工具以文件 key 获取脚本/捕获 ID，再按返回指引提交与轮询。每个捕获 ID 单次使用；每个用户导入请求生成新的 `promptId` 并在该请求相关导入调用中复用。不要从源码目录推断用户授权启动服务；本地先定位真实页面、启动方式和 URL。外部网站按工具声明使用其要求的浏览器能力，不能把本地捕获 hash 方案套到外部网站。缺少所需能力时沿用源码/描述分支。

需要并行捕获参考与搭建时，工具能力及目标必须允许，且不得让同一画布上的变更互相冲突；画布修改保持串行。记录捕获实际创建的页面/节点 ID。参考对齐完成后，仅在临时引用目的已结束、归属清楚且删除在授权内时清除这些 ID；捕获出错或返回不全先对账。若用户要求保留捕获成果，则保留并注明用途。

## 资产复用的最小决策

1. 先识别本次确实需要的资产，例如操作按钮、正文文字样式和内容背景变量。
2. 优先从指定页面中的实例及绑定读取；实例主组件用支持的异步获取接口。局部查询不自动扫描整文件。
3. 尚未定位的资产再批量检索。以下是**教学参数形态**，`fileKey`、`sessionId` 必须填当前真实返回值，词项必须来自本次需求：

```js
{
  fileKey,
  sessionId,
  queries: [
    { entity: "component", query: "Button" },
    { entity: "style", query: "Body" }
  ]
}
```

4. 读取返回资产的真实 key、属性定义和目标变体后导入。一个必要资产没有结果时，判断能否用当前图形/文本创作，不能继续枚举同义词试探。
5. 有兼容资产就使用实例和变量绑定；没有可用库不构成创作阻断。不为了一个页面额外建设主题体系、文档站或全量组件库。

## 可用片段：无库的确认页

**这是教学输入与实现，未在本次编写任务中执行。** 它展示最小完整页面，不代表最终视觉验收，也不添加原型跳转或真实业务行为。生产任务用实际文案、字体、尺寸及已有资产替换示例选择。

执行环境为 `use_figma.code` 的 **Figma Design Plugin API 上下文**，不是本机 JavaScript、Node.js 或终端脚本。先完成官方指引加载、文件会话与授权；把下列完整内容作为代码体，使用顶层 await/return。

输入 `input`：`pageId` 为实际读取的页面 ID；为 `null` 时允许创建名为 `pageName` 的新页面。`rootName`、`title`、`body`、`action` 为本次内容；`width` 为正的页面宽度，教学片段要求至少 320；`font` 是当前确实可用的 family/style。例子使用 `Inter / Regular`，不能把字体可用性当成所有环境的保证。

已有对象处理：已有页面按实际 ID 定位；创建分支发现同名页面，或目标页面有同名根容器，均返回 `blocked` 和冲突 ID，要求先读取对象，不覆盖、不追加副本。已经确认属于本次未完成任务时应定向续接；本例不提供自动更新能力。

```js
const input = {
  pageId: null,
  pageName: "教学 / 确认页",
  rootName: "确认页",
  title: "已保存",
  body: "你可以返回清单，继续整理下一项内容。",
  action: "返回清单",
  width: 640,
  font: { family: "Inter", style: "Regular" }
};
const createdPageIds = [];
const createdNodeIds = [];
let page = null;
let root = null;
try {
  if (!Number.isFinite(input.width) || input.width < 320) {
    return { status: "blocked", reason: "页面宽度必须为至少 320 的有限数值" };
  }
  if (input.pageId !== null) {
    const found = await figma.getNodeByIdAsync(input.pageId);
    if (!found || found.type !== "PAGE") {
      return { status: "blocked", reason: "指定页面不存在或类型不符" };
    }
    page = found;
    await figma.setCurrentPageAsync(page);
    const conflicts = page.children.filter(n => n.name === input.rootName);
    if (conflicts.length) {
      return { status: "blocked", reason: "先读取已有根容器", pageId: page.id,
        conflictIds: conflicts.map(n => n.id) };
    }
  } else {
    const conflicts = figma.root.children.filter(p => p.name === input.pageName);
    if (conflicts.length) {
      return { status: "blocked", reason: "先读取已有页面",
        conflictIds: conflicts.map(p => p.id) };
    }
  }
  await figma.loadFontAsync(input.font);
  if (!page) {
    page = figma.createPage();
    createdPageIds.push(page.id);
    page.name = input.pageName;
    await figma.setCurrentPageAsync(page);
  }
  let right = 0;
  for (const child of page.children) right = Math.max(right, child.x + child.width);
  root = figma.createFrame();
  createdNodeIds.push(root.id);
  page.appendChild(root);
  root.name = input.rootName;
  root.x = right + 120;
  root.y = 0;
  root.layoutMode = "VERTICAL";
  root.resize(input.width, 100);
  root.primaryAxisSizingMode = "AUTO";
  root.counterAxisSizingMode = "FIXED";
  root.paddingLeft = 32;
  root.paddingRight = 32;
  root.paddingTop = 32;
  root.paddingBottom = 32;
  root.itemSpacing = 20;
  root.fills = [{ type: "SOLID", color: { r: 1, g: 1, b: 1 } }];

  for (const item of [
    { name: "标题", text: input.title, size: 28 },
    { name: "说明", text: input.body, size: 16 }
  ]) {
    const text = figma.createText();
    createdNodeIds.push(text.id);
    root.appendChild(text);
    text.name = item.name;
    text.fontName = input.font;
    text.fontSize = item.size;
    text.characters = item.text;
    text.fills = [{ type: "SOLID", color: { r: 0.12, g: 0.12, b: 0.12 } }];
    text.resize(input.width - 64, text.height);
    text.textAutoResize = "HEIGHT";
    text.layoutSizingHorizontal = "FILL";
  }
  const action = figma.createFrame();
  createdNodeIds.push(action.id);
  root.appendChild(action);
  action.name = "操作";
  action.layoutMode = "HORIZONTAL";
  action.primaryAxisSizingMode = "AUTO";
  action.counterAxisSizingMode = "AUTO";
  action.paddingLeft = 20;
  action.paddingRight = 20;
  action.paddingTop = 12;
  action.paddingBottom = 12;
  action.cornerRadius = 8;
  action.fills = [{ type: "SOLID", color: { r: 0.12, g: 0.12, b: 0.12 } }];
  const label = figma.createText();
  createdNodeIds.push(label.id);
  action.appendChild(label);
  label.name = "操作文案";
  label.fontName = input.font;
  label.fontSize = 16;
  label.characters = input.action;
  label.textAutoResize = "WIDTH_AND_HEIGHT";
  label.fills = [{ type: "SOLID", color: { r: 1, g: 1, b: 1 } }];
  return { status: "created", pageId: page.id, rootId: root.id,
    createdPageIds, createdNodeIds, pendingChecks: ["结构与视觉核对"] };
} catch (error) {
  return { status: "needs-reconcile", error: String(error),
    pageId: page ? page.id : null, rootId: root ? root.id : null,
    createdPageIds, createdNodeIds };
}
```

结果 `created` 只表示代码执行到返回位置，不表示视觉正确。`blocked` 表示需解决输入/冲突；`needs-reconcile` 返回错误及已收集 ID。错误后的持久状态未知，先读取实际对象，不直接重跑创建分支或整批删除。即使返回创建 ID，也要以当前文件中能否解析到对象为准。

## 更新与核对

更新前核对目标节点 ID、类型、父容器和实际组件属性。只改需要变化的字段；不要先删除原节点再发现新组件或字体不可用。更换主组件前记录必要覆盖值，并核对目标暴露的真实属性，防止文案丢失或误用默认变体。

核对根据本次授权和工具能力选取：

- 结构：目标区块已在指定根容器内，Auto Layout 父子尺寸有界，文案及状态齐全。
- 复用：实际实例主组件、变体、样式与变量绑定符合选择；局部固定值有依据。
- 图像：截图中的裁切、重叠、占位内容和错位；长页面需要时看局部细节。
- 对照：有原页面观测才声称与原页面作视觉比较；只有源码时明确是源码结构与样式推导。

## 教学输入到输出

输入：“无工程，已有设计文件，创建上面的确认页；只允许创作和结构读取。”

预期交付形态：“在指定文件新增确认页，包含标题、说明与操作文案。提供实际根节点链接和节点 ID；结构读取覆盖了容器与文本，未查看截图、未观察原应用，原型跳转不在本次范围。若字体加载失败，交付受阻原因及恢复位置。”此处不伪造真实链接或成功执行记录。

输入：“根据设置页源码更新给定节点，不运行工程。”

预期交付形态：“提供实际更新节点链接、已更新区块和保留的手工内容；依据源码中的布局与默认属性进行转换，未观察原页面运行效果。列明源码未给出的状态和待确认素材。”

内容维护记录：已调整会话、检索、页面来源分支与失败恢复说明。
