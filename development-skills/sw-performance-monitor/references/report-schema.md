# 报告输入与输出约定

`generate_report.py` 是离线报告渲染器。它读取一个已经保存的监控运行目录，不访问进程、Windows 性能计数器、MCP 或网络。

## 输入目录

运行目录至少包含：

```text
run-dir/
├── samples.csv
├── config.json
└── summary.json
```

`status.json` 可选，用于补充最后一次运行状态。

`samples.csv` 的最低字段为：

- `TimestampUtc`
- `ProcessCount`
- `CpuPercentWholeMachineNormalized`
- `ActivePrivateWorkingSetBytes`
- `CommitSizeBytes`
- `GpuEngineUtilizationSumPercent`
- `DedicatedGpuMemoryBytes`
- `SharedGpuMemoryBytes`

字段名必须保留采集器的原始含义。报告脚本只负责读取和展示，不把 `WorkingSet64`、`PrivateMemorySize64` 或系统 GPU 数值重新解释成其他指标。

## 统计规则

- 报告按 `TimestampUtc` 的实际时间排序；时间不能解析时失败退出。
- `available` 和 `zero` 都是有效样本，参与平均值、最小值、最大值和首尾值计算。
- `unsupported`、`permission_denied`、`temporarily_unavailable`、`collection_error`、`missing` 和空值不参与数值统计，但必须保留在报告限制或数据表中。
- 相同最大值的峰值时间取最早的实际采样时间。
- 不对缺失采样做插值，也不使用上一轮值填补当前缺失值。
- 报告同时给出已有样本行数和基于请求时长/采样间隔估算的期望样本数；期望值是覆盖率提示，不代表采集器一定应在每个时间点成功写入。
- 采样间隔超过配置间隔 1.5 倍的相邻记录标记为长间隔，并保留实际时间戳。
- `completed`、`stopped`、`failed`、`target_exited` 和 `target_not_found` 等状态原样保留，不因生成了 HTML 就变成成功。

## 输出文件

脚本在输出目录生成：

```text
report.html          自包含曲线、悬停提示和样本表
report-summary.json  机器可读统计、状态、采样覆盖和限制
```

原始 `samples.csv`、`config.json`、`summary.json` 仍是证据来源，脚本不修改它们。已有报告默认不覆盖，只有显式传入 `--force` 才允许替换。

摘要中的每项指标包含原始字段名、中文名称、单位、有效数、缺失数、平均值、最小值、最大值、首值、末值和峰值时间（有有效数据时）。作用域、聚合方式和数据来源优先从采集器的 `summary.json`/`config.json` 展示；缺少元数据时必须标为未知，不能由脚本猜测。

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
