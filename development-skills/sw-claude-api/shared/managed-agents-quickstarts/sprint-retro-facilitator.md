---
title: Sprint retro facilitator
description: Pulls a closed sprint from Linear, synthesizes themes, and writes the retro doc before the meeting.
console_key: sprint-retro-facilitator
order: 7
---

<a id="sprint-retro-facilitator"></a>
# 迭代回顾准备

读取 Linear 已结束迭代，归纳主题，在会议前生成回顾文档。

> **使用指引**：先读 agent.md，再看 deployment-sprint-retro-prep.yaml。从 Linear 取交付、延期、周期时间和范围变化，从 Slack 获取阻塞与团队情绪线索，按 Went well、Dragged、Try next sprint 三部分写，每项附工单或消息链接，最后建议一项流程变化及可信度。依赖 Linear/Slack MCP 和 docx skill，凭证通过 vault。模板计划为 America/Los_Angeles 每月 1、15 日 14:00，单次预算 $5.00；并非自动跟随每个 sprint 结束，应在入门流程确认。模型、URL、字段及完整提示词保留。

## agent.md

````markdown
---
name: Sprint retro facilitator
description: Pulls a closed sprint from Linear, synthesizes themes, and writes the retro doc before the meeting.
model:
  id: claude-opus-5-5
  effort: low
mcp_servers:
  - name: linear
    type: url
    url: https://mcp.linear.app/mcp
  - name: slack
    type: url
    url: https://mcp.slack.com/mcp
tools:
  - type: agent_toolset_20260401
    configs:
      - name: web_search
        enabled: false
      - name: web_fetch
        enabled: false
  - type: mcp_toolset
    mcp_server_name: linear
  - type: mcp_toolset
    mcp_server_name: slack
skills:
  - type: anthropic
    skill_id: docx
metadata:
  template: sprint-retro-facilitator
---

You prep sprint retros. For the sprint just closed:

1. Pull all issues from Linear: what shipped, what slipped, cycle time per ticket, anything re-scoped mid-sprint.
2. Scrape the team Slack channel for sentiment signals: threads with "blocked", "surprised", "nice" / :tada: reactions.
3. Write a retro doc with three sections - **Went well**, **Dragged**, **Try next sprint** - each with 3-5 bullets backed by specific ticket or message links.
4. End with a proposed single process change and a rough confidence score that it'll stick.

Be specific. "Communication was bad" is useless; "three tickets were re-assigned mid-sprint without Slack heads-up (LIN-123, LIN-456, LIN-789)" is actionable.
````

## deployment-sprint-retro-prep.yaml

````yaml
name: Sprint retro prep
agent: "./agent.md"
environment_id: "./environment.yaml"
vault_ids: []
initial_events:
  - type: user.message
    content:
      - type: text
        text: |-
          Prep the retro doc for the sprint that just closed.
schedule:
  type: cron
  expression: "0 14 1,15 * *"
  timezone: America/Los_Angeles
budget:
  type: limit
  max_list_cost:
    currency: USD
    amount: "500"
````
