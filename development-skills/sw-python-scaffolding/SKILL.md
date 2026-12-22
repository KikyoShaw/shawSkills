---
name: sw-python-scaffolding
description: >-
  当用户需要新建、重构或规划 Python 项目骨架和工具链时使用。根据需求区分服务、FastAPI、Django、类库、CLI、脚本或数据项目，
  设计 pyproject、src 布局、类型检查、lint、测试、环境配置和构建脚本。先检查现有项目，不固定 Python 版本、包管理器或依赖版本，
  默认只给方案，不自动创建目录、初始化 Git、安装工具或运行脚手架。
---

# Python 项目脚手架

设计可维护、可验证的 Python 项目结构。先识别新项目或既有项目，再根据实际约束给出最小结构；优先保留已有包管理器、锁文件、目录和命令。

## 适用请求

```text
/sw-python-scaffolding 为一个 Python CLI 设计生产级目录和 pyproject，先不创建文件。
/sw-python-scaffolding 规划 FastAPI 项目的 src 布局、配置、测试和迁移边界。
/sw-python-scaffolding 评估这个 Python 项目是否需要从脚本重构为可安装包。
```

## 项目类型

根据用户需求选择：

- API/微服务：FastAPI、Django、Flask 或项目已有框架；
- 类库：公共 API、类型、测试、构建和发布元数据；
- CLI：入口点、参数、配置、退出码和日志；
- 数据/任务：管道、批处理、调度、输入输出和可重试边界；
- 脚本：保持简单，只有明确复用价值时才增加包结构。

## 先盘点既有项目

读取 `pyproject.toml`、requirements、锁文件、`src/`、测试目录、CI 配置和已有命令。确认 Python 版本、包管理器（uv/Poetry/pipenv/pip/其他）、模块系统、发布目标和部署方式。不要因为源模板使用某个工具就替换当前项目工具链。

## 结构建议

按项目需要选择，不创建空目录：

- `src/<package>/`：可安装包和明确的导入边界；
- `app/`、`api/`、`services/`、`models/`、`schemas/`、`config/`：只在服务复杂度需要时拆分；
- `tests/`：单元、集成、契约和端到端测试按实际边界组织；
- `pyproject.toml`：项目元数据、依赖、脚本、ruff/pytest/类型检查配置；
- `.env.example`：只放变量名和示例占位符，不放真实凭据；
- lockfile、`.gitignore`、README 和 CI 文件按项目分发需求决定。

## 工具链原则

- 默认建议严格类型检查、ruff/等价 lint、pytest/项目现有测试，但先读取已有配置；
- 依赖版本使用项目约定或当前官方资料，不写死过时版本；
- 不自动执行 `uv init`、`git init`、创建虚拟环境、安装包或运行代码；
- 输出命令时说明命令作用、前置条件和需要用户授权的写入/运行行为；
- 新项目先给计划，用户明确批准后再创建文件；既有项目先做增量方案，避免整目录覆盖。

## 验证和分工

验证计划可包含 typecheck、lint、pytest、build、安装到隔离环境和最小启动检查，但默认不执行。`sw-python-development` 负责语言实践；`sw-python-packaging` 负责 wheel/sdist 和发布；`sw-fastapi-development` 负责 FastAPI；`sw-javascript-scaffolding`/`sw-typescript-scaffolding` 负责其他语言项目。交付说明未创建、未安装和未运行的步骤。