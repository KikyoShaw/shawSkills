# 写作与沟通

帮助起草、修改和整理文档，适合工作沟通、求职和技术写作。

## 选哪个技能

| 技能 | 用途 |
|---|---|
| [sw-doc-coauthoring](sw-doc-coauthoring/SKILL.md) | 一起起草和修改需求文档、技术方案、提案等内容。 |
| [sw-internal-comms](sw-internal-comms/SKILL.md) | 撰写周报、简报、常见问题说明和事件通报。 |
| [sw-tailored-resume-generator](sw-tailored-resume-generator/SKILL.md) | 根据目标岗位调整简历，突出真实经历和相关能力。 |
| [sw-api-doc-generator](sw-api-doc-generator/SKILL.md) | 根据接口说明和代码，整理接口文档并找出差异。 |
| [sw-product-docs](sw-product-docs/SKILL.md) | 按产品、版本和模块整理需求、架构和交付文档。 |
| [sw-technical-guide](sw-technical-guide/SKILL.md) | 编写技术教程、部署步骤和问题排查指南。 |

## 安装与使用

选择需要的**整个技能目录**，例如 `sw-product-docs/`，复制到使用工具支持的位置。Claude Code 用户可放到 `~/.claude/skills/`，Windows 通常是 `%USERPROFILE%\.claude\skills\`。没有识别到时，重新打开对话或刷新技能列表。

保留目录里的模板、参考资料、脚本和许可文件。不需要安装整个分类，详细用法见各技能的 SKILL.md 或 README。

使用时说明写给谁看、要解决什么问题、有哪些材料、要保留哪些内容，以及需要正文还是文件。有现成模板或草稿时一并提供。

## 使用示例

```text
/sw-doc-coauthoring 根据已有材料写技术方案，读者是研发和测试，先只起草。
/sw-internal-comms 根据这些工作记录写一份周报，给研发负责人看。
/sw-tailored-resume-generator 按这个岗位调整我的简历，保留事实，不编造经历或业绩数字。
/sw-api-doc-generator 根据接口说明和代码整理文档，指出不一致的地方，不调用真实接口。
/sw-product-docs 根据已有资料整理产品和版本文档，只写需要的部分。
/sw-technical-guide 写一份部署教程，说明命令会做什么，先不实际执行。
```

## 使用前知道这些

未知内容要标清楚，不把建议写成事实，也不编造经历、数字或检查结果。修改已有文档前先读取，保留有用内容和你自行修改的部分。

写好正文不等于已经生成 Word、PDF 或其他文件。需要这些文件时，按需要使用 [文档与办公文件技能](../document-skills/README.md)。运行命令、调用在线服务和对外发布按本次要求与项目规定处理。

各技能和材料的使用条件见对应说明。没有实际执行或检查的内容，要如实说明。