---
name: sw-fastapi-development
description: >-
  当用户开发、审查、调试或设计 FastAPI/Python API 后端时使用。覆盖异步模式、Pydantic、SQLAlchemy、认证授权、路由、错误处理、OpenAPI、
  数据库迁移、测试、日志、部署和服务可靠性。先确认 Python/FastAPI/依赖版本和现有项目结构，不自动创建项目、安装依赖、启动服务或修改数据。
---

# FastAPI 开发

为 FastAPI 后端提供从 API 设计到验证和生产检查的专项指导。它不是通用 Python 脚手架，也不假设项目一定使用 SQLAlchemy、JWT 或某个云平台。

## 适用请求

```text
/sw-fastapi-development 设计这个 FastAPI API 的路由、Pydantic 模型和错误响应。
/sw-fastapi-development 审查这个 FastAPI 服务的异步、数据库会话和认证边界，只读不运行。
/sw-fastapi-development 为这个 API 设计 pytest、HTTP client、数据库和集成测试计划。
```

## 先确认上下文

- Python、FastAPI、Starlette、Pydantic 和 Uvicorn 版本；
- API-only、微服务、后台任务或完整 Web 应用；
- 同步/异步数据库驱动、SQLAlchemy/SQLModel/其他 ORM、迁移工具；
- 认证（OAuth2/JWT/session/API key）、授权和租户边界；
- 配置、环境变量、日志、超时、重试、限流和部署环境；
- 现有路由、依赖注入、测试、OpenAPI 和错误处理约定。

## API 设计和实现

- 路由按版本、资源和功能边界组织；
- 使用 Pydantic request/response model 做运行时校验和序列化；
- 明确状态码、错误格式、分页、过滤、幂等和版本兼容；
- 依赖注入只承担清晰职责，避免作用域错误和跨请求状态；
- 不在 async endpoint 中执行未受控的阻塞调用；CPU 密集工作使用受控方案；
- 检查请求取消、超时、并发上限、后台任务和资源释放。

## 数据库与认证

仅在项目确实使用时应用：

- SQLAlchemy async/session 生命周期、连接池、事务、批量和 N+1；
- Alembic/Flyway 等迁移的前向/回滚边界；
- 密码哈希、token 生命周期、OAuth2/JWT、权限检查和对象级授权；
- CORS、CSRF、输入验证、敏感日志和错误信息脱敏；
- 不把身份认证存在当作授权完成，沿调用链检查资源归属。

## 测试和生产检查

根据项目已有工具选择 pytest、pytest-asyncio、httpx、Testcontainers、契约测试和数据库 fixture。覆盖正常、边界、错误、超时、取消、重试、并发、认证、授权和迁移路径。生产检查可包括健康检查、日志、指标、OpenAPI、环境配置和容器，但默认不运行或部署。

## 分工与边界

`sw-fastapi-development` 负责 FastAPI 专项；`sw-python-development` 负责 Python 语言与通用工程；`sw-python-scaffolding` 负责项目骨架；`sw-code-review` 负责变更审查；`sw-security-review` 负责安全；`sw-javascript-testing` 不负责 Python 测试。默认不安装依赖、创建文件、启动服务、修改数据库、发布或提交。