# 抓取、索引与页面检查

按请求选择 URL/抓取、索引、渲染、性能或图片章节，不要求每次全部运行。

## 1. URL、响应与发现

- 检查正常页、重定向、404/410、5xx、软 404、循环与重定向链，记录最终 URL 与内容。状态 200 不保证正文是有效页面。
- 核对正式域名、HTTP/HTTPS、尾斜杠、大小写、参数和路径别名；先明确哪些代表同一内容，避免盲目统一造成路由回归。
- 页面链接用可解析的 href；按钮点击、客户端路由和站内搜索不自动提供可抓取路径。
- 大站孤儿页判断需要足够的 URL 与链接覆盖。只扫到少数页面时说明采样，不声明没有孤儿页。
- 测试环境的 noindex、认证或 robots 不应误入生产；反过来也不能为 SEO 移除私有环境访问控制。

## 2. 抓取与索引指令

robots.txt 按目标主机和 user-agent 核对规则路径、匹配、读取结果与当前引擎支持。不能将 robots 当鉴权，也不能仅靠 Disallow 可靠移除已知 URL 的索引。

robots meta 与 X-Robots-Tag 核对最终响应、文件类型和重定向链。依赖 noindex 移除页面时，必须考虑机器人能否抓取并看到指令；源码或浏览器缓存中存在指令不等于搜索引擎已处理。

核对正文的可见内容、状态和 canonical。Canonical 是信号，搜索引擎可能另选；相似页面是否合并应由真实内容和用途决定，不能把所有分页 canonical 到第一页而不检查信息损失。

搜索平台索引报告有范围、日期和延迟；没有报告只能检查条件，不能宣称所有页面已收录或已移除。

## 3. Sitemap

- 只列应发现且希望索引的规范 URL；排除错误页、受限页、明确 noindex 和不应索引的组合。
- 使用准确绝对 URL，核对编码、XML 转义、命名空间、HTTP 可访问性与站点归属。
- Sitemap 协议单文件上限为 50,000 个 URL 和未压缩 50 MB；超出时按协议拆分并用索引。这是协议限制，不是 SEO 优化目标。
- lastmod 反映实际有意义的内容修改，不能每次抓取都改成当天；sitemap 中声明不证明搜索引擎会采信。
- 核对站点地图索引、robots 声明与实际提交记录；生成、发布、提交、读取成功、索引成功是不同状态。

## 4. JavaScript 与渲染

比较初始响应与渲染 DOM 中的正文、title、canonical、索引指令和内链。记录浏览器、时间、脚本错误、网络与登录条件。

只有源码就评估实现意图，不声称观察到了机器人渲染。CSR/SSR/SSG 是实现模式，不是自动排名结论；发现内容晚到、依赖交互或路由返回统一占位页时，追踪实际触发与数据条件。

结构化数据与主要内容由脚本生成时，确认被放入最终页面且与可见内容一致。旧 noindex 的初始响应可能影响处理，不用渲染后删除标签就假定问题消失。

## 5. 性能、移动端与图片

Core Web Vitals 按当前官方定义核对。常用良好阈值为 LCP ≤2.5 秒、INP ≤200 毫秒、CLS ≤0.1，判断通常看现场数据第 75 百分位；报告必须注明数据时间窗、设备和 URL 或 origin 覆盖，不能用阈值保证排名。

Lighthouse 等实验室数据用于诊断受控运行；没有 INP 现场样本时不能用 TBT 或单次分数冒充 INP 通过。源数据不足、样本稀少和 origin 聚合必须说明。

核对移动版主要内容和链接、可用 viewport、字体、交互和加载；不因 viewport 标签存在就宣布移动体验正常。

图片检查尺寸/体积、width/height、响应式来源、格式、加载策略、真实用途与 alt。装饰图片可空 alt；有意义图片描述实际内容，不机械限制字符数或堆词。首屏关键图懒加载可能拖慢 LCP，先确认真实加载链。没有测量不报节省比例。

## 官方规则核对入口

- [Google robots.txt](https://developers.google.com/search/docs/crawling-indexing/robots/intro)
- [Google noindex](https://developers.google.com/search/docs/crawling-indexing/block-indexing)
- [Google canonical](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
- [Sitemap 协议](https://www.sitemaps.org/protocol.html)
- [Google JavaScript SEO](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics)
- [Core Web Vitals](https://web.dev/articles/vitals)

规则与资格敏感的结论优先查目标引擎当前文档；没有访问时明确未核实，不把链接列出视为验证通过。