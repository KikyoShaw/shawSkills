# 通用性能报告输入与输出约定

`generate_report.py` 读取已保存的监控运行目录，不访问进程、Windows 计数器、MCP 或网络。

## 输入目录

```text
run-dir/
├── samples.csv
├── config.json
└── summary.json
```

`status.json` 可选。`process-samples.csv` 和 `process-instances.csv` 属于可选的进程明细增强；没有它们时报告只展示总体进程树数据。

## 总体样本字段

核心字段必须存在：`TimestampUtc`、`ProcessCount`、`CpuPercentWholeMachineNormalized`、`ActivePrivateWorkingSetBytes`、`CommitSizeBytes`。

以下指标可选；缺失时报告标记不可用，不当成 0：`GpuEngineUtilizationSumPercent`、`DedicatedGpuMemoryBytes`、`SharedGpuMemoryBytes`、`IoReadBytesPerSecond`、`IoWriteBytesPerSecond`、`IoReadOperationsPerSecond`、`IoWriteOperationsPerSecond`。

共享显存和进程树求和可能重复体现共享资源。I/O 表示进程或进程树发起的 I/O，不等于物理磁盘设备吞吐。

## 进程明细字段

`process-instances.csv` 每个进程实例一行，至少包含 `Pid`、`CreationTimeUtc`、`ParentPid`、`ProcessName`、`ExecutablePath` 和 `CommandLine`（后两项可选）。`process-samples.csv` 使用 `Pid + CreationTimeUtc` 识别实例，并包含总体指标字段。没有进程明细时不能按进程拆分或按比例推断。

## 统计和对齐

- 按实际 UTC 时间排序；
- 分组曲线按统一 `SampleIndex` 或时间戳对齐，缺失点保留为空；
- 不按数组下标拼接，不插值，不沿用上一值；
- 真实 `zero` 参与统计并显示为 `0.00%`，缺失显示为 `-`；
- 第一条 I/O 没有基线时为 `-`；
- 计数器回退、权限失败、暂时不可用和采集错误保留原因；
- 相同峰值取最早实际时间；
- `completed`、`stopped`、`failed`、`target_exited` 和 `target_not_found` 原样保留。

## 输出

```text
report.html          自包含总体曲线、悬停提示和样本表
report-summary.json  状态、采样覆盖、指标统计和限制
```

有进程明细时提供进程实例表和聚合差异提示；没有时输出 `processDetailAvailable=false`。原始输入不修改，已有报告默认不覆盖，只有 `--force` 才替换。

## 调用示例

```text
python "<skill-root>\scripts\generate_report.py" --run-dir "<run-dir>"
python "<skill-root>\scripts\generate_report.py" --run-dir "<run-dir>" --output-dir "<report-dir>" --force
```

运行目录不存在、核心字段缺失、时间格式错误或输出已存在时，脚本非零退出并给出错误；可选指标缺失时继续生成，但标记不可用。
