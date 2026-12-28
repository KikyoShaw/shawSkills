# 通用辅助

创建和改进技能，补充值得确认的问题，或使用通用的内容处理工具。

## 选哪个技能

| 技能 | 用途 |
|---|---|
| [sw-skill-creator](sw-skill-creator/SKILL.md) | 创建、改进和评估技能，按需进行人工评审、触发检查或打包分享。 |
| [sw-session-handoff](sw-session-handoff/SKILL.md) | 把当前会话整理成临时 Markdown 交接文档，供下一位 Agent 或下一次会话继续工作。 |
| [sw-youtube-downloader](sw-youtube-downloader/SKILL.md) | 下载单个 YouTube 视频，或提取为 MP3。 |
| [sw-video-processing](sw-video-processing/SKILL.md) | 把视频拆成图片，或把图片按顺序合成视频。 |
| [sw-imagegen](sw-imagegen/SKILL.md) | 生成或编辑位图图像，支持 OpenAI CLI 的单图、编辑和批量任务。 |
| [sw-file-organizer](sw-file-organizer/SKILL.md) | 分析目录、查找重复文件，并按批准的计划整理文件。 |
| [sw-discernment-nudge](sw-discernment-nudge/SKILL.md) | 补充值得确认的问题，帮助检查建议是否可靠。 |

## 安装与使用

选择需要的**整个技能目录**，例如 `sw-skill-creator/`，复制到使用工具支持的位置。Claude Code 用户可放到 `~/.claude/skills/`，Windows 通常是 `%USERPROFILE%\.claude\skills\`。没有识别到时，重新打开对话或刷新技能列表。

保留目录里的脚本、模板、参考资料和许可文件。使用时说明要做什么、有哪些材料、要保留什么，以及最后需要什么结果。

## 使用示例

```text
/sw-skill-creator 把已经确认的工作步骤整理成技能，只编写文件，先不测试效果。
/sw-session-handoff 为下一次会话整理当前进度，保留已完成工作、未决问题和下一步。
/sw-youtube-downloader 把这个 YouTube 视频保存为最高不超过 720p 的 MP4，输出到 ./downloads。
/sw-video-processing 把视频前 10 秒拆成 PNG，保留原文件，先给命令。
/sw-video-processing 把连续编号的图片以 25 fps 合成静音 MP4。
/sw-imagegen 生成一张网站主图，先整理提示词，不调用 API。
/sw-file-organizer 分析我的下载目录，先列出结构和重复文件，不要移动或删除。
/sw-discernment-nudge 根据现有资料给出季度计划建议，适合时补充几个值得确认的问题。
```

## 使用前知道这些

编写技能、生成图像和下载视频需要的工具不同，具体见对应技能的 SKILL.md 或 README。缺少依赖、凭据或服务权限时，先说明受阻步骤，不自动安装或替用户执行外部操作。

建议提醒每次对话最多出现一次。你已经要求核实、检查或简短答复时，不额外增加问题；提醒本身也不代表事实已经核实。

做过什么、还没检查什么，应说明清楚。各技能和所用工具的使用条件见对应说明。
