# PDF 表单填写

<!-- 已整理填写流程、坐标与工具契约。 -->

先识别字段，再准备值或坐标，完成检查后填写并观察实际输出。不要跳过字段发现直接猜 ID，也不要把截图位置未经转换交给填表器。本文中的命令仅在本轮运行授权内执行。

`<skill-root>` 为本技能目录；PDF、JSON 和图像路径均替换为实际位置，输出使用独立目录并保留输入文件。

## 一、识别表单类型

```text
python "<skill-root>/scripts/check_fillable_fields.py" "输入.pdf"
```

此工具根据 pypdf 的 get_fields() 判断并打印有无字段，两种结果均可正常退出 0，须读取输出，不能用退出码区分表单类型。检测出字段也需检查覆盖范围，不能认定每个可见填写区都有字段。

- **有可填写字段**：按第二部分读取真实字段和可用值。
- **没有可填写字段**：按第三部分分析结构，必要时再用图像定位。该流程绘制文本覆盖层，不会自动创建可交互的 AcroForm 字段。

## 二、填写已有字段

### 1. 提取字段并观察页面

```text
python "<skill-root>/scripts/extract_form_field_info.py" "输入.pdf" "field_info.json"
```

返回字段数组，保留实际字段名与类型：

| 字段 | 含义 |
|---|---|
| field_id | 填写时使用的实际 ID，不是可见标签 |
| page | 从 1 开始的页码 |
| type | text、checkbox、radio_group 或 choice |
| rect | 原生 PDF 矩形，顺序为 left、bottom、right、top，原点在左下 |
| checked_value／unchecked_value | 复选框勾选及取消时接受的精确值 |
| radio_options | 单选项的 value 与各自矩形 |
| choice_options | 下拉选项的 value 与展示 text |

按需将页面转成图像，逐项核对字段目的，不凭相似 ID 猜测：

```text
python "<skill-root>/scripts/convert_pdf_to_images.py" "输入.pdf" "已创建的页面目录"
```

转换器以 200 DPI 生成图像，再将长边限制在 1000 像素以内且不放大，命名为 page_1.png 等。目录应预先存在；max_dim 不是 CLI 参数，不能擅自添加对应选项。

AcroForm 的 rect 与图像、结构提取的坐标不同。普通未旋转、无额外裁剪差异的页面可按实际页面尺寸和图像尺寸缩放，并将纵轴翻转；有旋转或裁剪时先核对实际变换，不能只套比例。

### 2. 准备字段值

下列为格式示例，必须用已提取的真实 ID、页码与用户提供的值替换：

```json
[
  {
    "field_id": "last_name",
    "description": "姓氏",
    "page": 1,
    "value": "Li"
  },
  {
    "field_id": "Checkbox12",
    "description": "需要勾选的选项",
    "page": 1,
    "value": "/On"
  }
]
```

复选框的 /On 仅为示例，实际必须使用导出的 checked_value 或 unchecked_value；单选使用 radio_options 中的 value；choice 使用 value 而非展示 text，不能假定支持多选数组。没有提供 value 的项会跳过写入，但仍可能检查 ID 与页码。

### 3. 填写并检查结果

```text
python "<skill-root>/scripts/fill_fillable_fields.py" "输入.pdf" "field_values.json" "输出/已填写.pdf"
```

工具在写入前检查 ID、页码与枚举值，有校验错误时退出 1。文本值不具备完整的业务有效性和显示长度校验，成功写入也不证明内容和排版正确。

完成后重新读取字段，并将实际输出转为图像观察。核对单选、复选状态、中文字体、长文本和是否遗漏字段；没有观察到结果时注明未验证。

## 三、填写静态表单

### 1. 优先提取结构

```text
python "<skill-root>/scripts/extract_form_structure.py" "输入.pdf" "form_structure.json"
```

输出包含 pages、labels、lines、checkboxes 和 row_boundaries。pages 的尺寸键为 width、height，文字和框位置使用 x0、top、x1、bottom，**原点在左上，纵轴向下**。

该文件用于理解版面，不能直接作为填表输入。先识别相邻文字是否组成同一标签、同行和列关系、填写区边界及复选框。圆形选择框、复杂或浅色图形可能未被检测，需结合图像检查缺项。

有可靠结构时，文字填写区通常在标签右侧留适当间隔，其右边界由下一标签、列边界或表格确定；上下边界依据同行和行线。不得将这些估计规则当成所有表单的固定坐标。

### 2. 结构不足时用图像精确定位

扫描件或结构中没有有效标签时：

1. 转换所需页面，读取实际图像宽高，不采用聊天界面缩略图尺寸。
2. 初步定位标签、填写区和复选框。
3. 放大或裁剪每个填写区，必要时将相邻字段合并成同一裁剪。
4. 将裁剪内坐标加回裁剪起点，恢复到整页图像坐标。

例如 ImageMagick：

```text
magick "页面目录/page_1.png" -crop 300x80+50+120 +repage "裁剪目录/name.png"
```

裁剪始于 (50, 120)，框在裁剪内始于 (52, 18)，整图起点就是 (102, 138)。只有确认 convert 是 ImageMagick 工具时才采用其同名命令，不能误用 Windows 的其他 convert 程序；缺工具时使用已有图像能力或说明受阻。

### 3. 构造 fields.json

两种输入模式都使用 pages 与 form_fields，通过从 1 开始的 page_number 对应。

**结构模式：顶部原点的 PDF 点坐标。**

```json
{
  "pages": [
    {"page_number": 1, "pdf_width": 612, "pdf_height": 792}
  ],
  "form_fields": [
    {
      "page_number": 1,
      "description": "姓氏填写区",
      "field_label": "Last Name",
      "label_bounding_box": [43, 63, 87, 73],
      "entry_bounding_box": [92, 63, 260, 79],
      "entry_text": {"text": "Li", "font_size": 10}
    }
  ]
}
```

这里的框为 x0、top、x1、bottom，不能直接复制 AcroForm 的原生 rect。pdf_width 用于脚本选择 PDF 坐标模式；脚本实际使用输入 PDF 的页高翻转纵轴，不依靠所填的宽高数值缩放或校验。元数据仍应填写实际尺寸。

**视觉模式：顶部原点的整页图像像素坐标。**

```json
{
  "pages": [
    {"page_number": 1, "image_width": 773, "image_height": 1000}
  ],
  "form_fields": [
    {
      "page_number": 1,
      "description": "姓氏填写区",
      "field_label": "Last Name",
      "label_bounding_box": [54, 79, 110, 92],
      "entry_bounding_box": [116, 79, 328, 100],
      "entry_text": {"text": "Li", "font_size": 10}
    }
  ]
}
```

以上坐标均为教学示例，不表示真实表单位置。实际填入所查看整页图像的尺寸；脚本将横纵轴分别缩放到实际 PDF，再翻转纵轴。font_size 为输出 PDF 的字号，不因使用像素框就自动变成像素字号。

**结构与视觉混合定位：**优先保留已检测字段，对遗漏字段使用裁剪。图像框需转换成同一套顶部原点 PDF 坐标：x 乘实际 PDF 宽／图像宽，y 乘实际 PDF 高／图像高；随后整页统一采用 pdf_width、pdf_height。不要在同一页混放不同单位。

### 4. 填写前检查框位

```text
python "<skill-root>/scripts/check_bounding_boxes.py" "fields.json"
```

它检查同页标签框与输入框的交叠，以及输入框高度是否小于所填字号；接边不算交叠。**检查发现问题也可能退出 0，必须读取 SUCCESS／FAILURE 与具体报告。**

它不检查页面尺寸、坐标顺序、越界或文字宽度，也不证明字体能显示对应字符。图像坐标与 PDF 字号单位还需自行核对，不能把框高检查当作排版适配结论。

需要框位叠图时使用：

```text
python "<skill-root>/scripts/create_validation_image.py" 1 "图像坐标的检查副本.json" "页面目录/page_1.png" "检查目录/boxes.png"
```

该工具直接按像素画红色输入框与蓝色标签框，不自动转换 PDF 坐标，也不绘制将要填写的文字。PDF 坐标模式应先按实际图像尺寸生成用于检查的像素坐标副本，不能直接拿 PDF 点坐标画到图上。

### 5. 填写、渲染并核对

```text
python "<skill-root>/scripts/fill_pdf_form_with_annotations.py" "输入.pdf" "fields.json" "输出/已填写.pdf"
python "<skill-root>/scripts/convert_pdf_to_images.py" "输出/已填写.pdf" "已创建的结果图目录"
```

填表器按页面的尺寸键选择模式；空文字跳过。默认字体为 Arial、字号 14、黑色，脚本没有完整的字体嵌入和字符集检查，不能保证中文或其他字符能正确显示。需要相应字体支持时先明确可用实现，不宣称改个字体名称就已解决。

观察实际结果中的位置、换行与遮挡、复选标记、长文本和缺字。位置不准时分别检查结构坐标、整图尺寸或混合模式的单位转换；不要只不断加大框来掩盖坐标错误。

## 完成与边界

填写内容来自已确认材料，日期、身份、选择项与签名不自行编造。字段 JSON、框位叠图、静态填字、真实字段值和视觉结果是不同检查对象，分别说明完成情况。

缺依赖、材料不明或无运行授权时可交付映射方案与清楚标注的 JSON 草稿；没有实际填写或查看输出时不声称完成。保留原文件及用户修改，重新处理只更新受影响字段，不使用遗留的同名图片充当本轮证据。
