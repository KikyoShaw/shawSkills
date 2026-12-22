# 通用监控指标定义

本文件定义 `sw-performance-monitor` 的通用结果口径。它不包含任何产品、Electron、Chromium 或虎牙进程角色规则。

## 指标字段

| 字段 | 中文名称 | 单位 | 说明 |
|---|---|---:|---|
| `cpuPercent` | CPU 使用率 | `%` | 必须说明是根进程、进程树还是系统范围，以及是否按逻辑处理器归一化 |
| `activePrivateWorkingSetBytes` | 活动的专用工作集 | `bytes` | 目标范围内进程当前驻留的私有活动工作集；具体 API/计数器来源必须随结果返回 |
| `commitSizeBytes` | 提交大小 | `bytes` | 目标范围内进程的私有提交量；具体 API/计数器来源必须随结果返回 |
| `gpuUtilizationPercent` | GPU 利用率 | `%` | 必须说明进程范围、系统范围或其他采集范围，不能省略作用域 |
| `dedicatedGpuMemoryBytes` | 专用显存 | `bytes` | 必须说明是进程级、范围级还是系统级数据 |
| `sharedGpuMemoryBytes` | 共享显存 | `bytes` | 必须说明是进程级、范围级还是系统级数据 |
| `ioReadBytesPerSecond` | I/O 读取吞吐 | `bytes/s` | 进程或进程树累计读取字节数按实际采样间隔计算的速率，不等于物理磁盘唯一吞吐 |
| `ioWriteBytesPerSecond` | I/O 写入吞吐 | `bytes/s` | 进程或进程树累计写入字节数按实际采样间隔计算的速率，不等于物理磁盘唯一吞吐 |
| `ioReadOperationsPerSecond` | I/O 读取操作率 | `ops/s` | 进程或进程树累计读取操作数按实际采样间隔计算的速率 |
| `ioWriteOperationsPerSecond` | I/O 写入操作率 | `ops/s` | 进程或进程树累计写入操作数按实际采样间隔计算的速率 |

`activePrivateWorkingSetBytes` 和 `commitSizeBytes` 是两条独立指标。不能使用一个泛化的 `memoryBytes` 替代它们，也不能将 `WorkingSet64` 或 `PrivateMemorySize64` 未经验证地直接当作两个最终字段。采集器应固定实际 Windows API 或性能计数器，并在结果中返回 `source` 和 `sourceVersion`（若可获得）。

I/O 指标来自进程累计计数器的差值。第一条样本没有上一条基线时为 `null`，计数器重置、PID/创建时间变化、权限不足或采集失败时也不得改写为 0。读取、写入、操作次数必须分开记录；进程树聚合标记为 `aggregation: sum`，不称作物理磁盘吞吐。

## 作用域

每个指标必须带有 `scope`：

- `root`：只包含用户指定的根进程；
- `tree`：包含根进程及本次采集期间发现的动态子进程；
- `system`：系统范围数据；
- `process`：单个进程实例。

默认进程范围为 `tree`。进程树求和必须在结果中写明 `aggregation: sum`，并提醒共享内存可能被多个进程重复体现。进程树求和不等于软件唯一物理内存占用。

GPU 只有在采集器明确支持对应作用域时才输出该作用域的数据。系统 GPU 利用率不能标记为目标进程 GPU 利用率。

## 可用性状态

每个指标样本或指标序列应区分：

- `available`：采集成功；
- `zero`：采集成功且真实值为 0；
- `unsupported`：当前系统、硬件或采集器不提供该指标；
- `permission_denied`：指标存在但当前权限无法读取；
- `temporarily_unavailable`：本轮暂时没有值，后续可能恢复；
- `collection_error`：采集器发生错误；
- `missing`：本应采样但没有保存结果。

`null` 只能和 `availability` 一起使用，不能把 `null` 改写成 0，也不能把上一轮值复制为当前成功值。

报告统计时，`available` 和 `zero` 都属于有效样本；其他状态不参与平均值、最大值和首尾值计算，但必须保留在报告中。

## 进程身份

进程样本至少带有：

- `pid`；
- `creationTime`；
- `parentPid`（可获取时）；
- `processName`；
- `executablePath`（可获取时）；
- `sampleTimestamp`；
- `includedInScope`。

`pid + creationTime` 才能识别一次进程实例。PID 重用时必须生成新的进程实例，不能把两段数据拼成一条曲线。通用技能不为进程添加业务角色；需要产品专用角色时另行扩展。

## 样本元数据

每个监控运行和每条指标序列应记录：

- `runId`；
- `startedAt`、`endedAt`；
- `sampleIntervalSeconds`；
- `actualSampleTimestamp`；
- `scope`；
- `aggregation`；
- `unit`；
- `source`；
- `availability`；
- `errorCode` 和 `errorMessage`（适用时）。

如果采样间隔发生延迟、采集失败或写入丢失，结果应保留实际时间戳和缺失信息。报告中的平均值、最大值和首尾值只能基于 `available` 样本计算，并显示有效样本数。

## 曲线要求

默认至少生成以下独立曲线：

1. CPU 使用率；
2. 活动的专用工作集；
3. 提交大小；
4. GPU 利用率（可用时）；
5. 专用显存和共享显存（可用时）。

曲线必须包含时间轴、单位、图例、实际作用域和数据来源。报告可以描述指定时间段内的上升、下降、峰值和缺失，但不能仅凭这些趋势断言内存泄漏或确定根因。
