# Shaw Skills

中文 AI 技能库，用于前端视觉设计及 Skill 的创建与改进。

## 技能

| 技能 | 作用 | 说明 |
|---|---|---|
| [sw-frontend-design](sw-frontend-design/SKILL.md) | 设计页面的配色、字体、布局、动效和文案，支持新建页面、原型及已有界面调整 | 根据产品主题设计，尊重已有品牌、设计稿和组件 |
| [sw-skill-creator](sw-skill-creator/SKILL.md) | 创建、精简和改进 Skill，支持效果对比、人工评审、盲评、触发优化与打包 | 工具依赖与运行限制见 [使用说明](sw-skill-creator/README.md) |

## 安装与使用

将需要的**整个技能目录**复制到 Claude Code 用户级目录 `~/.claude/skills/`；Windows 通常为 `%USERPROFILE%\.claude\skills\`。未识别时重新打开会话或刷新技能列表。

```text
/sw-frontend-design 为陶艺工作室设计体验课预约页，先给配色、字体和布局方案。
/sw-skill-creator 把已确认的工作流程整理成中文技能，只编写文件，不运行评测。
```

请求中说明目标、输入材料、已有约束和预期交付。自然语言也可用于选用技能，具体取决于宿主机制；实际执行遵循项目规则和已有授权。

## 维护与来源

- [Skills 编写指南](Skills编写指南.md)：新增或维护技能时参考，并同步更新本页索引。
- 各技能的执行规则以其 `SKILL.md` 为准，`skills/` 保存用户提供的上游资料。
- `sw-frontend-design` 基于 `frontend-design` 中文整理；当前材料未附原稿引用的许可文件，对外分发前需补齐并遵循许可。
- `sw-skill-creator` 基于 `skill-creator` 中文化，保留 [Apache 2.0 许可](sw-skill-creator/LICENSE.txt) 与原版权声明。