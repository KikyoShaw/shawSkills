# sw-api-doc-generator 使用说明

用于将 OpenAPI/Swagger 或已授权读取的源码整理成可追溯的 API 文档。先读 [SKILL.md](SKILL.md)，按语言选择一个发现参考；维护本技能不会触发真实 API 扫描或调用。

## 使用方法

给出契约或仓库、接口范围、输出位置和已有文档即可，例如“基于仓库中的 OpenAPI，为订单模块更新接口文档，保留现有人工说明”。缺少契约时走源码发现；有契约与源码时记录双向差异。其他框架可沿用发现方法，但应写明证据缺口，不宣称由专用扫描器支持。

中文与英文模板均可选。它们中的 Bearer、Tenant-Id、R<T>、400/401 等状态、时间与金额格式是教学约定，必须从目标项目重新确认；示例值与实际响应分开。

## 可选脚本契约

文件：[scripts/inventory_openapi.py](scripts/inventory_openapi.py)。原有测试保留于 [tests/test_inventory_openapi.py](tests/test_inventory_openapi.py)。脚本和测试仅在当前任务授权执行时运行；默认可通过 Read 阅读它们。

命令形式（其中路径相对于实际安装的技能目录，不要求切换到某个固定目录）：

```text
python <skill-dir>/scripts/inventory_openapi.py <spec> [--format markdown|json] [--output <file>] [--force]
```

- Python 3.9+；`.json` 输入仅用标准库，其他扩展名按 YAML 读取，需环境已有可选 `PyYAML`。缺依赖时保留输入，可转交现有 JSON 契约或手工盘点；不自动安装。
- `spec` 是本地 UTF-8 文件，顶层必须为对象且有非空 `openapi` 或 `swagger`。脚本不联网、不启动应用、不下载远程契约，也不证明规范版本有效。
- `--format` 默认 `markdown`。无 `--output` 时将正文写到 stdout；有输出时创建所需父目录、写 UTF-8 文件并输出 `WROTE ... endpoints=N`。已有输出需 `--force`，否则拒绝覆盖。
- JSON 输出是数组，每项字段为 `method`、`path`、`operationId`、`summary`、`tags`、`parameters`、`requestBody`、`responses`、`security`、`evidence`。`evidence` 为实际输入文件的绝对路径。
- Markdown 只展示 Method、Path、Operation、Parameters、Request body、Responses、Evidence 和端点数；tags/security 等信息仅在 JSON 中保留。路径排序，路径内部操作保持输入顺序。
- 路径级与操作级参数直接拼接为名称/位置/required 描述，没有按规范处理同名参数覆盖。参数 `$ref` 原样列出；不展开跨文件或本地引用、完整 schema、servers/basePath、security scheme、callback/webhook。
- `requestBody` 仅表示操作对象是否有非空 `requestBody`，不能解释为任何规范下“是否有请求体”：Swagger 2 的 body/formData 参数仍在 `parameters` 中。响应只列状态键；`security` 取操作值或顶层值，缺省 `[]` 也不能证明接口公开。
- 常规读取、JSON 解析、缺少 YAML 依赖和覆盖错误打印 `ERROR` 至 stderr，退出 2；成功退出 0。畸形 YAML、非预期的数据结构可能抛出未捕获异常。失败后先检查目标文件与错误，保留原资料；不能把残留文件视为成功结果。
- 该工具没有原子写入或语义完整性校验；输入不可信时先做资料检查。含 Markdown 特殊字符的字段可能需要人工转义。此清单只是编写接口文档的索引。

## 教学例子（虚构，未执行）

假定提供的 `openapi.json` 仅有 `GET /orders/{id}`，path 参数 `id` 必填，响应声明 200/404，而没有鉴权和响应模型资料。

```text
python <skill-dir>/scripts/inventory_openapi.py ./openapi.json --format json --output ./docs/api-inventory.json
```

预期清单包含一个操作及 200/404；这只是根据脚本源码推演。文档应写“已确认：契约中的路径、参数与状态；待确认：鉴权、响应字段、404 body”，不能填入模板的 Tenant-Id 或 R<T>。若之后源码发现 `/v2` 前缀，则记录契约路径与实现路径差异，并只更新受影响项。既有清单无需默认 `--force` 覆盖，可先写新路径对照。

## 交付与维护边界

交付文档/清单路径、来源版本、覆盖与跳过数、未知项和实际检查记录。读过测试不等于执行过测试；没有运行不填写通过结论。资源路径都位于包内，复制包后仍可按相同相对路径读取。许可见 [LICENSE.txt](LICENSE.txt)。