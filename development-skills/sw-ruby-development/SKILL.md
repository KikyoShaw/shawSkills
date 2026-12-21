---
name: sw-ruby-development
description: >-
  当用户开发、审查、调试或优化 Ruby 代码时使用。覆盖 Enumerable、blocks/procs/lambdas、字符串、异常、类和模块、mixin、元编程、Rails 模式、
  Gem 开发、RSpec/Minitest、RuboCop、性能分析和遗留代码重构。先确认 Ruby 版本、Bundler/Gemfile、Rails 或其他框架、运行环境和测试工具，
  不绑定具体项目或平台，默认不自动安装 gem、运行应用、执行测试或修改文件。
---

# Ruby 开发

为 Ruby 项目提供语言习惯、工程实现、代码审查、调试、测试和性能分析指导。先确认 Ruby 版本、Gemfile/Gemfile.lock、Bundler、项目类型、框架、数据库、后台任务和部署环境；不把 Rails、RSpec 或某个 Ruby 版本当成所有项目的默认前提。

## 适用请求

```text
/sw-ruby-development 审查这段 Ruby 代码的 Enumerable、异常处理和资源生命周期。
/sw-ruby-development 分析这个 Rails controller 和 ActiveRecord 查询的正确性与性能，只读不运行。
/sw-ruby-development 设计一个 Ruby Gem 的模块、版本、测试和发布结构，先不创建文件。
/sw-ruby-development 分析这个 Ruby 后台任务的重试、幂等和并发问题。
```

## 先确认上下文

- Ruby 版本、实现（MRI/JRuby/TruffleRuby 等）和目标平台；
- Bundler、Gemfile/Gemfile.lock、Rake、Rails 或其他框架；
- 应用、Gem、CLI、脚本、后台任务或库的项目类型；
- 数据库、缓存、消息、HTTP 客户端、线程/进程和作业模型；
- 异常、重试、事务、资源所有权和测试约定；
- 用户需要设计、实现、代码审查、调试、测试还是性能分析。

缺少会改变方案的上下文时标明未知；不要假设支持最新 Ruby 语法、Rails 默认行为或某个部署平台。

## Ruby 语言实践

- 优先使用 `map`、`select`、`reject`、`group_by`、`sum` 等 Enumerable 方法，但检查懒执行、重复遍历和大集合内存；
- 用 block、lambda 和 Proc 表达真实的控制流与回调语义，注意参数检查、`return` 行为和闭包捕获；
- 使用字符串插值、`join`、heredoc 和合理的冻结字符串策略，检查编码和不必要的拼接分配；
- 使用 `&.`、`||=`、模式匹配和多重赋值时确认 nil、false、默认值和可读性语义；
- 用 `attr_reader`/`attr_writer`、module/mixin 和组合表达职责，避免无意义的深层继承或全局 monkey patch；
- 元编程和 DSL 只在能减少重复且保留可读、可调试边界时使用，检查方法查找、命名和线程安全。

## 异常、资源和数据

- 不捕获 `Exception` 作为通用错误；优先捕获具体异常或 `StandardError`，并在无法处理时重新抛出；
- 不用 inline rescue 隐藏错误，也不把异常当作正常控制流；
- 保留异常上下文和 backtrace，区分校验错误、超时、取消、依赖失败和程序错误；
- 检查文件、IO、数据库连接、事务、锁、订阅和后台任务的 ensure/释放路径；
- 检查字符串、路径、序列化、外部输入和动态 `send`/`eval` 的信任边界；
- 检查重试上限、退避、幂等、重复副作用和作业失败后的恢复。

## Rails 和 Web 工程

仅在项目确实使用 Rails 时应用：

- 遵循 MVC 和清晰的模型、服务、作业边界，不把业务逻辑全部塞进 controller 或 callback；
- 检查 ActiveRecord 的 N+1 查询、事务边界、批量操作、分页、锁和查询条件；
- 检查参数白名单、认证/授权、CSRF、输出编码、文件上传和敏感日志；
- 检查缓存、后台任务、作业重试、连接池、超时和外部服务失败；
- 版本敏感的 Rails/Ruby API 以 Gemfile.lock 和官方文档为准，不套用旧版本默认行为。

## Gem、测试和性能

### Gem 开发

- 明确公开 API、模块命名、版本策略、依赖范围和 Ruby 兼容性；
- 检查 `.gemspec`、Gemfile、lockfile、自动加载、打包文件和发布清单；
- 不把开发依赖和运行时依赖混用，不写入未确认的版本硬编码。

### 测试

根据项目实际工具选择 RSpec、Minitest 或其他框架：

- 覆盖正常、边界、异常、重试、事务、并发和资源清理路径；
- 让测试隔离外部服务，但保留关键集成测试；
- fixture/factory、mock、时间、随机数和全局状态需要清理；
- 不用固定覆盖率数字代替真实行为断言。

### 性能

- 先确认实际数据规模、频率和运行指标，再讨论优化；
- 检查 Enumerable 链、数据库查询、对象分配、字符串创建、缓存、GC 和序列化；
- 可用时使用 benchmark-ips、ruby-prof、stackprof、memory_profiler 或项目已有工具；
- 没有实际测量时不报告性能提升、内存下降或瓶颈已解决。

## 验证建议和边界

可按授权提出 Bundler、RuboCop、测试、Rails runner、benchmark 或 profiler 命令，但默认不安装 gem、不启动服务、不运行应用、不修改 Gemfile/Gemfile.lock、不提交或推送。验证计划写清 Ruby 版本、输入、命令、预期信号、失败路径和未覆盖条件。

## 分工

- `sw-ruby-development`：通用 Ruby/Rails/Gem、测试和性能指导；
- `sw-code-review`：跨语言的变更级代码审查；
- `sw-security-review`：跨语言安全风险和攻击路径；
- `sw-debugging`：已有日志、现象或调用栈后的根因定位；
- `sw-test-generation`：测试场景和测试代码；
- `sw-dependency-audit`：Gem 依赖、许可证和供应链审查。

这些技能不是硬依赖。项目的 Ruby 版本、Gem 依赖、框架、数据库和部署规则由项目材料和用户需求提供。