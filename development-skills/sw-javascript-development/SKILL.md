---
name: sw-javascript-development
description: >-
  当用户开发、审查、调试或优化现代 JavaScript 时使用。覆盖作用域、闭包、this、原型、类型转换、ES6+、模块、Promise、async/await、
  事件循环、microtask、并行、取消、浏览器/Node.js API、兼容性、错误处理和性能。先识别运行时和工具链，
  不绑定具体框架、项目或平台，默认不自动运行代码、安装依赖或修改文件。
---

# JavaScript 开发

为浏览器和 Node.js 等 JavaScript 运行时提供语言与异步工程指导。先确认运行时、模块系统、目标环境、构建工具、兼容性和性能约束；不把浏览器、Node 或某个框架的行为当成所有环境都成立。

## 适用请求

```text
/sw-javascript-development 解释这段 JavaScript 的闭包、this 和事件循环行为。
/sw-javascript-development 审查这个异步流程的 Promise 竞态、取消和错误处理。
/sw-javascript-development 把旧式回调代码迁移到现代 ES 模块和 async/await。
/sw-javascript-development 分析这个 Node/浏览器模块的兼容性和性能风险，只读不运行。
```

## 先确认上下文

- 浏览器、Node.js、Deno、Bun 或其他运行时；
- ECMAScript 版本、模块系统、打包器和目标浏览器；
- 是否存在 TypeScript、测试框架或具体 UI 框架；
- 异步任务、取消、超时、错误传播和资源生命周期；
- 代码需要兼容旧环境、服务端、浏览器或 Electron 等哪类上下文。

缺少会改变方案的环境信息时标明未知，不默认添加 polyfill、转译配置或框架代码。

## 语言核心

- 检查作用域、闭包、提升、`this`、原型链和类型强制转换；
- 使用 `const`/`let`、解构、模板字符串、可选链、空值合并和 ES 模块时确认目标兼容性；
- 检查对象可变性、引用共享、浅拷贝/深拷贝和序列化；
- 公开接口优先表达清晰的数据形状，避免隐式的 `any` 风格约定；
- 区分语言问题、运行时 API 问题和框架行为。

## 异步和事件循环

- 理解 Promise、microtask、macrotask、事件循环和同步段；
- 不混用回调、Promise 和 async/await 而不处理错误边界；
- 检查并行任务、顺序任务、取消、超时、重试和资源上限；
- 检查旧任务是否能在上下文切换后写入新状态；
- 避免未处理 rejection、悬挂 Promise、竞态、重复请求和异步资源泄漏；
- Node/browser API 的错误、流、定时器、事件监听和关闭路径要有明确清理。

## 模块、兼容性和性能

- 先确定 ESM/CommonJS 边界、导出方式和循环依赖；
- 检查浏览器 API、Node API、polyfill、bundle tree-shaking 和目标环境；
- 性能分析要追踪实际频率、数据规模、分配、序列化和主线程工作；
- 不把声明式代码、async 或 Promise 包装自动当成异步线程或性能优化；
- 先测量或使用现有证据，再讨论微优化。

## 验证建议

按实际项目选择，不自动执行：lint、typecheck、单元/集成测试、浏览器测试、Node 运行、性能 profiling 或兼容性矩阵。验证计划应写清输入、运行时、预期结果、失败路径和未覆盖条件。没有运行时证据，不报告竞态已排除、兼容性已确认或性能已改善。

## 分工与边界

`sw-javascript-development` 负责 JavaScript 语言和运行时；`sw-typescript-scaffolding` 负责 TypeScript 项目骨架和工具链；`sw-javascript-testing` 负责 JS/TS 测试框架实践；`sw-webapp-testing` 负责真实页面交互；`sw-debugging` 负责已有现象和日志的根因定位。默认只读，不自动安装包、执行代码或修改项目。
