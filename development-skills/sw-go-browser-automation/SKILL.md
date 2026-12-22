---
name: sw-go-browser-automation
description: >-
  当用户使用 Go 编写浏览器自动化、动态网页测试、抓取、Chrome DevTools Protocol 或网络拦截时使用。
  合并 Playwright Go 与 go-rod 能力，覆盖浏览器/上下文/页面生命周期、选择器、等待、截图、输入、并发页面、CDP、请求拦截和资源清理。
  仅用于用户拥有或明确授权的页面和自动化；不提供 CAPTCHA 破解、登录绕过或反爬规避策略，默认不自动安装浏览器、运行脚本或修改外部状态。
---

# Go 浏览器自动化

使用 Playwright Go 或 go-rod/Chrome DevTools Protocol 进行稳健的页面测试和自动化。先确认目标是测试、抓取、调试还是授权的网络研究，再选择库和浏览器生命周期。

## 库选择

- **Playwright Go**：适合跨浏览器 API、页面测试、隔离上下文、等待和 locator；
- **go-rod**：适合直接使用 Chromium/CDP、页面池、协议事件、请求拦截和从 chromedp/Playwright 迁移；
- 两者都需要 Chromium/浏览器、Go 依赖和运行环境；不根据示例自动安装。

## 通用流程

1. 固定目标 URL、测试/抓取范围、账号/数据授权和是否允许页面写操作；
2. 只启动一个受控 Browser，按任务创建隔离 BrowserContext/Page；
3. 设置明确的导航、元素和动作超时；使用稳定的 role/text/CSS/data 属性选择器；
4. 等待可观察状态（DOM、网络、元素或业务信号），不靠无意义 sleep；
5. 每次点击、输入、导航、截图和网络拦截记录必要上下文；
6. defer/生命周期确保 Page、Context、Browser 和监听器关闭；
7. 交付截图、日志、页面状态、网络摘要和未验证项。

## Playwright Go

- 复用 Browser，按用户/任务使用独立 Context，不为每个动作启动 Browser；
- 使用 locator、明确等待和断言；检查异步页面的加载、错误、重试和超时；
- 测试动态 SPA 时保留 Console、PageError、截图和实际结果；
- 不使用索引脆弱选择器，不把打开页面成功写成业务通过。

## go-rod/CDP

- 使用 go-rod 连接 Chromium 或 CDP endpoint，明确 target、Browser/Page 生命周期；
- 可按授权读取 DOM、执行 JavaScript、截图、监听网络事件、拦截请求和控制页面；
- 网络拦截可能改变页面或业务状态，执行前要说明副作用；
- PagePool/并发抓取要限制并发、内存和连接数，处理页面失败和回收；
- CDP 只支持 Chromium 目标，不自动推断 Firefox/Safari 兼容性。

## 安全与授权边界

- 默认只读导航、读取和测试；表单提交、购买、删除、发帖、登录和数据修改必须明确授权；
- 不绕过 CAPTCHA、Cloudflare、Akamai、登录、付费墙或访问控制；不提供 stealth、指纹伪装、代理轮换或人类行为模拟来规避检测；
- 只处理用户拥有或明确授权的网站和数据；敏感 Cookie、Token、响应体和截图脱敏后交付；
- 不自动运行长时间浏览器、无限抓取或外发数据。

## 验证边界

默认不安装 Go 依赖、浏览器/驱动，不运行脚本、不启动服务。按授权可以设计 `go test`、Playwright/go-rod 集成测试、截图比对和网络监听验证；没有实际运行时不报告选择器、跨浏览器、稳定性或性能已验证。

## 分工

`sw-go-browser-automation` 负责 Go 实现；`sw-webapp-testing` 负责通用页面测试流程；`sw-live-cdp` 负责连接已有 Chromium 页面；`sw-go-development` 负责 Go 语言；`sw-security-review` 负责安全风险。
