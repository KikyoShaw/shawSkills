# PPTX 生成与编辑规则

<!-- 已整理接口约定、版式及检查要点。 -->

在新建、修改生成器、套用模板或处理图表前，读取当前任务涉及的章节。以下字段与约定应结合目标 pptxgenjs 版本核对，不从其他库的写法推测接口。命令和代码是使用说明，不构成额外运行授权。

<a id="creating-with-pptxgenjs--gotchas"></a>
## 生成器约定

| 项目 | 关键规则 |
|---|---|
| 画布 | 添加页面前设置 pres.layout。此组接口的 LAYOUT_16x9 为 10 × 5.625 英寸，LAYOUT_WIDE 约为 13.3 × 7.5 英寸；对象越界不会自动被裁回画布 |
| 实例 | 每个输出文件使用一个新的 pptxgen 实例，不复用已有实例生成另一份文件 |
| 十六进制颜色 | 使用六位值，如 FF0000；不加 #，不把透明度编码成八位色值 |
| 透明度 | 填充与图片用 transparency（0～100），阴影用 opacity（0～1）；不能交叉套用 |
| 配置对象 | 库可能原地将选项换算为 EMU，每次 add 调用创建新的 shadow／options 对象，不共享会被修改的对象 |
| 阴影 | offset 非负；向上投影用 angle: 270 配合正 offset，不用负偏移 |
| 字距 | 使用 charSpacing，letterSpacing 可能被静默忽略 |
| 列表 | 每项设置 bullet: true，不手写项目符号；数组除最后一项外设置 breakLine: true，用 paraSpaceAfter 控制段距 |
| 圆角 | rectRadius 用于 ROUNDED_RECTANGLE，不用于 RECTANGLE |
| 渐变 | 此组接口不提供原生渐变填充，按需使用渐变图片，不伪造配置字段 |
| 文本框 | 未使用 placeholder 的 addText 显式设置 isTextBox: true，保证无障碍语义；与其他元素对齐时考虑默认内边距，必要时 margin: 0 |
| 演讲备注 | 使用 slide.addNotes 的纯文本内容，每页一次，不把备注画到正文上 |
| 图标 | 可将 react-icons 输出 SVG，再用 sharp 栅格化为至少 256px 图片；addImage 的 base64 数据需保留 image/png;base64, 前缀 |
| 版式名称 | defineSlideMaster 实际创建的是 slideLayout，不是独立 slideMaster；对用户称为版式 |
| XML 转义 | 本包所述接口的 pres.company、版式 title 及匹配 masterName 对特殊字符需要格外处理，例如 & 对应 &amp;；其他字段可能由库转义，应按版本核对，避免重复转义 |

保留 `<p:presentation>` 子元素顺序，不因整理 XML 而移动 notesMasterIdLst 等节点。生成器输出的问题优先在生成器中修正，再重新生成，不反复补丁已打包文件来掩盖原因。

<a id="structured-decks"></a>
## 结构化演示文稿

用户没有要求一次性草稿时，优先以主题、版式、占位符与分节组织，方便统一调整和在 PowerPoint 继续编辑。

1. **主题先确定。** THEME 包含 name、headFontFace、bodyFontFace 和 colors。12 个颜色槽为 dk1、lt1、dk2、lt2、accent1～accent6、hlink、folHlink，均为六位 HEX。pres.theme 设置字体；本包的 applyTheme 辅助工具另写主题名称与颜色，不替换字体。
2. **颜色按主题引用。** 通常使用 pres.SchemeColor：text1／text2 对应 dk1／dk2，background1／background2 对应 lt1／lt2。只接受 HEX 的例外包括 valGridLine.color、catGridLine.color、shadow.color，以及单系列条形图的 invertedColors 或多个 chartColors；这些字段应从 THEME 取实际 HEX，且不会自动跟随后续换主题。
3. **按顺序建立分节。** 在该节第一页前 addSection，每次 addSlide 带 sectionTitle。缺失分节或表格自动续页的归属可能产生多余 Default-N，生成后检查。
4. **按页面框架定义版式。** 标题、章节分隔、纯标题、图表加说明、表格等可分别设版式，必要时设深浅变体。页脚、logo、页码放在版式，不逐页复制。文本区域以名称和位置、大小、字重、color 定义；图片、图表和表格占位符也需 color，避免文字或富文本变为固定黑色。
5. **按名称填充。** addSlide 使用 masterName、sectionTitle，文本按 placeholder 名填写，不重复塞位置、字号和颜色。占位符自身的设置优先，未设置的 italic、align、fontFace 等仍可能从传入选项生效；局部文字使用 runs。拼错 placeholder／masterName 可能静默变成左上角文本或空白版式，不能只检查脚本退出。
6. **媒体与表格补全几何参数。** title、body、chart 可按名填充；图片通常只继承占位符 x/y，还需 w/h。表格需 w，自动分页时还需 x、y、autoPageSlideStartY，版式底部 margin 应避开页脚；通过 slide.newAutoPagedSlides 填写续页标题并检查页序与分节。
7. **写出后应用主题。** 先完成 writeFile，再 await applyTheme。辅助工具针对 pptxgenjs 的 theme1.xml，不是任意模板的通用主题替换器。

调用形状，需放入实际生成脚本的异步流程：

```javascript
const { applyTheme } = require("<skill-root>/scripts/apply_theme.js");
await pres.writeFile({ fileName: "deck.pptx" });
await applyTheme("deck.pptx", THEME);
```

applyTheme 默认覆盖文件；需另存时使用第三个 outPath。name 与全部 12 个颜色槽必需，可使用嵌套 colors 或平铺结构，额外字段被忽略。它还会检查非法 srgbClr 和 dash，处理特定 crossesAt 问题并移除 ZIP 目录项；不能把它描述为只改文件显示名称。

## 原生图表

- PowerPoint 原生支持的图表使用 addChart，组合图用 `{type, data, options}` 数组，保持后续可编辑。趋势线、误差线等未直接暴露的原生能力，可用额外数据系列或按协议处理 OOXML；只有无原生形态的图，如特定桑基、网络、弦图，才考虑图片。
- 显式设置 showTitle、title、showValue、dataLabelPosition 和 chartColors；统一图表字体、轴标签与网格样式。可用 catAxisLabelColor、valAxisLabelColor、valGridLine、catGridLine 控制画面；单系列通常无需图例。
- 堆积条形／柱形图的标签位置使用 ctr、inEnd 或 inBase，不能使用 outEnd。
- 组合图使用 secondaryValAxis／secondaryCatAxis 时，chart options 同时提供 valAxes 和 catAxes，各两个条目。只有一组轴配置可能产生未声明的轴 ID，导致 PowerPoint 丢弃或修复图表。
- 图表数据、单位和计算依据来自确认材料，不用截图替代真实数据校验。文本提取对散点、气泡图可能只得到系列名，不是完整底层数据。

结构校验包含专门图表检查；LibreOffice 能渲染、python-pptx 能打开或 XSD 通过，均不能单独证明 PowerPoint 不会修复文件。

<a id="editing-existing-decks-and-templates"></a>
## 现有文件与模板

先根据文本及缩略图建立内容到页面／版式的映射，尽量变化内容组织，而不是所有页面都使用相同标题加项目符号。

1. 保留原文件，在副本或独立工作目录操作。完成新增、删除和重排后，再改各页正文；最终页序由 ppt/presentation.xml 的 p:sldIdLst 决定，不由 slideN.xml 文件名排序决定。
2. 包内增页使用 add_slide.py，不能只复制单个 XML。直接文件模式省略 -o 会覆盖输入，目录模式原地修改且不允许 -o。
3. 从 slide 复制时，工具会移除 notesSlide 引用，相关 chart、SmartArt／diagramData、OLE、嵌入包等仍可能共享。需要独立图表或备注时，显式处理部件及依赖，不能假定已深拷贝。
4. 从 slideLayout 创建页面时，只建立空页与布局关系，不自动把所有布局占位符复制为新页内容。
5. clean.py 会删除不在最终页序内的页及其他孤立资源，必须在页序确定后使用，并仅作用于工作副本。
6. 从展开的包根重建新 ZIP，不额外套一层目录，不向旧 ZIP 直接追加导致已删部件残留。避免写显式文件夹条目，同时保留全部真实部件、关系和内容类型。
7. 多文件合并或拆分要维护每份包的媒体、图表、嵌入数据、备注、主题、版式、关系与内容类型，处理 ID 与路径冲突。包内复制工具不能直接当作完整跨包合并器。

具体 XML 编辑：

- 使用 defusedxml.minidom 等保留必要命名空间的方式，不随意通过 ElementTree 重写前缀或将整包 XML pretty-print。
- 一条列表项对应一个 a:p，复制需要的段落属性保持段距；标题、章节名和行内标签的加粗放在 a:rPr 的 b 属性。
- 项目符号优先继承版式；覆盖时使用 a:buChar、a:buAutoNum 或 a:buNone，不在正文手写符号。
- a:t 的首尾空格需要 xml:space="preserve"。
- 模板有四组成员、实际只有三组时，移除多余成员的完整文字与视觉对象组，不只清空文字。
- 删除带动画的对象时处理相关 p:timing 及失效引用；移除整段 timing 也会影响该页其他动画，需按保留要求处理。

python-pptx 的 add_slide(layout) 不是复制整页；text_frame.text 会把段落压成单个未保留原样式的 run，需要保留格式时定向改 run.text；SVG／EMF 等图片不能假定可通过 add_picture 直接读取。复用模板图标或媒体时，优先采用已有资源的页面／版式并维护关系。

旧 .ppt 按授权先转换。POTX 正式输出保留模板类型与扩展名；需要转普通 PPTX 时明确执行转换，不能只重命名。thumbnail 只接受 .pptx，预览副本的处理不得覆盖原模板或冒充正式转换。

<a id="deck-content-and-flow"></a>
## 内容与节奏

每页围绕一个主要信息，按文稿目的组织，而不是堆积章节。常见结构为结论在前、摘要预告、分主题展开、总结与行动；短文稿可省略独立开场或结尾，长文稿按需要加分隔页。

面向现场讲述与会前阅读的文字密度不同。管理层现场汇报通常更少文字、更多信息型视觉；专业评审或独立阅读可保留必要细节。现场时间可先按每页约 1.5～2 分钟估算，再为讨论留时间，不把估算当作实际演讲时长。

<a id="design-ideas"></a>
## 视觉与排版

### 方向与颜色

依据主题选择主色、支持色与强调色，保持一个可辨认的视觉元素贯穿全稿。主色可占约 60%～70% 视觉权重，不让所有颜色争夺注意。可选择封面／结尾深色、内容浅色，或保持一致的深色主题；已有品牌与模板优先。

以下只供主题匹配时选择，不作为固定默认；值不带 #：

| 方向 | 主色 | 辅色 | 强调色 |
|---|---|---|---|
| 午夜商务 | 1E2761 | CADCFC | FFFFFF |
| 森林与苔绿 | 2C5F2D | 97BC62 | F5F5F5 |
| 珊瑚活力 | F96167 | F9E795 | 2F3C7E |
| 暖陶土 | B85042 | E7E8D1 | A7BEAE |
| 海洋 | 065A82 | 1C7293 | 21295C |
| 炭灰简洁 | 36454F | F2F2F2 | 212121 |
| 青绿 | 028090 | 00A896 | 02C39A |
| 浆果 | 6D2E46 | A26769 | ECE2D0 |
| 鼠尾草 | 84B59F | 69A297 | 50808E |
| 樱桃红 | 990011 | FCF6F5 | 2F3C7E |

没有指定背景时可采用白色或品牌色，不惯性套用蓝色、奶油或米色。保持对比度，图标也不能与背景混在一起。用留白、柔和底色或有意义的图形建立层级，不用标题下装饰线、页边色条或卡片单边条纹凑视觉。

### 页面组织

可采用双栏、图标与文字行、2×2／2×3 内容网格、半幅图片与说明、比较列或真实具有顺序的信息流程。图片、原生图表、图标、形状和重点数字需服务信息，不为装饰而伪造数据。

同类页面的标题位置、字号和对齐保持一致；跨图表的轴与标签风格一致，只有第二轴、重点系列或深色背景等具体原因才调整。正文和列表以左对齐为主，避免全篇居中或每页只有相同的标题和要点堆叠。

### 字体、尺寸与间距

字体由目标 PowerPoint 渲染，LibreOffice 缺字体时会替换，预览宽度不一定等于用户实际结果。Arial、Calibri、Cambria、Times New Roman、Courier New、Bookman Old Style、Century Schoolbook 可作为常见拉丁字体候选，但仍需核实际环境，中文字体另行确认。

Georgia、Trebuchet MS、Impact、Arial Black、Garamond、Consolas、Palatino Linotype 及部分 Calibri Light 替换结果可能影响宽度。用户指定时保留要求并给容器适当余量，约 10% 可作为起点；不要把预览中的适配当作所有客户端保证。Aptos 不能假定旧 Office 和预览环境均有适当替代。

新建文稿可采用以下尺寸，已有模板以保留其规格为先：

| 元素 | 常用字号 |
|---|---|
| 页标题 | 36～44pt，加粗 |
| 区块标题 | 20～24pt，加粗 |
| 正文 | 14～16pt |
| 说明文字 | 10～12pt |

边缘通常至少留 0.5 英寸，内容块之间约 0.3～0.5 英寸并保持一致。文本放不下时先删冗词、扩大容器或拆页，不把正文缩到 14pt、说明缩到 10pt 以下来硬塞。检查文字内部 margin，避免对齐线与实际字边不一致；页标题通常不以句号结尾。

<a id="qa-required"></a>
## 检查要点

完整交付前分别处理内容、文件和视觉；运行检查遵循已有授权。只完成草稿或生成脚本时，明确尚未达到完整文稿验收状态。

- **内容**：核页序、遗漏、错字、数据与来源，检查模板是否残留 XXX、lorem、ipsum、TODO、insert 等占位。命中后看上下文，不机械删除合法引用或真实内容。
- **结构**：新建文件做普通检查，模板派生文件带 --original。基线只过滤适用的 XSD／部分页级既有问题，不豁免关系、内容类型与图表检查。校验通过不证明所有 PowerPoint 修复问题都已覆盖。
- **视觉**：首次检查逐页观察实际渲染，不用缩略网格替代；重点看越界、截断、遮挡、页脚冲突、边距、列对齐、文字过度换行、数字与单位断开、低对比和占位残留。同类页面互相比较标题高度及图表标签。
- **迭代**：修正具体问题后重新由最新 PPTX 生成 PDF，再查看受影响页面，不用旧 PDF 生成的图片冒充修改结果。缺字体时说明预览局限，不反复缩字迎合不可靠替代字体。

<a id="converting-to-images"></a>
## 渲染与证据

使用入口中的 soffice／pdftoppm 流程，在独立目录保存本轮 PDF 和页面图像。页码文件名按总页数补零，保留实际绝对路径并读取图像。修复后重新转换源文件，再更新图片；确认输入、输出和修改版本一致。

缩略图用于选版式，全分辨率页面用于视觉检查，文本提取用于内容核对，schema 与专项检查用于结构。任意一项通过，都不能代替其他项。
