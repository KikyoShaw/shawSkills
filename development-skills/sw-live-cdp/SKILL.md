---
name: sw-live-cdp
description: >-
  当用户明确要求连接已经打开的 Chrome、Chromium、Edge、Brave、Vivaldi 或兼容 Chromium 的远程调试页面，
  查看实时 DOM、可访问性树、HTML、截图、资源计时，执行页面 JavaScript、点击、输入或导航时使用。
  通过 Chrome DevTools Protocol 直接附加现有 tab，不创建隔离浏览器。连接、求值、导航和输入都可能影响真实页面，
  需要用户明确指定目标和允许的动作；没有远程调试端口时只说明准备方式，不自动启动浏览器、登录或安装依赖。
  本技能不操作 DevTools 面板 UI，不读取 attach 前的 Console 历史，不提供完整 Network 事件流或测试断言。
---

# 实时页面 CDP 调试

连接已经打开并启用远程调试的 Chromium 页面，通过 CDP 读取当前页面状态和执行明确授权的页面操作。它负责底层连接与取证；测试场景、断言和回归判断交给 [sw-webapp-testing](../sw-webapp-testing/SKILL.md)，源码根因分析交给 [sw-debugging](../sw-debugging/SKILL.md)。

## 快速开始

```text
/sw-live-cdp 列出当前可连接的浏览器页面，先不要操作页面。
/sw-live-cdp 查看目标页面的 DOM 和截图，目标标签由我指定。
/sw-live-cdp 在指定页面执行这个 JavaScript，先确认会改变页面状态。
```

本技能通过随包的 `scripts/cdp.mjs` 调用。命令示例中的 `<skill-root>` 是本技能实际安装目录，不是固定的作者路径。

## 使用前提与授权

- 使用 Node.js 22 或更高版本，脚本使用 Node 内置 WebSocket，不需要 npm 安装依赖。
- Chrome 或兼容浏览器已经运行，并开启远程调试；脚本需要找到 `DevToolsActivePort`。
- 非标准端口文件可通过环境变量 `CDP_PORT_FILE` 指定完整路径；连接地址的主机可用 `CDP_HOST` 指定，默认是 `127.0.0.1`。
- `list` 只能列出已经暴露给 CDP 的页面；未启动远程调试时不自动重启浏览器、创建配置或切换登录账号。
- 先运行 `list`，再使用输出中的唯一 `targetId` 前缀。不要凭标题或默认端口猜目标页面。
- `eval`、`evalraw`、`nav`、`click`、`clickxy`、`type` 和 `open` 可能读取敏感数据、改变页面状态、提交业务动作或创建新标签；执行前需要用户明确指定目标和动作范围。

首次访问某个 tab 可能出现浏览器的“Allow debugging”提示。每个 tab 的后台会话闲置约 20 分钟后退出；目标关闭或连接断开时也会清理会话。

## 命令

```text
node "<skill-root>/scripts/cdp.mjs" list
node "<skill-root>/scripts/cdp.mjs" snap <target>
node "<skill-root>/scripts/cdp.mjs" shot <target> [file]
node "<skill-root>/scripts/cdp.mjs" html <target> [selector]
node "<skill-root>/scripts/cdp.mjs" eval <target> "expression"
node "<skill-root>/scripts/cdp.mjs" nav <target> https://example.com
node "<skill-root>/scripts/cdp.mjs" net <target>
node "<skill-root>/scripts/cdp.mjs" click <target> "button.submit"
node "<skill-root>/scripts/cdp.mjs" clickxy <target> <x> <y>
node "<skill-root>/scripts/cdp.mjs" type <target> "text"
node "<skill-root>/scripts/cdp.mjs" loadall <target> "button.load-more" [ms]
node "<skill-root>/scripts/cdp.mjs" evalraw <target> "DOM.getDocument" "{}"
node "<skill-root>/scripts/cdp.mjs" open [url]
node "<skill-root>/scripts/cdp.mjs" stop [target]
```

`target` 必须来自 `list` 输出的唯一 ID 前缀。前缀有歧义时脚本会拒绝执行，需要补充更多字符。

## 能力边界

- `snap` 使用 CDP 可访问性树；`html` 读取完整页面或指定 CSS 元素；`eval` 在当前页面上下文执行 JavaScript，并等待 Promise。
- `shot` 截取当前视口。截图像素可能受到 DPR 影响，脚本会输出 CSS 坐标换算提示；需要页面下方内容时先在页面内滚动。
- `net` 读取 `performance.getEntriesByType('resource')` 的资源 URL、发起类型、耗时和传输大小。它不是完整 Network 面板，不提供请求/响应头、响应体、状态码、失败请求、HAR 或 WebSocket 帧。
- 本技能不监听 `Runtime.consoleAPICalled`、`Runtime.exceptionThrown` 或 `Log.entryAdded`，不能读取 attach 之前已经产生的 Console 历史，也不把 `evalraw` 临时调用写成持续日志采集。
- `evalraw` 可以发送任意 CDP 方法，能力和副作用取决于目标协议；只发送用户明确需要且已理解影响的命令。
- 页面级 `Runtime.evaluate` 不能直接访问 Electron 主进程、preload 私有上下文或业务 IPC 内部状态。对 Electron `webview`、Worker 和 Service Worker 的目标发现与调试也不作完整承诺。

## 与其他技能配合

- 页面需要交互操作和证据后，再用 [sw-webapp-testing](../sw-webapp-testing/SKILL.md) 组织场景、等待条件和断言；不要把一次 CDP 命令成功当成业务功能通过。
- 需要解释控制台内容、页面状态和源码执行链时，用 [sw-debugging](../sw-debugging/SKILL.md)。
- 当前 Huya Electron/Vue 项目涉及 H5Sdk、renderer、preload、IPC 或主进程时，用 `huyapc-dev` 继续定位源码；CDP 只提供页面侧证据。

## 失败与交付

连接失败时区分远程调试未开启、端口文件找不到、目标前缀失效、用户未批准调试、页面已关闭和 CDP 命令失败。不要自动换浏览器、切换账号、重启页面或重试有副作用的命令。

交付时说明目标页面、实际执行的命令、页面状态、截图或输出位置、未观察到的内容和副作用。对包含账号、Cookie、Authorization、内部 URL 或页面业务数据的输出只保留必要且脱敏的片段，不整段外发。

## 许可

本技能中的 CDP 脚本沿用 `pi-chrome-cdp` 的实现并保留随包 [MIT 许可](LICENSE)。外部浏览器、Node.js 和页面内容按各自条件使用。 