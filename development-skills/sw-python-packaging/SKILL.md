---
name: sw-python-packaging
description: >-
  当用户需要创建、组织、构建或发布 Python 包、CLI 或内部发行物时使用。覆盖 pyproject 元数据、src 布局、wheel/sdist、entry points、
  版本、依赖、许可证、类型声明、构建检查和 PyPI/私有仓库发布准备。不绑定 uv/Poetry/pip 或具体仓库，默认不构建、不上传、不修改版本或安装依赖。
---

# Python 打包与发布

帮助把 Python 项目整理成可安装、可测试、可发布的包。先确认包类型、支持的 Python 版本、包管理器、发布目标、版本策略、许可证和用户授权。

## 适用请求

```text
/sw-python-packaging 为这个 Python 库设计 pyproject 和 src 布局，先不构建。
/sw-python-packaging 检查这个包的 wheel、sdist、entry point 和类型声明配置。
/sw-python-packaging 准备发布到私有 Python registry，列出元数据、检查和回滚边界。
```

## 主要检查

- `pyproject.toml` 的 name、version、description、作者、许可证、README、requires-python、classifiers 和依赖；
- `src/<package>/`、包发现、`__init__`、公共导出和命名空间包；
- runtime/dev/optional dependencies 的区分、版本范围和锁文件；
- CLI `project.scripts`/entry points、模块入口、退出码和安装后行为；
- wheel/sdist 包含的文件、排除规则、类型声明（`py.typed`/`.pyi`）和构建元数据；
- 版本策略、变更日志、兼容性、依赖许可证和发布来源；
- PyPI/私有 registry、凭据、构建隔离、签名和上传前检查。

## 构建与发布流程

1. 读取现有项目配置和发布约定；
2. 设计最小修改和验证清单；
3. 使用项目已有构建工具生成 wheel/sdist（仅在明确授权后）；
4. 检查包内容、元数据、安装和导入；
5. 在隔离环境测试 CLI/库 API、依赖和版本；
6. 用户明确授权后上传到目标 registry，并记录版本、产物和结果。

不自动选择最新工具、不固定不存在的版本、不把示例包名直接写进项目。发布成功需要真实上传结果；未上传不报告已发布。

## 安全与许可

不把 Token、私有 registry 凭据或用户数据写入配置/报告。检查 sdist/wheel 是否意外包含密钥、源码外文件、构建缓存或敏感配置。许可证和依赖合规使用 `sw-dependency-audit`，代码审查使用 `sw-code-review`。

## 执行边界

默认只读分析和方案设计；不自动安装包、修改 pyproject/lockfile、改变版本、构建、上传、提交或推送。用户明确授权后才执行最小构建/安装/发布验证，并报告未执行项和失败结果。