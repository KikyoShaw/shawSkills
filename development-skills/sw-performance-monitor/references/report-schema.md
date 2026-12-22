# 报告输入与输出约定

`generate_report.py` 是离线报告渲染器。它读取已经保存的监控运行目录，不访问进程、Windows 性能计数器、MCP 或网络。

## 输入目录

运行目录至少包含：

```text
run-dir/
├── samples.csv
├── config.json
└── summary.json
```

`status.json` 可选，用于补充最后一次运行状态。若采集器支持进程明细，还可以包含：

```text
├── process-samples.csv
└── process-instances.csv
```

## 总体样本字段

核心字段必须存在：

- `TimestampUtc`
- `ProcessCount`
- `CpuPercentWholeMachineNormalized`
- `ActivePrivateWorkingSetBytes`
- `CommitSizeBytes`

以下指标可选；缺失时报告必须标记为不可用，不能把缺失列解释为真实 0：

- `GpuEngineUtilizationSumPercent`
- `DedicatedGpuMemoryBytes`
- `SharedGpuMemoryBytes`
- `IoReadBytesPerSecond`
- `IoWriteBytesPerSecond`
- `IoReadOperationsPerSecond`
- `IoWriteOperationsPerSecond`

字段名必须保留采集器的原始含义。共享显存必须说明是进程级、进程树级还是系统级；进程树值通常是计数器聚合，不能表述成唯一物理显存占用。I/O 字段表示进程或进程树发起的 I/O，不等于物理磁盘设备吞吐。

## 进程明细字段

`process-instances.csv` 每个进程实例一行，至少包含：

- `Pid`
- `CreationTimeUtc`
- `ParentPid`（可获取时）
- `ProcessName`
- `ExecutablePath`（可获取时）
- `CommandLine`（可获取时）

`process-samples.csv` 每个进程实例、每个采样时间点一行，使用 `Pid + CreationTimeUtc` 识别实例，并包含总体样本中的指标字段。进程明细是可选增强；没有它时只能交付总体曲线，不能按进程拆分或按比例推断。

## 统计和对齐规则

- 报告按实际 `TimestampUtc` 排序；时间不能解析时失败退出。
- 最好使用采集器提供的 `SampleIndex` 作为同一采样点的主键；没有时使用规范化 UTC 时间戳。
- 分组/进程曲线必须先对齐到全体采样点，再以 `null` 保留缺失位置，不能按数组下标直接拼接，也不能插值或沿用上一值。
- `available` 和 `zero` 都是有效样本，参与平均值、最小值、最大值和首尾值。
- `unsupported`、`permission_denied`、`temporarily_unavailable`、`collection_error`、`missing` 和空值不参与数值统计，但要保留状态与错误原因。
- 相同最大值的峰值时间取最早的实际采样时间。
- 采样间隔超过配置间隔 1.5 倍的相邻记录标记为长间隔，并保留实际时间戳。
- `completed`、`stopped`、`failed`、`target_exited` 和 `target_not_found` 等状态原样保留。

## 输出文件

```text
report.html          自包含曲线、悬停提示和样本表
report-summary.json  机器可读统计、状态、采样覆盖和限制
```

有进程明细时，报告应提供进程明细表和总体与进程树聚合的差异提示；没有进程明细时输出 `processDetailAvailable=false`。原始输入文件仍是证据来源，脚本不修改它们。已有报告默认不覆盖，只有显式传入 `--force` 才允许替换。

摘要中的每项指标包含原始字段名、中文名称、单位、有效数、缺失数、平均值、最小值、最大值、首值、末值和峰值时间（有有效数据时），并应保留 `source`、`scope`、`aggregation` 和可用性信息；缺少元数据时标为未知，不能猜测。

## 调用示例

```text
python "<skill-root>\scripts\generate_report.py" \
  --run-dir "G:\\KikyoDemo\\PerformanceTest\\runs\\some-run"
```

输出目录可以单独指定：

```text
python "<skill-root>\scripts\generate_report.py" \
  --run-dir "G:\\KikyoDemo\\PerformanceTest\\runs\\some-run" \
  --output-dir "G:\\KikyoDemo\\PerformanceTest\\reports\\some-run"
```

若目标报告已存在，命令失败并保留旧文件；确认需要替换时再追加 `--force`。
