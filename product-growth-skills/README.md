# 产品与增长

用于产品实验、A/B 测试、增长分析和实验结果复盘。

## 选哪个技能

| 技能 | 用途 |
|---|---|
| [sw-ab-testing](sw-ab-testing/SKILL.md) | 设计 A/B 测试、检查上线门禁并分析实验结果。 |
| [sw-statistical-power](sw-statistical-power/SKILL.md) | 实验前规划样本量、MDE、统计功效、精度、分配和复杂设计可行性。 |
| [sw-statistical-analysis](sw-statistical-analysis/SKILL.md) | 数据锁定后执行正式、期中或探索性统计分析，报告效应量、区间、诊断和结论边界。 |

## 使用示例

```text
/sw-ab-testing 设计注册流程 A/B 测试，先锁定假设、指标和样本量。
/sw-ab-testing 检查这个实验是否具备上线条件，重点看埋点、随机化和护栏指标。
/sw-ab-testing 分析这份实验 CSV，比较两个变体的转化率和效果量。
/sw-statistical-power 计算两臂实验的样本量，考虑 MDE、失访和流量上限。
/sw-statistical-analysis 按冻结分析计划检查实验 CSV 的效应量、置信区间、SRM 和缺失数据。
```

## 使用前知道这些

本分类只负责实验设计和分析方法，不自动创建实验平台、分配线上流量或发布变体。真实数据分析需要用户提供数据导出或明确授权的分析工具；没有数据时只能交付计划和分析模板。
