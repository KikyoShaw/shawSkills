# 视觉设计

设计新页面、改善已有界面，也可以制作海报、图案、配色方案和动态图片。

## 选哪个技能

| 技能 | 用途 |
|---|---|
| [sw-frontend-design](sw-frontend-design/SKILL.md) | 设计页面的布局、配色、字体和文案。 |
| [sw-refactoring-ui](sw-refactoring-ui/SKILL.md) | 改善已有页面的信息重点、布局和操作提示。 |
| [sw-algorithmic-art](sw-algorithmic-art/SKILL.md) | 用代码生成图案，调整参数查看不同效果。 |
| [sw-canvas-design](sw-canvas-design/SKILL.md) | 制作海报、封面等作品，输出 PDF 或 PNG。 |
| [sw-theme-factory](sw-theme-factory/SKILL.md) | 为文档、演示和网页选择统一的颜色与字体。 |
| [sw-slack-gif-creator](sw-slack-gif-creator/SKILL.md) | 制作适合 Slack 的动态表情和 GIF 图片。 |

## 安装与使用

选择需要的**整个技能目录**，例如 `sw-refactoring-ui/`，复制到使用工具支持的位置。Claude Code 用户可放到 `~/.claude/skills/`，Windows 通常是 `%USERPROFILE%\.claude\skills\`。没有识别到时，重新打开对话或刷新技能列表。

保留目录里的模板、字体、脚本和许可文件。不需要把整个分类都装上；每个技能需要什么工具，见它的 SKILL.md 或 README。

使用时说明要做什么、给谁看、有哪些素材、要保留什么，以及需要方案、代码还是图片。有现成品牌或设计稿时，一并提供。

## 使用示例

```text
/sw-frontend-design 设计一个页面，先给配色、字体和布局建议。
/sw-algorithmic-art 用代码画出有潮汐感觉的图案，能调整颜色和速度，先只给代码。
/sw-canvas-design 为“夜间植物观察”做一张海报，保留给定文字，输出一页 PDF。
/sw-theme-factory 给年度报告推荐三套颜色和字体组合，先不修改文件。
/sw-slack-gif-creator 制作一个循环弹跳的动态表情，128×128，只写代码，先不运行。
/sw-refactoring-ui 看看这个页面哪里难读、难用，先给具体改进建议。
```

## 使用前知道这些

复制技能不会自动安装工具或运行程序。只要方案或代码时，按这个范围完成；要生成、截图或播放时，再按实际要求使用工具。

代码已写好，不代表已经看过实际效果。需要检查的效果和没有做的检查应说明清楚。素材、字体和工具的使用条件见各自说明。