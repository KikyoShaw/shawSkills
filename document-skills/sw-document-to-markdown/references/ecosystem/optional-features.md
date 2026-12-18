# 格式、可选 extras 与外部依赖

用于判断格式覆盖、缺依赖或设计最小环境时读取。以下是资料基线，不是对所有版本的依赖锁定；实际 extras 与精确依赖以已安装版本的包元数据为准。

## 能力范围

| 类别 | 资料涵盖的输入 | 注意 |
|---|---|---|
| 文档 | PDF、DOCX、PPTX、XLSX、XLS | 提取语义结构，不保证版式、宏或公式计算 |
| 网页/文本 | HTML、CSV、JSON、XML、纯文本、RSS、部分专用网页 | URL 抓取需网络；站点专用转换器可能随服务变化 |
| 媒体 | 图片 EXIF/可选模型图注、WAV/MP3 等音频转写 | 图注不是完整 OCR；音频后端未必离线 |
| 容器 | ZIP、EPUB、MSG、IPYNB | 解包需限制递归、文件数、体积与访问路径 |
| 增强 | DI、CU、视觉 OCR | 需要额外依赖与已授权的服务或本地模型 |

## Extras 键

| 键 | 场景 | 依赖方向，不作锁定 |
|---|---|---|
| `all` | 较广的内置可选功能 | 不代表捆绑 OCR 插件、模型与所有外部二进制 |
| `pdf` | PDF 文本提取 | PDF 解析库 |
| `docx` | Word | mammoth 等 |
| `pptx` | PowerPoint | python-pptx 等 |
| `xlsx` / `xls` | Excel 两类格式 | pandas/openpyxl/xlrd 等，依版本 |
| `outlook` | Outlook `.msg` | 邮件解析依赖 |
| `az-doc-intel` | Azure DI | 对应 Azure SDK |
| `az-content-understanding` | Azure CU | 对应 Azure SDK |
| `audio-transcription` | 音频转写 | 转写 SDK/编解码依赖，不保证包含本地 Whisper |
| `youtube-transcription` | YouTube 转写 | 远程字幕/转写依赖，不保证可下载任意视频 |

## 教学：依赖声明

以下仅用于用户授权安装或环境方案，维护本技能不会运行它们。

```bash
pip install 'markitdown[pdf,docx,pptx,xlsx]'
pip install 'markitdown[az-doc-intel]'
pip install 'markitdown[az-content-understanding]'
pip install markitdown-ocr openai
```

按任务选择一组，不全部默认安装。Azure OpenAI 客户端来自 `openai` 包的 `AzureOpenAI`，不要求另造 `azure-openai` 包依赖。媒体场景如需 `ffmpeg`、EXIF 工具、字体或模型权重，独立核实环境、许可及安装授权。

遇到 `MissingDependencyException`，先记录文件真实格式与实际缺失模块，再定位对应 extra；不是所有失败都可通过安装 `[all]` 解决。依赖不可获取时交付环境方案及未转换范围，保留原文件和既有产物。