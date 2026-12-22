---
name: sw-python-performance
description: >-
  当用户需要定位或优化 Python 代码的 CPU、延迟、内存、I/O、数据库或数据处理瓶颈时使用。覆盖 cProfile、py-spy、tracemalloc、memory_profiler、
  asyncio、线程/进程、缓存、SQL 查询、批处理和基准测试。先确认测量目标和运行条件，区分源码推演与实测结果，默认不自动运行 profiler、修改代码或启动服务。
---

# Python 性能优化

用证据定位 Python 性能和内存问题，再提出最小优化方向。先确认目标指标、输入规模、并发、运行版本、部署环境和可接受的行为变化；没有测量数据时不把直觉当瓶颈。

## 适用请求

```text
/sw-python-performance 分析这段 Python 代码的 CPU 热点和不必要分配，先给测量方案。
/sw-python-performance 调查 Python 服务的延迟和内存增长，区分源码线索与需要实测的结论。
/sw-python-performance 优化这个数据处理 pipeline，先比较批处理、生成器和并发边界。
```

## 分析流程

1. 固定场景、输入规模、并发、版本、硬件、指标和基线；
2. 区分 CPU、I/O、数据库、网络、锁等待、GC、分配和启动成本；
3. 先用 profiler/指标确认热点，再查看调用链、数据复制和所有权；
4. 检查算法复杂度、重复遍历、临时对象、序列化、缓存、SQL 查询和批量边界；
5. 对 asyncio、线程、进程或并行化检查调度开销、背压、资源上限、取消和错误；
6. 提出最小优化，保留正确性、内存释放、超时、重试和可维护性；
7. 设计同条件对比，报告变化、误差、未覆盖和回滚方案。

## 工具建议

根据项目和授权选择：

- CPU：cProfile、py-spy、line_profiler、采样 profiler；
- 内存：tracemalloc、memory_profiler、objgraph 或运行平台工具；
- 异步：事件循环诊断、任务/队列指标和阻塞检测；
- 数据库：EXPLAIN、查询日志、连接池和批量指标；
- 基准：pytest-benchmark、timeit 或项目已有 benchmark。

不自动安装 profiler，不凭一次峰值报告泄漏，不把 GC 后内存未回落直接当作泄漏，不把 async 包装当作线程并行。

## 输出与边界

交付测量方法、实际证据、热点、优化方案、复杂度/内存取舍、验证命令和回滚边界。源码没有运行时证据时明确写“待实测”。默认不运行服务、profiler、测试、构建或修改代码；用户明确授权后才执行最小测量。

与 `sw-performance-monitor` 分工：后者采集系统/进程指标，本 Skill 分析 Python 代码和运行时热点。`sw-code-review` 负责变更审查，`sw-debugging` 负责现象根因。