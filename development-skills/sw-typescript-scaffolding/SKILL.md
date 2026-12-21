---
name: sw-typescript-scaffolding
description: >-
  当用户需要新建、重构或规划生产级 TypeScript 项目结构和工具链时使用。支持 Next.js、React/Vite、Node.js API、类库和 CLI 等常见类型，
  先检查既有 package manager、锁文件、tsconfig、目录和脚本，再提出可维护的目录、模块边界、严格类型、构建、lint、测试和环境配置方案。
  不强制 pnpm、Next、Express、Vitest 或固定版本，不自动安装工具、初始化 Git、创建目录、运行脚手架或修改项目。
---

# TypeScript 项目脚手架

设计可维护的 TypeScript 项目结构和现代工具链。优先复用现有工程的 package manager、锁文件、构建系统、目录约定和测试框架；新项目才提供初始化方案。

## 适用请求

```text
/sw-typescript-scaffolding 为 Node.js API 设计 TypeScript 项目结构，先不创建文件。
/sw-typescript-scaffolding 规划一个 React/Vite TypeScript 项目的目录、构建和测试配置。
/sw-typescript-scaffolding 将这个 JS 项目逐步迁移为严格 TypeScript，保留现有工具链。
/sw-typescript-scaffolding 为可发布的 TypeScript 类库设计入口、导出、构建和测试结构。
```

## 先识别项目类型

根据用户需求和项目文件选择适合的骨架：

- Next.js：SSR/SSG、App Router、API route 或全栈页面；
- React/Vite 或其他前端 SPA；
- Node.js API、服务或微服务；
- 可复用类库/包；
- CLI、脚本和自动化工具。

先读取 `package.json`、lockfile、`tsconfig`、构建配置、测试配置、源码目录和现有脚本。确认 Node/runtime、模块系统（ESM/CommonJS）、发布目标、浏览器范围、包管理器和 CI 约定。无法确认时标明假设，不自动选择最新版本。

## 结构设计

根据实际项目选择，不强制所有目录：

- `src/` 与明确的入口；
- `app/`、`routes/`、`components/`、`services/`、`lib/`、`config/`、`types/` 和 `tests/` 等按职责拆分；
- 公共导出和内部模块边界；
- `tsconfig` 的 strict、module、moduleResolution、target、paths、声明文件和增量编译；
- 开发、构建、启动、lint、typecheck、test 和 package 脚本；
- `.env.example` 与配置校验，不把真实密钥写入仓库；
- lockfile、忽略文件、发布文件和 CI 所需配置。

结构应服务于依赖方向和测试边界，不为了看起来完整而创建空目录或重复层级。

## 类型和工具链

- 默认建议严格类型检查，但先评估既有代码迁移成本；
- 选择 ESLint、Prettier、Biome、Vitest、Jest、Testing Library、tsx 或其他工具时，以项目已有配置和目标为准；
- 选择 Vite、Next、Express、Fastify、React 或其他框架时，先确认用户需求和版本约束；
- 不在文档中硬编码过期版本，使用项目认可的版本范围或要求先查当前官方文档；
- 不自动安装 pnpm、Node、框架或全局工具。

## 新项目与既有项目

### 新项目

先输出候选目录、依赖角色、脚本、tsconfig、测试策略和环境配置，再等待用户确认或按明确授权创建。不要默认执行 `mkdir`、`git init`、包管理器初始化或脚手架命令。

### 既有项目

先做结构和配置盘点，保留现有 package manager、lockfile、入口、命令和部署约定。增量迁移 TypeScript 时按模块边界逐步处理，避免一次重写导致无法区分类型错误、工具链错误和业务回归。

## 验证建议

根据项目授权提出 `typecheck`、lint、unit/integration test、build、bundle 产物和最小运行场景。没有实际运行时不报告构建成功、类型通过、测试通过或依赖兼容。依赖和许可证审查可配合 `sw-dependency-audit`，测试实现可配合 `sw-javascript-testing` 和 `sw-test-generation`。

## 分工和执行边界

`sw-typescript-scaffolding` 负责项目结构、类型配置和工具链规划；`sw-javascript-development` 负责 JavaScript 语言与运行时；`sw-javascript-testing` 负责 JS/TS 测试；`sw-web-artifacts-builder` 负责网页产物；`sw-mcp-builder` 负责 MCP 工具。

默认只读方案设计；不自动安装包、修改全局环境、创建文件、初始化 Git、运行生成器、编译或提交。用户明确授权后才执行必要的项目操作，并保留用户无关改动。
