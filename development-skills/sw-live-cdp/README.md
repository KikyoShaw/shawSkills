# 实时页面 CDP 调试

连接已经打开并启用远程调试的 Chrome 或兼容 Chromium 页面，读取当前页面状态并执行明确授权的页面级操作。

## 需要什么

- Node.js 22 或更高版本。
- 已运行的 Chrome、Chromium、Edge、Brave 或 Vivaldi。
- 浏览器已开启远程调试，并能找到 `DevToolsActivePort`。
- 如果端口文件不在自动发现的位置，设置 `CDP_PORT_FILE` 为完整路径；必要时用 `CDP_HOST` 指定连接主机。

本技能不自动启动浏览器、创建用户配置、登录、安装扩展或安装 npm 依赖。Chrome 第一次允许 CDP 访问某个 tab 时，可能显示“Allow debugging”提示。

## 安装与调用

复制整个 `sw-live-cdp/` 目录到 Claude Code 支持的用户级技能目录，例如 Windows 的 `%USERPROFILE%\\.claude\\skills\\`。保留 `scripts/cdp.mjs` 和 `LICENSE`。

```text
/sw-live-cdp 列出当前可连接的浏览器页面，先不要操作页面。
/sw-live-cdp 查看指定页面的 DOM 和截图，目标标签由我指定。
/sw-live-cdp 读取这个页面的状态并点击指定按钮，先说明可能的页面副作用。
```

直接调用脚本时，将 `<skill-root>` 替换为实际技能目录：

```text
node "<skill-root>/scripts/cdp.mjs" list
node "<skill-root>/scripts/cdp.mjs" snap <target>
node "<skill-root>/scripts/cdp.mjs" shot <target>
```

先运行 `list`，再复制输出中的唯一 `targetId` 前缀。脚本拒绝有歧义的前缀，不能只凭页面标题或默认端口选择目标。

## 命令参考

| 命令 | 作用 |
|---|---|
| `list` | 列出可连接的页面和目标前缀 |
| `snap <target>` | 输出紧凑的可访问性树 |
| `shot <target> [file]` | 截取当前视口，默认保存到运行目录 |
| `html <target> [selector]` | 读取完整 HTML 或指定元素 HTML |
| `eval <target> <expression>` | 在页面上下文执行 JavaScript，并等待 Promise |
| `nav <target> <url>` | 导航到 HTTP/HTTPS 地址并等待加载 |
| `net <target>` | 读取 Performance Resource Timing |
| `click <target> <selector>` | 按 CSS 选择器点击元素 |
| `clickxy <target> <x> <y>` | 按 CSS 像素坐标点击 |
| `type <target> <text>` | 向当前焦点输入文字 |
| `loadall <target> <selector> [ms]` | 重复点击加载更多，直到元素消失或达到上限 |
| `evalraw <target> <method> [json]` | 发送原始 CDP 方法 |
| `open [url]` | 创建新的浏览器标签 |
| `stop [target]` | 停止一个或全部后台 tab 会话 |

`eval`、`evalraw`、`nav`、点击、输入和 `open` 都可能改变真实页面状态。对已登录页面使用时，输出可能包含业务数据、内部地址或敏感信息。

## 当前能力边界

它通过 CDP 操作页面 target，不操作 F12 Developer Tools 窗口本身。可以执行与 F12 Console 类似的页面 JavaScript、读取 DOM、截图和调用 CDP，但有以下边界：

- 不补回 attach 之前已经产生的 Console 历史。
- 当前没有持续的 Console 事件监听命令。
- `net` 只读取资源计时，不是完整 Network 面板；没有请求状态码、请求/响应头、响应体、HAR、失败请求或 WebSocket 帧。
- 不提供测试断言、fixture、录制回放、批量重试和跨浏览器矩阵。
- 页面 JavaScript 不能直接访问 Electron 主进程、preload 私有上下文或业务 IPC 内部状态。
- 对 Electron `webview`、Worker、Service Worker 和跨上下文通信不作完整调试承诺。

如果需要组织测试场景、等待页面就绪并判断业务结果，配合 `sw-webapp-testing`。如果需要分析源码执行路径或控制台错误，配合 `sw-debugging`；Huya Electron/Vue 工程再配合 `huyapc-dev`。

## 失败和会话

常见失败包括远程调试未开启、`DevToolsActivePort` 找不到、目标前缀失效、页面已关闭、用户未允许调试和 CDP 方法失败。脚本不会自动重启浏览器、换账号、切换页面或重试有副作用的命令。

每个 tab 的后台会话闲置约 20 分钟后退出；目标关闭或 CDP 连接断开时也会清理会话。`stop` 只停止本技能创建的后台会话，不应把它理解为关闭浏览器或结束页面进程。

## 来源和许可

脚本来自 `pi-chrome-cdp` 的 `chrome-cdp` 实现，随包保留 [MIT 许可](LICENSE)。本目录不包含浏览器、Node.js 或其他外部依赖程序。

本 README 的命令均为使用示例，未在文档编写时连接浏览器或验证真实页面。