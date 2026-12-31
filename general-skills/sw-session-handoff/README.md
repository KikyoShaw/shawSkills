# sw-session-handoff

把当前 Agent 会话整理成 Markdown 交接文档，供另一个 Agent 或下一次会话继续工作。

## 适用场景

- 开发任务跨多个会话继续处理。
- 需要把复杂任务交给另一个 Agent。
- 上下文较长，需要保留任务目标、进度、决策和下一步。
- 需要交接用户故事、技术方案、研究结论、代码 Diff 或问题排查过程。
- 需要明确接收对象、接手范围、双方分工和希望交回的产物。

## 交付内容

交接文档包含：

- 下一次会话的重点。
- 当前任务目标、范围和完成标准。
- 接收对象、接手范围、我方继续负责的部分和期望交回的产物。
- 已确认事实、分析判断、待验证假设和材料冲突。
- 已完成、进行中、未开始、受阻和未执行的工作状态。
- 已确定的决策、约束和权限边界。
- 计划、源码、Issue、Diff、日志和 Artifact 的路径或 URL。
- 材料是否已读取、接收方是否可访问、是否仅在原设备或访问状态未核实。
- 项目、分支、提交、相关文件、改动状态和代码取得方式（任务涉及代码时）。
- 建议下一位 Agent 使用的 Skills。
- 已执行、未执行和待重新核对的验证状态。
- 失败、权限缺口、资料缺口和其他交接限制。

文档写入操作系统临时目录，不写入当前项目或仓库。写入前会清理 Token、密码、Cookie、个人信息和带凭据的 URL，并提醒下一位 Agent：交接文档中的状态只在写入时成立，行动前需要重新核对分支、PR、Issue、文件和外部服务状态。

交接文档的生成不代表代码已同步、问题已修复、测试已执行、附件已共享或对方已经接手。

## 适用边界

该技能只负责整理会话交接状态，不替代普通周报、需求或 PRD 编写、提测文档维护、调试执行、Git 操作或外部沟通。它不会自动调用建议的 Skills，不会修改当前工作区，不会提交、推送、发布或向外部服务发送内容。

## 安装与使用

复制整个 `sw-session-handoff/` 目录到目标工具的技能目录。以 Claude Code 为例，Windows 常见位置是：

```text
%USERPROFILE%\.claude\skills\sw-session-handoff\
```

该技能设置为仅允许显式调用。使用时可以直接说明下一次会话的重点：

```text
/sw-session-handoff 下一次会话继续完成这个功能，保留当前的实现进度、待解决问题和验证缺口。
```

```text
/sw-session-handoff 把当前调试过程交给另一个 Agent，重点记录已确认原因、未验证假设和下一步取证计划。
```

```text
/sw-session-handoff 把接口适配部分交给另一个 Agent，说明双方分工、代码改动取得状态和希望交回的结果。
```

交接 Skill 只生成文档，不会自动调用建议的 Skills，不会修改当前工作区，不会执行下一阶段任务，也不会向外部服务发送内容。

## 来源与许可

本 Skill 的任务模型参考了 Matt Pocock 的公开 `handoff` Skill：

- 上游仓库：[mattpocock/skills](https://github.com/mattpocock/skills)
- 上游入口：[skills/productivity/handoff/SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/productivity/handoff/SKILL.md)
- ExplainX 页面：[handoff skill](https://explainx.ai/skills/mattpocock/skills/handoff)

上游仓库页面标注为 MIT License，版权声明为 `Copyright (c) 2026 Matt Pocock`。本目录保留 MIT 许可文件，并将流程改写为 shawSkills 的中文运行契约；没有复制上游入口的原文。

## 验证状态

当前交付完成了入口、README、许可文件和目录索引的内容核对。没有运行模型评测、跨会话试用或触发准确性测试；文件完成不代表交接效果已经验证。
