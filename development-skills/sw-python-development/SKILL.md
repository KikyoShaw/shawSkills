---
name: sw-python-development
description: >-
  当用户开发、审查、调试或优化 Python 代码时使用。覆盖现代 Python 语法、类型提示、dataclass、生成器、异常处理、asyncio、并发、
  Pydantic、项目结构、ruff、mypy/pyright、pytest、性能和生产实践。不绑定具体框架、平台或项目，默认不自动安装依赖、运行代码或修改文件。
---

# Python 开发

为 Python 项目提供语言、类型、异步、工程和生产实践指导。先确认 Python 版本、运行时、项目类型、依赖管理、测试工具和部署约束；不把 Python 3.12、uv、FastAPI 或某个框架当成默认前提。

## 适用请求

```text
/sw-python-development 审查这段 Python 代码的类型、异常和资源管理。
/sw-python-development 分析这个 asyncio 流程的取消、并发和错误传播，只读不运行。
/sw-python-development 把这段旧 Python 代码改成现代写法，先说明兼容性和行为变化。
/sw-python-development 设计一个生产级 Python 服务的模块边界和工具链，先不创建文件。
```

## 先确认上下文

- Python 版本和实现；
- 应用、脚本、CLI、类库、服务、数据处理或机器学习项目类型；
- `pyproject.toml`、requirements/lockfile、uv/Poetry/pipenv/其他依赖管理；
- 同步/异步、线程/进程、数据库、网络和后台任务模型；
- 类型检查、lint、测试、部署和性能目标。

缺少会改变方案的上下文时标明未知，不强制升级 Python、切换依赖管理器或引入新框架。

## 核心实践

### 语言、数据和类型

- 使用列表/字典推导、生成器、`itertools` 和标准库表达数据处理；大数据量时检查中间列表和内存；
- 避免可变默认参数、隐式全局状态、宽泛 `except`、隐藏副作用和无意义的元编程；
- 用 dataclass、TypedDict、Protocol、泛型和清晰的返回类型表达契约；公共边界优先有类型；
- 区分 `None`、空值、异常和合法的空结果；外部输入需要运行时校验，类型提示不能替代校验；
- 资源使用 context manager/async context manager，确保异常、取消和早退路径释放文件、连接、锁和任务。

### 异步与并发

- I/O 密集任务才使用 asyncio；CPU 密集任务考虑进程或受控线程池；不要为了“现代”强行异步化；
- 检查 task 的创建、等待、取消、异常传播和退出清理；不创建无主后台任务；
- 处理超时、重试、退避、幂等、并发上限和 backpressure；
- 不在事件循环里执行长时间阻塞工作；同步库要放到合适边界；
- 线程/进程共享状态要明确所有权、锁和关闭顺序。

### 工程质量

- 先沿用项目已有 ruff、Black、mypy、pyright、pytest 或其他配置；
- 测试正常、边界、异常、取消、重试、资源清理和集成路径；
- 日志保留必要上下文，但不记录密钥、Token、密码或完整敏感输入；
- 依赖和供应链问题交给 `sw-dependency-audit`；代码变更审查交给 `sw-code-review`；测试实现交给 `sw-test-generation`。

## 性能与验证

先确认数据规模、频率和目标，再使用 cProfile、py-spy、memory_profiler、tracemalloc、pytest-benchmark 或项目已有工具。没有实测，不报告耗时、内存或吞吐改善。默认不运行 Python、测试、lint、构建、安装包或启动服务。

## 分工与交付

`sw-python-development` 负责通用 Python 语言和工程实践；`sw-python-scaffolding` 负责项目骨架；`sw-python-packaging` 负责包构建和发布；`sw-fastapi-development` 负责 FastAPI 专项；`sw-python-performance` 负责 Python 热点和内存分析。交付说明假设、源码依据、未验证项和执行边界。
