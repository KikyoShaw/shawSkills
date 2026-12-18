# 工具选型

仅在用户比较工具、要求双向互转或 MarkItDown 无法覆盖时读取。不根据品牌、文件名或未经测量的性能作优劣结论。

| 工具 | 适合的任务 | 应核实的边界 |
|---|---|---|
| MarkItDown | Office/网页等提取 Markdown、RAG 预处理 | OCR、复杂版式与外部后端需另配 |
| textract | 获取可用正文文本 | 格式依赖、系统工具与结构信息丢失 |
| unstructured | 元素级文档拆分、元数据和流水线 | 各格式策略、模型依赖与运行体积 |
| pandoc | 受支持格式之间的结构转换 | 不把它当任意 PDF 逆向还原或 OCR 工具 |
| docling | PDF 结构、表格与文档解析 | 安装版支持、模型和资源需求 |
| Azure Document Intelligence | 扫描/表格分析 | 云端传输、区域、页范围及实际价格 |
| Azure Content Understanding | 多模态分析器与字段提取 | 服务可用性、analyzer、外发范围和费用 |

先判断是否已有可选文字，再判断目标是纯文本、结构化 Markdown 还是原生文档编辑。需要扫描识字时比较已有可用 OCR，不默认购买云服务；需要可编辑 DOCX 或原生 Excel 修改时可按名选用 `sw-docx` / `sw-xlsx`。复杂 PDF 版式不因“先转 LaTeX 再 Pandoc”就能可靠还原。

本地 OCR 也需要模型、算力与维护成本，不能宣称免费或必然优于云端。公式/宏解释不是 Markdown 提取的同一任务。

## 教学例：RAG 接入选择

若已采用 LangChain 或 LlamaIndex，可用 `MarkItDown().convert_local(...)` 的 Markdown 构造该框架的 Document，再携带来源与页/段落标识。是否存在名为 `MarkItDownLoader` 的内置集成取决于实际版本，不能凭名字生成导入语句。示例不是已完成入库；入库、embedding 和向量服务各自需要当前任务授权。