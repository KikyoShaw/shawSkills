---
name: sw-web-design-review
description: >-
  当用户要求审查 Web UI、可访问性、UX、响应式布局、交互状态、页面性能或网页最佳实践时使用。
  读取指定文件、目录或 glob，先获取 Vercel Web Interface Guidelines，再按规则输出带 file:line 位置的静态审查发现。
  适用于 HTML、Vue、JavaScript/TypeScript、CSS/SCSS 和 Electron renderer UI；不负责完整视觉设计、Playwright/CDP 运行验证、
  Electron 主进程、preload、IPC 或 WPF 诊断。规则获取失败时不凭记忆补审查结论，也不报告“通过”。
license: MIT
---

# Web UI 静态审查

审查 Web 界面代码是否符合 Web Interface Guidelines。它提供静态规则判断，不能替代真实页面操作、截图、控制台观察或业务验收。

## 适用请求

```text
/sw-web-design-review 审查这个 Vue 页面是否有无障碍、响应式和交互问题。
/sw-web-design-review 检查这组 renderer 组件是否符合 Web UI 最佳实践。
/sw-web-design-review 审查表单的键盘操作、焦点状态和错误提示。
```

适合审查：

- HTML、Vue SFC、JavaScript/TypeScript、CSS/SCSS；
- 可访问性、ARIA、语义化结构和键盘操作；
- 焦点状态、表单校验、错误反馈和交互状态；
- 响应式布局、文本换行、图片尺寸和加载方式；
- 动画、深色模式、触摸目标、导航状态和国际化显示；
- 页面级的静态性能风险，例如布局抖动、未预留媒体空间或不必要的重复工作。

范围外的任务交给对应技能：视觉方向和页面实现使用 `sw-frontend-design`；实际页面交互、截图、控制台和 `pageerror` 使用 `sw-webapp-testing`；已有浏览器页面取证使用 `sw-live-cdp`；Huya Electron/Vue 源码链使用 `huyapc-dev`。

## 输入与规则来源

用户需要提供文件、目录或 glob。未提供审查范围时，先询问要检查哪些文件。读取范围内的源码和必要的局部上下文，不自动扫描无关仓库。

每次审查前通过 WebFetch 获取最新规则：

```text
https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md
```

先记录规则来源和获取时间，再读取用户指定文件。上游规则若规定了输出字段、严重度或排序，优先遵守上游格式；没有规定时使用本技能的默认输出格式。

如果规则请求失败、响应为空、内容不完整或格式无法理解：

- 不凭记忆补齐规则；
- 不输出“没有问题”或“审查通过”；
- 交付范围已确认、规则获取失败原因和未执行的审查；
- 只有用户提供或明确允许使用本地规则文件时，才按本地文件审查，并标注其来源和时间。

## 审查方法

1. 明确文件范围、技术栈和页面角色；从项目中识别 Vue/HTML/React 等实际语法，不猜技术栈。
2. 获取并记录本次规则来源。
3. 读取目标文件，追踪模板结构、绑定、条件渲染、事件处理、ARIA 属性、路由状态和相关样式来源。
4. 对每个候选规则问题回到实际代码确认触发条件；不把通用规则直接套在不存在的元素或状态上。
5. 区分源码能确认的问题、依赖运行状态的条件项和本次未覆盖的内容。
6. 输出位置、规则类别、具体问题、影响和最小修正方向。

### Vue 与 Electron 范围

- Vue SFC 中分别检查 template、script 和 style 的实际关联；不要因为标签来自组件库就假设它已经满足可访问性。
- 检查 `v-if`、`v-for`、事件绑定、动态属性和状态切换对语义、焦点和错误反馈的影响。
- Electron 只审查 renderer 中用户能看到和操作的 Web UI。
- `main`、`preload`、IPC 和原生窗口代码只有在直接导致页面 UI 问题时作为上下文引用；本技能不审查其进程安全、协议或生命周期。
- 浏览器专属的 URL、meta、SEO 或 Web API 规则不自动套用到 Electron 页面；先确认该页面确实使用这些能力。

## 默认输出

先输出：

- 审查范围；
- 规则来源和获取时间；
- 技术栈/文件类型；
- 未覆盖的范围或依赖运行状态的条件。

发现使用以下格式：

```text
path/to/file.vue:42 — [可访问性] 具体问题；说明影响和最小修正方向。
```

每项都应包含：

- 可定位的文件和行号；
- 受支持的触发条件；
- 对用户或页面行为的影响；
- 最小处理方向。

不要输出没有位置和触发条件的泛化建议，不给未经测量的性能数字，不把静态规则审查写成运行验证。没有发现问题时使用范围限定的表述，例如“在本次读取的文件和已获取规则范围内未发现可确认项”，并列出未覆盖的运行时条件。

## 与运行验证配合

静态审查发现问题后，可以按用户授权继续：

1. 使用 `sw-webapp-testing` 复现交互，保存截图、console 和 `pageerror`；
2. 使用 `sw-live-cdp` 读取已有页面的 DOM 和运行状态；
3. 使用 `sw-debugging` 结合日志、源码和调用链分析根因；
4. 使用 `huyapc-dev` 定位 Huya Electron/Vue、H5Sdk、preload 或 IPC 上下游。

这些运行结果需要单独报告，不能由静态审查自动推断。

## 许可与来源

本技能依据 Vercel Labs 的 Web Interface Guidelines 入口整理，来源规则地址见上文；随包 [MIT 许可](LICENSE.txt) 适用于本技能文件。动态获取的规则内容按其来源项目的许可和使用条件处理。
