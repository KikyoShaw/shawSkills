---
name: sw-typescript-development
description: >-
  当用户开发、审查、调试或优化 TypeScript 项目时使用。覆盖严格类型、泛型、条件/映射/模板字面量类型、类型推断、工具类型、类型安全 API、
  装饰器、声明文件、模块系统、ESM/CommonJS、TSConfig、编译性能、JavaScript 迁移、monorepo 和现代工具链。
  不绑定具体框架、项目或包管理器，默认不自动安装依赖、运行命令或修改文件。
---

# TypeScript 开发

为 TypeScript 项目提供语言、类型系统、迁移和工程实践指导。先确认 TypeScript/Node 版本、运行时、模块系统、构建工具、测试框架、项目结构和严格程度；不把某个框架或工具链当成默认前提。

## 适用请求

```text
/sw-typescript-development 设计一个类型安全的 API 客户端，重点处理泛型和错误模型。
/sw-typescript-development 解决这个 TypeScript 条件类型和类型推断问题，先解释类型展开过程。
/sw-typescript-development 分析这个项目的 TSConfig、模块解析和类型检查性能，只读不运行。
/sw-typescript-development 规划从 JavaScript 逐步迁移到严格 TypeScript 的方案。
/sw-typescript-development 审查这个 monorepo 的类型边界、项目引用和包导出。
```

## 先确认上下文

- TypeScript 版本、Node/runtime 和目标浏览器；
- ESM/CommonJS、`module`、`moduleResolution`、bundler 和运行时加载方式；
- `tsconfig` 继承关系、strict 选项、path alias、project references 和生成声明；
- 前端、Node API、类库、CLI、monorepo 或其他项目类型；
- 现有 lint、formatter、测试、构建、发布和包管理器；
- 用户需要类型设计、实现、迁移、代码审查、构建诊断还是性能分析。

缺少会改变方案的上下文时标明未知；不要假设支持最新 TypeScript 语法、装饰器语义、Node loader 或 bundler 行为。

## 类型系统

### 严格类型和建模

- 根据项目迁移阶段选择 `strict`、`strictNullChecks`、`noUncheckedIndexedAccess`、`exactOptionalPropertyTypes` 等选项；
- 不用 `any`、非空断言 `!` 或宽泛类型掩盖未验证的边界；必要时用 `unknown` 后显式收窄；
- 用 discriminated union、品牌类型和明确的错误类型表达状态与领域约束；
- 用 `satisfies` 保留字面量推断并校验配置结构；
- 运行时校验与编译期类型分别负责，不能把 TypeScript 类型检查当成外部输入验证。

### 泛型和高级类型

- 泛型应表达真实复用关系，给关键参数和返回值设置合理约束；
- 条件类型用于分支映射，映射类型用于结构转换，模板字面量类型用于受约束的字符串协议；
- 合理使用 `keyof`、`typeof`、`infer`、索引访问、递归类型和内置 Utility Types；
- 类型复杂度达到影响可读性、编译时间或错误信息时，优先拆分类型、限制递归和简化约束；
- 不为了炫技把运行时逻辑搬成难以维护的类型级程序；
- 类型库/公共 API 要考虑声明文件、推断体验、错误信息、版本兼容和编译成本。

### 装饰器和声明文件

- 先确认项目使用的装饰器语义和编译配置，不混淆不同版本的 decorator 行为；
- 外部无类型依赖优先补准确的声明或类型适配，不用 `declare module` 将所有内容变成 `any`；
- 检查 `.d.ts` 的导出、模块解析、泛型约束和消费者体验；
- 公共包要核对 `types`/exports、ESM/CJS 入口、条件导出和声明生成。

## 模块、项目和 monorepo

- 先确认模块格式和运行时，检查 `import`/`require`、扩展名、条件导出、路径映射和实际运行解析是否一致；
- TypeScript `paths` 只影响编译期，不自动替代 Node 或 bundler 的运行时解析；
- monorepo 中优先使用已有 workspace、项目引用、增量构建和包边界；不通过全局 path alias 掩盖真实依赖；
- 包的 public exports 应明确，内部模块不能被无意暴露；
- 检查循环依赖、类型-only import、构建顺序、声明产物和不同包的 TypeScript 版本。

## JavaScript 迁移

- 先盘点项目入口、运行时、测试、构建和 `allowJs/checkJs` 状态；
- 采用增量迁移：边界类型、公共 API、数据模型和高风险模块优先；
- 逐步启用严格选项，区分真实业务类型问题、第三方声明问题和工具链问题；
- 不通过批量加 `any`、`@ts-ignore` 或非空断言制造假通过；临时豁免要有范围和清理计划；
- 迁移后检查运行时行为、模块解析、测试和构建产物。

## TSConfig 与编译性能

检查 `include/exclude`、项目引用、增量编译、`skipLibCheck`、类型库范围、路径映射和生成目录。遇到类型检查慢、实例化过深或声明难以命名时：

1. 先获取编译器实际诊断和项目规模证据；
2. 定位大型 union、递归条件类型、循环约束、宽泛 include 或重复类型库；
3. 优先拆分类型、限制递归、减少无关文件和合理使用 project references；
4. 说明 `skipLibCheck` 等选项可能隐藏的问题，不把它当作无条件修复；
5. 不用未运行的命令输出声称编译性能已经改善。

## 工具链、测试和验证

根据项目已有配置选择 ESLint、Prettier、Biome、tsc、Jest、Vitest、Testing Library、构建器、ts-morph 或其他工具。不要强制替换工具链、安装全局包或固定版本。

验证计划可包含 typecheck、lint、单元/集成测试、build、声明检查、模块运行测试和 monorepo 依赖图检查，但默认不执行。没有实际运行时不报告类型通过、构建成功、兼容性确认或性能提升。

## 分工

- `sw-typescript-development`：TypeScript 语言、类型系统、迁移、模块和工程性能；
- `sw-typescript-scaffolding`：新建/整理 TypeScript 项目骨架和工具链；
- `sw-javascript-development`：JavaScript 语言、浏览器/Node 运行时和异步行为；
- `sw-javascript-testing`：JavaScript/TypeScript 测试框架和测试实现；
- `sw-code-review`：跨语言的变更级代码审查；
- `sw-dependency-audit`：npm 依赖、许可证和供应链审查。

这些技能不是硬依赖。当前项目的运行时、框架、编译器、包管理器和业务规则由项目材料和用户需求提供。

## 执行边界

默认只读分析和方案设计；不自动安装依赖、运行 `tsc`/test/build、修改 tsconfig、迁移文件、初始化项目或提交代码。用户明确授权后，才按项目范围执行最小验证。