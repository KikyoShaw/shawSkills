# Plugin API 操作规则

这里的 JavaScript 只在 `use_figma` 的 Figma Plugin API 上下文执行。它不是本机 CLI、Node.js、浏览器页面脚本或可直接运行的 `.ts` 程序。使用前先遵循 [工具契约](tool-contract.md) 的会话、官方指引前置和编辑器分流。

## 1. 运行边界

- 使用普通 JavaScript、顶层 `await` 和顶层 `return`；工具负责执行包装。不要使用 async IIFE，不调用 `figma.closePlugin()`。
- `return` 只返回可序列化的普通数据、标识和必要属性；不要返回 Figma 节点代理、带方法的对象或循环引用。`console.log()` 不是可靠的工具输出，`figma.notify()` 在当前执行环境不可用。
- 等待所有异步操作，包括页面切换、字体加载、组件导入和异步查询。不能用未等待的 `forEach(async ...)`；有依赖的操作用顺序 `for...of`，真正独立的读取才考虑受控并行并等待全部结果。
- 当前 MCP 明确不支持 `loadAllPagesAsync`、`getPluginData`、`setPluginData`、`createImageAsync`；不因原生类型包含它们而调用。图片使用 [上下文与资产](context-and-assets.md) 中受支持的工具。
- 保存文件版本用当前 `save_file_version` 工具，且仅在本次任务需要时使用；不要依赖在 `use_figma` 中无效的 `figma.saveVersionHistoryAsync`。
- 不预设 `require`、本机文件系统、DOM、任意网络请求、持久全局变量或插件 UI 可用。共享数据方法也必须按当前宿主能力确认，不能作为唯一恢复方式。
- 分步执行以依赖和可对账边界为准，不固定每个调用只能创建一个对象。失败后先核对状态，详见 [recovery-and-state.md](recovery-and-state.md)。

## 2. 页面和节点定位

每次调用都显式定位本次页面，不假设上一次的当前页面或 JavaScript 变量会保留。使用 `await figma.setCurrentPageAsync(page)`；同步赋值 `figma.currentPage = page` 不可用。加载页面是查询其内容的前提，不能读取未加载的 `children` 后断言它为空。

优先复用实际 `pageId`、`nodeId`。页面名称可帮助初次发现，但同名必须区分；节点 ID 失效、移入实例或结构调整时，读取稳定父级再定位。不能在找不到页面时默认写到第一张页面。

**教学只读代码**：输入为已知文件；输出页面真实 ID 和名称。仅列页面，不遍历所有内容。

```js
return {
  editorType: figma.editorType,
  pages: figma.root.children.map(page => ({ id: page.id, name: page.name }))
};
```

**教学定位代码**：`targetPageId` 与 `targetNodeId` 必须由执行者使用真实回执作为字符串值置于代码前部。这里是接续片段，不含可用的伪节点 ID。

```js
const page = figma.root.children.find(item => item.id === targetPageId);
if (!page) throw new Error('目标页面未找到，需要重新定位');
await figma.setCurrentPageAsync(page);
const node = await figma.getNodeByIdAsync(targetNodeId);
if (!node) throw new Error('目标节点未找到，需要核对当前结构');
let owner = node;
while (owner && owner.type !== 'PAGE') owner = owner.parent;
if (!owner || owner.id !== page.id) throw new Error('节点不属于约定页面');
return { pageId: page.id, nodeId: node.id, nodeType: node.type, name: node.name };
```

读取时不为了方便修改选区。写入时还要确认节点类型、父子关系和当前属性，不能仅凭显示名覆盖对象。

## 3. 文本与字体

创建或修改文字前加载实际字体，字体家族和样式必须确实可用。`Inter` 的常见样式名为 `Regular`、`Semi Bold`、`Extra Bold`；不写 `SemiBold` 或 `ExtraBold`。这些拼写不是字体安装保证。必要时用 `await figma.listAvailableFontsAsync()` 查实际列表，遵循文件既有字体和用户允许的替代。

- 修改现有文本时，`fontName` 可能为 `figma.mixed`；读取实际文本范围所用字体，例如 `getRangeAllFontNames(0, text.characters.length)`，去重后逐个 `await figma.loadFontAsync(font)`。
- 空文本没有字符范围可供推断；读取其明确的 `fontName`，混合或缺失时根据已有样式或实际字体列表确定，不凭空造字体。
- 替换全部文字且需要保留富文本时，核对各范围样式；不要无意把多种字号、字体或绑定抹平。只需改一个范围时使用适用的范围 API。
- 加载完成后再设 `fontName`、`characters`、字号、行高等。对文本样式赋值也使用当前支持的异步 API 并等待完成。
- `lineHeight` 为 `{ unit: 'AUTO' }` 或带单位与数值的合法对象；`letterSpacing` 使用 `{ unit, value }`，不能随意传裸数字。精确枚举按类型局部查阅。
- 截断、换行、行高与容器尺寸一并考虑。保留文字可读与可编辑，不用把字号缩到不可读来掩盖布局错误。

字体加载失败时交付具体缺失家族/样式。已有授权允许替代时再使用选定字体；重要品牌或语言覆盖变化尚无选择时询问，不把字体失败变成静默替换。

## 4. 自动布局与尺寸顺序

先确认编辑器、目标节点类型及其父容器是否支持对应属性。固定尺寸、随内容扩展和填充父级各解决不同约束，不能把所有节点统一设为 `FILL` 或 `HUG`。

推荐顺序：

1. 定位或创建父容器，设置 `layoutMode`、间距、内边距、对齐与初始尺寸。
2. 创建子节点并设置必要内容与初始尺寸。
3. `parent.appendChild(child)` 后，再给合法子节点设置填充父级的尺寸模式。
4. 对可随内容扩展的自动布局容器或适用文本设置 `HUG`；不得将其套到任意形状。
5. 后续若调用 `resize()`，检查它是否把相关尺寸模式恢复为 `FIXED`，按需要重新设置模式。

不要让同一轴上的父级完全依赖子级内容、子级又完全依赖父级尺寸，形成不明确的尺寸关系。自动布局流中的位置由父级决定；绝对定位仅在设计确有叠加意图时使用。

新增顶层节点先检查已加载页面的占用区域，按用户位置或现有排版选择空位。避免将所有新对象放在原点覆盖已有内容。嵌套节点按父级布局放置，不机械移动到画布右侧。

`clipsContent`、文本自动调整、最小/最大尺寸、描边与阴影均可能影响实际视觉。修改后读取必要属性，涉及视觉结果时结合截图，不能只凭尺寸赋值认为布局正确。

## 5. 填充、描边、效果与变量绑定

颜色通道和透明度使用 0～1。来自 0～255 的色值需转换，不要转换已经规范化的值。`fills`、`strokes`、`effects` 等只读数组使用克隆、更新、整体赋值；混合值 `figma.mixed` 先按节点或范围处理，不直接当数组展开。

对既有图层保留未要求更改的填充、描边、效果和绑定。直接重设整个数组可能丢失图片、渐变、叠层或变量语义。

`figma.variables.setBoundVariableForPaint(paint, 'color', variable)` 返回新的 Paint，必须接收并放回 `fills` 或 `strokes`。节点字段、文本范围、组件属性与样式的绑定入口不同，不能统一给任意字段写 `boundVariables`。

**教学绑定片段**：输入 `node` 是已核对的目标，`colorVariable` 是当前文件已解析且类型为 `COLOR` 的真实变量；该片段会修改目标。先完成页面、归属和编辑器检查。

```js
if (!('fills' in node) || node.fills === figma.mixed) {
  throw new Error('目标没有可统一处理的填充');
}
const paints = [...node.fills];
if (!paints[0] || paints[0].type !== 'SOLID') {
  throw new Error('首个填充不是本次约定的纯色填充');
}
paints[0] = figma.variables.setBoundVariableForPaint(
  { ...paints[0] }, 'color', colorVariable
);
node.fills = paints;
return {
  pageId: figma.currentPage.id,
  createdNodeIds: [],
  mutatedNodeIds: [node.id],
  variableIds: [colorVariable.id]
};
```

上例返回的 `variableIds` 只说明涉及该变量，不表示创建或拥有该变量。集合、模式、别名、作用域与绑定检查见 [design-system-patterns.md](design-system-patterns.md)。

## 6. 组件、样式和其他对象

- 复用组件先取得真实组件键，再 `await figma.importComponentByKeyAsync(key)`；生成实例并设置支持的属性。不要把节点 ID 当组件键，不无故 `detachInstance()`。
- 实例结构、嵌套实例和分离操作可能改变 ID。涉及这类修改后，更新回执并对账引用，不能继续用旧后代 ID 盲写。
- 样式查询与赋值采用当前支持的异步 API，例如 `getLocalTextStylesAsync()`、`setTextStyleIdAsync()`，并 `await` 返回的 Promise。
- 原生类型文件中的同步/旧重载可能不支持动态页面访问；优先适用的异步入口和未废弃重载。例如 `createVariable` 使用集合对象，不依赖已弃用的集合 ID 重载。
- 变量、集合与样式不是场景节点；不要对它们调用场景树遍历、位置或场景节点标签方法。

## 7. 查询类型与提交脚本前的源码检查

按确切符号检索 [plugin-api-standalone.d.ts](plugin-api-standalone.d.ts)，再读必要上下文：节点父接口、字段枚举、异步返回值及弃用说明。不要整份加载，不能把类型存在等同于 MCP 可执行。

提交前按本次动作检查：页面和目标真实、编辑器适用、没有禁止 API；所有异步已等待；字体、尺寸顺序与颜色合法；返回相关真实 ID 和必要状态；没有修改范围之外的人工内容。遇到能力矛盾，以当前执行契约限制为准，交付明确缺项，不试用禁用 API。

结果核对只执行任务已授权、当前工具支持的检查。文档或代码审阅本身不能证明脚本在远端运行成功，错误也不能证明所有改动均已回滚。
