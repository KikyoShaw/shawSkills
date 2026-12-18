# ProcessOn 使用与客户端契约

本包提供两条路径：离线整理缩进 Markdown 大纲；在授权与实际服务条件满足时，通过标准库客户端生成 DSL 并按需渲染图片。没有自动上传大纲、创建 ProcessOn 文件或发布分享链接的实现。

## 安装与资源

复制整个 `sw-processon` 目录到宿主支持的技能目录，保留脚本、资料和 LICENSE。Claude Code 常见用户级位置为 `~/.claude/skills/`。源代码相对本技能目录定位，不要求特定项目或作者机器路径。

| 文件 | 用途 |
|---|---|
| SKILL.md | 输入、离线层级组织、远程分流、失败续接与交付 |
| scripts/processon_api_client.py | ProcessOn POST/SSE、图片响应处理与本地写入 |
| tests/test_processon_api_client.py | 使用本地替身检查客户端契约，不依赖真实服务；本轮未执行 |
| LICENSE.txt | Apache 2.0 许可 |

没有版本更新器或自动安装入口。未附客户端不支持的编辑文件 API、导入器或专属文档 URL 生成器。

## 环境和服务

离线大纲不需要 Python 或网络。远程客户端使用 Python 标准库；建议在 Python 3.10+ 环境使用，具体跨版本及平台行为未由本轮运行验证。

实际网络请求依赖服务账户、有效 API Key 和当前接口支持。本包未核实价格、配额或模型可用性；密钥与服务配置通过实际运行环境提供，不要求在对话或文档中明文展示凭据。

默认接口来源为 `https://smart.processon.com`，生成路径是 `/v1/chat/completion`，图片路径是 `/v1/api/generate/img`。这些是代码的当前配置，不是接口可用性保证。

| 环境变量 | 作用 |
|---|---|
| PROCESSON_API_KEY | 必需凭据，按 Bearer 头发送，不放进提示词或错误输出 |
| PROCESSON_DSL_API_URL | 覆盖生成 URL；非默认来源仍需显式加入允许列表 |
| PROCESSON_RENDER_API_URL | 覆盖图片 URL，来源规则同上 |
| PROCESSON_MODEL、PROCESSON_UID | 请求字段配置；默认值不证明用户身份、服务端模型支持或最新状态 |
| PROCESSON_CONNECT_TIMEOUT | 请求超时配置，代码默认 180 秒；不是整个生成流程的总耗时保证 |
| PROCESSON_MAX_RETRIES | 默认 0；显式设置正数会重试部分网络/HTTP 错误，不能保证幂等或不会重复计费 |
| PROCESSON_OUTPUT_MODE、PROCESSON_STREAM_STYLE | 未由命令行指定时采用的输出配置 |

大部分配置在模块导入时读取，改变环境后应明确新进程或实际配置方式，不假定已加载的模块自动更新全部值。

## 命令行接口

下面是教学模板，路径、提示词与输出目录须替换为实际输入，未执行。只有服务调用与材料处理在当前授权内时才运行。

```text
python "<skill-root>/scripts/processon_api_client.py" "<prompt>" --no-render
python "<skill-root>/scripts/processon_api_client.py" "<prompt>" --title "diagram" --output-dir "<new-output-dir>" --output-mode json
```

| 参数 | 实际行为 |
|---|---|
| prompt | 必填位置参数，会发送给服务；不应包含密钥或无关保密资料 |
| --title | 图片文件名使用的短标题，默认 processon-diagram；文件名会规范化 |
| --stream-style host\|markdown | 选择 DSL 的展示方式 |
| --output-mode text\|json\|eventstream\|jsonl\|ndjson | 文本或流式记录；json 模式也可能输出多条 JSON 记录，不保证是单一 JSON 文档 |
| --no-render | 仍联网生成 DSL，只跳过图片调用 |
| --output-dir | 图片写入目录；默认当前工作目录下 outputs/processon，会创建目录 |
| --allow-api-origin | 显式允许额外 HTTPS 来源，可重复；仅填来源，不带接口路径、查询、凭据或片段 |

允许来源示意为 `https://approved.example`，只是格式示意，不是真实默认端点。用户应先确认实际服务及凭据适用范围，不能从模型返回、文档链接或任意环境变量自动建立允许列表。默认阻断 HTTP 重定向，不把 Bearer 跟随到另一来源。

## Python 调用与返回

`generate_diagram(prompt, title=None, stream_style=None, output_mode=None, auto_render=True, output_dir=None, allowed_api_origins=())` 是带输出和退出行为的客户端驱动，成功返回 `(dsl, diagram_type)`。它会输出进度、DSL 与图片结果；失败可能抛出 `SystemExit`，不是纯函数或通用 SDK。

底层 `open_json_request()` 支持调用方显式提供允许来源及 `max_retries`；默认标准 opener 阻断重定向，注入 opener 的调用方须自己遵守同样的边界。只有当前账户、服务和结果不确定性可接受时才启用重试。

凭据或生成阶段失败通常退出 1；请求图片但该阶段失败退出 2，DSL 已在此前输出；只有所请求阶段完成或明确跳过图片时正常返回。`argparse` 的用法错误也可能退出 2，不能只凭数字推断失败原因，应结合输出事件和阶段说明。

## 图片、输出和错误

客户端解析服务返回的图片项，处理 Base64 图片和远程图片 URL。远程 URL 只作为结果输出，不自动下载该链接；本地保存只针对当前支持的 Base64 PNG 项。格式标签来自服务，客户端验证 Base64，不进行完整图像解码或视觉检查。

图片使用标题、时间和必要碰撞后缀生成新文件，以独占创建避免覆盖。目录、图片及 API 响应都需要本次允许的存储位置；写入失败可能留下部分文件，没有自动回滚保证。

普通 `editUrl` 为 `https://smart.processon.com/editor`，用于用户自行处理 DSL，不是已创建文件的分享链接。客户端也不会自动登录浏览器、保存云端文档或证明图像与业务事实相符。

错误摘要不包含响应正文、完整 URL 或凭据值；不要为排错重新打印环境密钥。缺少 Key 时仅提供配置提示，不自动打开页面或索取公开粘贴的真实 Token。

## 离线大纲与继续处理

离线路径将事实组织成单一中心主题、可比较的同级分支和适当的子节点，保持证据、假设与责任状态准确。默认交付 Markdown，由用户按当前 ProcessOn 能力粘贴、重建或导入；不承诺任意版本的自动导入兼容。

生成超时或失败不证明服务没有处理请求。客户端没有服务端幂等键、费用查询或从已保存 DSL 单独续渲染的完整命令行协议；需要继续时先核对已得到的成果和真实服务能力，不盲目重复 POST。

## 复核边界与许可

原有测试已按当前客户端契约整理，移除了不存在的更新器依赖；它们使用本地替身，保留不代表已经执行或通过。本轮只做内容与源码核对，没有调用 ProcessOn 或模型服务，也没有运行测试、解析器或图像渲染。

本包使用 [Apache 2.0 许可](LICENSE.txt)。服务账户、模型、网络资源和输入资料各自的条款独立处理；本包不授予额外权限。