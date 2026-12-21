---
name: sw-javascript-testing
description: >-
  当用户为 JavaScript 或 TypeScript 应用设计、实现或审查测试时使用。覆盖 Jest、Vitest、Testing Library 和项目已有框架，
  处理单元、集成、组件和必要的端到端测试，以及异步等待、Promise rejection、mock/spy、fixture、fake timers、依赖隔离和清理。
  不绑定具体框架或项目，默认不自动运行测试、安装依赖或修改代码。
---

# JavaScript/TypeScript 测试

提供 JavaScript/TypeScript 测试工程实践。先读取 `package.json`、锁文件、测试配置和已有用例，再沿用项目现有框架，不为方便而替换测试栈。

## 适用请求

```text
/sw-javascript-testing 为这个 Vitest 模块补异步、异常和边界测试。
/sw-javascript-testing 审查这个 Jest 测试的 mock、计时器和清理是否可靠。
/sw-javascript-testing 为 Vue 组件设计 Testing Library 测试，不直接启动浏览器。
/sw-javascript-testing 分析这组 JS 测试为什么不稳定，检查等待、隔离和共享状态。
```

## 测试范围

- 单元测试：纯函数、类、状态转换、错误和边界；
- 集成测试：模块、文件、HTTP、数据库或外部依赖的接入边界；
- 组件测试：用户可见状态、交互、可访问名称、错误和加载状态；
- 必要的端到端测试：真实用户流程和跨模块结果；
- 测试基础设施：配置、环境、fixture、并行、清理和 CI 行为。

先确认测试单元、环境（Node/jsdom/浏览器）、异步模型、依赖替代方式、已有失败和用户要求。缺少必要上下文时列出缺口，不强行生成与项目不匹配的代码。

## 可靠测试原则

- 断言用户可观察结果、状态、错误、输出和副作用，不只断言内部函数被调用；
- 每个测试独立准备和清理，避免共享可变状态、全局 mock、顺序依赖和时间依赖；
- 异步测试明确等待 Promise、事件和 UI 状态，处理 rejection、超时和取消；
- mock 只隔离真正的外部边界，不要 mock 被测逻辑本身；
- fake timers、随机数、日期和网络响应要可控且在测试结束恢复；
- 覆盖正常、边界、失败、重试、空数据、并发和资源清理路径；
- 组件测试优先 Testing Library 的语义查询，不依赖脆弱的实现细节或 CSS 结构；
- 保留失败信息和最小复现，不把固定覆盖率数字当作测试质量证明。

## 测试框架与实现

根据项目实际配置选择 Jest、Vitest、Testing Library、Node test runner 或其他已有框架。先确认模块系统、转译、TypeScript、DOM 环境、setup 文件、测试脚本和路径别名。不要自动安装、升级或替换测试框架。

需要测试真实浏览器交互时交给 `sw-webapp-testing`；需要分析现有测试失败的源码根因时配合 `sw-debugging`；需要跨语言测试缺口和场景设计时配合 `sw-test-generation`。

## 交付和验证边界

输出应包含测试目标、场景、关键断言、依赖替代、清理策略和未覆盖项。只写代码时不报告测试通过；只有用户授权并实际运行后，才能报告测试结果。默认不运行测试、不启动浏览器、不安装包、不修改无关文件。

## 分工

`sw-javascript-testing` 负责 JS/TS 测试框架和实现；`sw-test-generation` 负责通用测试设计；`sw-webapp-testing` 负责真实页面行为；`sw-code-review` 负责测试代码变更审查；`sw-security-review` 负责安全测试风险。语言、框架和项目规则由实际工程提供。
