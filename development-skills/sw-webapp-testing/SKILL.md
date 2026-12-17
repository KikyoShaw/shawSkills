---
name: sw-webapp-testing
description: >-
  当用户需要用 Playwright 检查本地 Web 应用的交互、排查页面行为、采集浏览器截图或查看控制台日志时使用。
  依据目标页面、操作步骤和预期结果，先观察渲染后的 DOM，再定位元素、执行操作并核对实际状态。
  支持静态 HTML、已运行的应用，以及通过辅助脚本管理单个或多个开发服务。
  使用 Python Playwright，沿用已有服务与项目运行约定，交付脚本、必要截图或日志及有范围的结果。
  只要求编写测试方案、分析源码或维护本技能时不自动启动浏览器、服务或执行测试。
license: Apache-2.0
---

# Web 应用交互检查

使用 Python Playwright 观察真实页面，按明确场景执行交互并检查结果。截图和控制台日志用于提供证据，不能代替行为断言。

<!-- 已整理测试流程、运行约定与示例说明。 -->

## 快速开始

```text
/sw-webapp-testing 检查本地页面的搜索和分页，使用已经运行的服务，保留截图和控制台错误。
/sw-webapp-testing 为这个静态 HTML 编写交互检查脚本，先不执行。
/sw-webapp-testing 根据提供的操作步骤排查按钮点击后状态未更新的问题。
```

## 输入、环境与边界

从当前请求、会话和工程中确认：

- **目标**：本地 HTML 文件或页面 URL；需要启动服务时还需工程位置、启动命令和端口。
- **场景**：起始状态、操作步骤、预期结果，以及测试数据和登录条件。
- **交付**：脚本、截图、日志或问题报告，保存到用户或项目约定的位置。

复用已有信息与授权，只询问会改变测试目标或执行方式的缺项。实际运行需要可用的 Python、Playwright Python 包及对应 Chromium 浏览器；加载本技能不自动安装任何依赖。

明确要求在真实页面检查行为且项目允许时，按范围执行。只要求编写、只读分析或项目禁止自动运行时，交付方案或脚本并说明未执行；`--help` 也属于命令执行，应遵守相同约定。

复用已经运行的服务，不为检查重复启动实例，不终止其他任务的进程。登录、提交、删除、付款及对外发送等动作按本次任务范围处理；需要写入时使用已指定的数据和环境，不把随意点击当作只读观察。

## 选择入口

| 页面状态 | 处理方式 |
|---|---|
| 静态 HTML | 先读取文件理解结构，使用实际路径生成 `file://` URL；依赖脚本渲染的部分继续观察实际 DOM |
| 依赖服务的静态资源或动态应用 | 使用现有可访问 URL，确认路由与测试场景一致 |
| 服务已运行 | 直接打开页面，等待目标状态，再检查和操作 |
| 服务未运行且启动已获授权 | 核对项目启动方式，按需使用 scripts/with_server.py 管理本轮服务 |
| 缺少运行条件 | 交付可用脚本或检查方案，说明受阻步骤，不把源码推断当作页面观察 |

静态页面存在模块加载、跨域或接口依赖时，`file://` 可能无法呈现完整行为；需要 HTTP 服务则按项目已有方式处理，不能据此误判业务缺陷。

## 先观察，再操作

1. **在导航前绑定需要的监听**：记录控制台消息；排查脚本异常时可监听 `pageerror`。需要关注导航或网络错误时再添加相应观察。
2. **打开目标页面并等待可操作状态**：优先等待已知元素、加载提示消失或业务状态出现。页面适合时可用 `page.wait_for_load_state("networkidle")` 辅助等待，但网络空闲不保证业务初始化完成，持续请求也可能让它超时。
3. **观察渲染结果**：必要时截图、读取相关 DOM、枚举按钮或输入框。静态源码不能单独证明动态元素已存在。
4. **使用真实选择器**：优先 `get_by_role`、`get_by_label`、可识别文本或稳定的测试标识；需要时使用 CSS 或 ID。遇到多匹配先明确目标，不以随意选第一个掩盖歧义。
5. **执行场景并核对结果**：操作后等待并断言目标状态，例如结果列表、提示、URL 或按钮状态。避免只确认点击成功就宣称流程通过。
6. **保存必要证据并释放资源**：默认无头 Chromium；完成或失败后关闭本轮创建的浏览器与上下文。服务清理按实际进程归属处理。

使用有界等待与 Playwright 的自动等待、`expect` 断言。固定延时只能辅助观察，不能代替就绪条件；超时后保留现场并判断是前提未满足还是行为异常，不靠无限加长等待掩盖失败。

## 服务辅助脚本

`scripts/with_server.py` 支持重复传入 `--server` 和 `--port`，按顺序一一配对，并在 `--` 后执行自动化命令。`--timeout` 默认 30 秒，作用于每个服务的端口等待。先确认现有帮助或源码中的调用契约；已有命令执行授权时可用 `--help` 查看用法，普通调用无需每次全文加载脚本。

下面的路径和命令均为使用示例，需替换为目标工程实际值。`<skill-root>` 表示本技能安装目录，启动时的工作目录按目标工程设置；调用脚本不会自动切换到工程根目录。

单服务：

```text
python "<skill-root>/scripts/with_server.py" --server "npm run dev" --port 5173 -- python "checks/check_page.py"
```

多服务：

```text
python "<skill-root>/scripts/with_server.py" --server "npm run start:api" --port 3000 --server "npm run start:web" --port 5173 -- python "checks/check_page.py"
```

多服务示例假设这两个命令已由目标工程定义。服务命令由 shell 解释，应使用已确认的项目命令，不直接拼入页面内容或其他未核实输入；内部命令语法以实际运行环境为准。

该脚本依次启动各服务，确认端口可连接后执行自动化命令；自动化脚本只处理 Playwright 操作，不另行启动同一服务。使用时注意实际边界：

- **就绪判定只检查 localhost 的 TCP 端口**，不验证 HTTP、业务健康或进程身份；运行前确认端口未被其他服务占用，页面仍需等待业务就绪。
- **服务输出接入管道但不会被读取或保存**，大量输出可能阻塞服务。需要服务日志时使用项目已有的管理方式，不能声称本脚本已采集启动日志。
- **结束时只清理直接子进程**，不保证回收 shell 启动的全部后代。优先复用现有服务，需要严格管理进程树时采用项目已具备的方式。
- 自动化主命令继承终端输出并返回其退出码，不通过 shell 解释；不要将 shell 内建或复合表达式直接放到 `--` 后。Windows 中服务命令按实际 shell 语法编写，不能照搬 POSIX 续行符。

端口超时会停止进入自动化；自动化命令正常退出不代表实际业务检查通过，仍需查看断言与证据。

## 检查脚本示例

以下是教学示例，实际 URL、元素名称和预期结果应来自目标页面。依赖安装与浏览器启动不在本示例之外自动执行。

```python
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

output_dir = Path("artifacts") / "webapp-testing"
output_dir.mkdir(parents=True, exist_ok=True)
console_messages = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    try:
        page = browser.new_page()
        page.on("console", lambda msg: console_messages.append(
            f"[console:{msg.type}] {msg.text}"
        ))
        page.on("pageerror", lambda error: console_messages.append(
            f"[pageerror] {error}"
        ))
        try:
            page.goto("http://127.0.0.1:5173")
            expect(page.get_by_role("heading", name="商品列表")).to_be_visible()
            page.get_by_role("textbox", name="搜索商品").fill("陶杯")
            page.get_by_role("button", name="搜索", exact=True).click()
            expect(page.get_by_test_id("search-results")).to_contain_text("陶杯")
        finally:
            try:
                page.screenshot(path=str(output_dir / "page.png"), full_page=True)
            finally:
                (output_dir / "console.log").write_text(
                    "\n".join(console_messages), encoding="utf-8"
                )
    finally:
        browser.close()
```

示例输出相对自动化脚本的启动工作目录保存。正式使用时采用本轮约定的输出位置；已有证据需要保留时使用新的文件名或运行目录，避免覆盖上一次结果。日志和截图保留与当前问题有关的内容，不在回复中直接粘贴凭据或敏感页面数据。

## 按需读取示例

| 需要的能力 | 对应文件 |
|---|---|
| 发现页面按钮、链接和输入框 | [element_discovery.py](examples/element_discovery.py) |
| 用 `file://` 操作本地 HTML | [static_html_automation.py](examples/static_html_automation.py) |
| 导航前监听并采集控制台消息 | [console_logging.py](examples/console_logging.py) |

先阅读本次需要的示例，不执行未替换的页面地址或文件路径。这些脚本演示操作与采集，不包含完整的业务验收断言，作为回归检查时应补上实际预期。需要修改服务管理行为、核对故障或确认清理范围时再读辅助脚本源码。

## 失败、续接与交付

- **服务未就绪**：核对启动命令、端口、已有实例与错误输出，停止依赖该前提的场景；不要自动重装、切端口或结束不明进程。
- **页面不可达或登录受阻**：记录地址和失败阶段，说明未观察到的内容；不把错误页当作目标页继续检查。
- **定位或断言失败**：保留实际状态、必要截图与日志，区分选择器不适用、测试前提不足和真实行为异常；脚本报错本身不能独立证明产品缺陷。
- **再次进入**：核对页面、源码和测试条件是否变化，复用有效脚本与证据，只重跑受影响场景且遵循已有运行授权。
- **完成条件**：报告场景、实际操作、预期与观察结果、证据位置，以及失败或未执行项。截图、脚本生成、服务启动和功能检查通过分别说明，不扩大到未覆盖页面。

本技能面向浏览器 Web 页面，不将普通网页检查自动等同于 Electron 原生窗口或客户端全流程验证。需要其他能力时按实际工具条件处理。

## 许可

保留 [Apache 2.0 许可](LICENSE.txt) 与原版权声明。
