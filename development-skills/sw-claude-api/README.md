# sw-claude-api

用于 Claude API、Anthropic 官方 SDK 与 Managed Agents 的开发和维护，按语言和任务读取对应资料。核心流程和阅读指引前置；部分长篇技术正文与代码保留英文，避免丢失接口细节。

## 功能

- **接口开发**：基础请求、流式输出、工具调用、结构化结果、文件与批处理。
- **版本维护**：模型、SDK、API 版本迁移，以及平台兼容性与错误处理。
- **代理应用**：工具循环、Managed Agents、凭据、环境、会话、事件及定时任务。
- **分析与优化**：缓存、token 计数、成本、延迟、提示词与运行框架审查、评测和迭代改进。

## 安装与调用

将整个 `sw-claude-api` 目录复制到 `~/.claude/skills/`；Windows 通常为 `%USERPROFILE%\.claude\skills\`。保留各语言目录、shared/ 和许可文件，不能只复制入口。

```text
/sw-claude-api 为现有 TypeScript 服务设计 Claude 流式接口，保留当前依赖和模型，先给方案。
/sw-claude-api 检查 Python 工具调用循环，关注停止原因和结果回传，不调用 API。
/sw-claude-api 分析提示词缓存为什么不命中，先根据源码给出结论。
/sw-claude-api prompt-audit
```

提供目标工程、平台、语言、版本与预期结果；已有信息与授权直接沿用。只编写或分析时不自动执行请求、安装、迁移或创建外部资源。

## 资料与环境

| 位置 | 用途 |
|---|---|
| [SKILL.md](SKILL.md) | 任务路由、子命令、实现和交付约定 |
| python/、typescript/、java/、go/、ruby/、csharp/、php/ | 对应语言的 API 与 SDK 用法；按实际存在的专题读取 |
| curl/ | 原始 HTTP 示例 |
| shared/ | 模型、迁移、平台、工具、缓存、优化、评测及 Managed Agents 专项资料 |
| [live-sources.md](shared/live-sources.md) | 官方 API 文档与 SDK 地址 |

模型、价格、API 版本和功能支持以资料的适用日期、目标依赖及官方现行文档为准。调用时使用对应平台的准确标识，不从其他语言推测 SDK 方法。

阅读和设计无需 API 凭据。实际请求需要语言环境、匹配的 SDK、可用模型及认证；评测、回放和探测脚本还会消耗额度或访问服务，应先核对参数与已有授权。缺少可选脚本、文档或运行条件时说明受阻范围，不将方案或内容检查说成实测通过。

## 许可

保留 [Apache 2.0 许可](LICENSE.txt) 与原版权声明。
