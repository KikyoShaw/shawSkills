# 通用辅助与监控

创建和改进技能、补充值得确认的问题，或通过本地工具监控 Windows 客户端资源。

## 选哪个技能

| 技能 | 用途 |
|---|---|
| [sw-skill-creator](sw-skill-creator/SKILL.md) | 创建、整理和改进技能，按需检查效果或打包分享。 |
| [sw-performance-monitor](sw-performance-monitor/SKILL.md) | 通过本地性能监控 MCP/Runner 采集 Windows 客户端 CPU、活动的专用工作集、提交大小和 GPU，并生成曲线摘要。 |
| [sw-discernment-nudge](sw-discernment-nudge/SKILL.md) | 补充值得确认的问题，帮助检查建议是否可靠。 |

## 安装与使用

选择需要的**整个技能目录**，例如 `sw-performance-monitor/`，复制到使用工具支持的位置。Claude Code 用户可放到 `~/.claude/skills/`，Windows 通常是 `%USERPROFILE%\.claude\skills\`。没有识别到时，重新打开对话或刷新技能列表。

保留目录里的脚本、模板、参考资料和许可文件。使用时说明要做什么、有哪些材料、要保留什么，以及最后需要什么结果。

## 使用示例

```text
/sw-skill-creator 把已经确认的工作步骤整理成技能，只编写文件，先不测试效果。
/sw-performance-monitor 监控 C:\\Apps\\Demo.exe 30 分钟，每 5 秒采样，结束后生成 CPU、内存和 GPU 曲线。
/sw-discernment-nudge 根据现有资料给出季度计划建议，适合时补充几个值得确认的问题。
```

## 使用前知道这些

编写技能、测试效果和打包分享需要的工具不同，具体见 [技能创建使用说明](sw-skill-creator/README.md)。`sw-performance-monitor` 只负责编排监控流程，实际采集依赖本地性能监控 MCP/Runner；未接入采集工具时，不能生成真实监控结果。只要编写文件时，不自动安装或运行其他工具。

建议提醒每次对话最多出现一次。你已经要求核实、检查或简短答复时，不额外增加问题；提醒本身也不代表事实已经核实。

做过什么、还没检查什么，应说明清楚。各技能和所用工具的使用条件见对应说明。
