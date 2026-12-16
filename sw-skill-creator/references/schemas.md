# JSON 数据结构

本文件基于 skill-creator 原稿进行中文整理，保留原有数据契约。

本文定义 sw-skill-creator 使用的 JSON 数据结构。下列 JSON 均为教学示例，用于说明字段与格式。

**导航：** [用例](#evalsjson) · [版本历史](#historyjson) · [评分](#gradingjson) · [执行指标](#metricsjson) · [耗时](#timingjson) · [基准测试](#benchmarkjson) · [盲评比较](#comparisonjson) · [事后分析](#analysisjson)

---

## evals.json

定义技能的评测用例，位于技能目录内的 `evals/evals.json`。

```json
{
  "skill_name": "example-skill",
  "evals": [
    {
      "id": 1,
      "prompt": "用户的示例提示词",
      "expected_output": "预期结果的说明",
      "files": ["evals/files/sample1.pdf"],
      "expectations": [
        "输出包含 X",
        "技能使用了脚本 Y"
      ]
    }
  ]
}
```

**字段：**
- `skill_name`：与技能前置元数据中的名称一致
- `evals[].id`：唯一的整数标识
- `evals[].prompt`：要执行的任务
- `evals[].expected_output`：供人阅读的成功结果说明
- `evals[].files`：可选的输入文件路径列表，路径相对于技能根目录
- `evals[].expectations`：用例预期，以可验证的陈述列表表示

`eval_metadata.json` 中的 `assertions` 是评审页检查项，可按相同文本从 `evals[].expectations` 映射生成。两者用途不同，不应直接互换键名；评分结果仍固定使用 `grading.json` 的 `expectations`，不得改为 `assertions`。

---

## history.json

记录改进模式下的版本演进，位于工作区根目录。

```json
{
  "started_at": "2026-01-15T10:30:00Z",
  "skill_name": "pdf",
  "current_best": "v2",
  "iterations": [
    {
      "version": "v0",
      "parent": null,
      "expectation_pass_rate": 0.65,
      "grading_result": "baseline",
      "is_current_best": false
    },
    {
      "version": "v1",
      "parent": "v0",
      "expectation_pass_rate": 0.75,
      "grading_result": "won",
      "is_current_best": false
    },
    {
      "version": "v2",
      "parent": "v1",
      "expectation_pass_rate": 0.85,
      "grading_result": "won",
      "is_current_best": true
    }
  ]
}
```

**字段：**
- `started_at`：开始改进的时间，使用 ISO 时间戳
- `skill_name`：被改进的技能名称
- `current_best`：表现最佳版本的标识
- `iterations[].version`：版本标识，例如 v0、v1 等
- `iterations[].parent`：当前版本所基于的父版本
- `iterations[].expectation_pass_rate`：评分得到的预期通过率
- `iterations[].grading_result`："baseline"（基线）、"won"（获胜）、"lost"（落败）或 "tie"（平局）
- `iterations[].is_current_best`：是否为当前最佳版本

---

## grading.json

评分代理的输出，位于 `<run-dir>/grading.json`。

```json
{
  "expectations": [
    {
      "text": "输出中包含姓名‘张明’",
      "passed": true,
      "evidence": "在执行记录第 3 步中找到：‘已提取姓名：张明、李华’"
    },
    {
      "text": "电子表格的 B10 单元格包含 SUM 公式",
      "passed": false,
      "evidence": "未创建电子表格，输出为文本文件。"
    }
  ],
  "summary": {
    "passed": 1,
    "failed": 1,
    "total": 2,
    "pass_rate": 0.5
  },
  "execution_metrics": {
    "tool_calls": {
      "Read": 5,
      "Write": 2,
      "Bash": 8
    },
    "total_tool_calls": 15,
    "total_steps": 6,
    "errors_encountered": 0,
    "output_chars": 12450,
    "transcript_chars": 3200
  },
  "timing": {
    "executor_duration_seconds": 165.0,
    "grader_duration_seconds": 26.0,
    "total_duration_seconds": 191.0
  },
  "claims": [
    {
      "claim": "表单有 12 个可填写字段",
      "type": "factual",
      "verified": true,
      "evidence": "在 field_info.json 中数出 12 个字段"
    }
  ],
  "user_notes_summary": {
    "uncertainties": ["使用了 2023 年数据，可能已经过时"],
    "needs_review": [],
    "workarounds": ["对不可填写字段改用文字叠加方式处理"]
  },
  "eval_feedback": {
    "suggestions": [
      {
        "assertion": "输出中包含姓名‘张明’",
        "reason": "凭空编造的文档只要提及该姓名也能通过"
      }
    ],
    "overall": "断言只检查内容是否存在，未检查是否正确。"
  }
}
```

**字段：**
- `expectations[]`：已评分的预期及其证据
- `summary`：通过与失败数量的汇总
- `execution_metrics`：工具使用情况和输出大小，来自执行代理的 metrics.json
- `timing`：实际经过时间，来自 timing.json
- `claims`：从输出中提取并核实的声明
- `user_notes_summary`：执行代理标出的问题
- `eval_feedback`：可选的评测改进建议，仅在评分代理发现值得提出的问题时包含

---

## metrics.json

执行代理的输出，位于 `<run-dir>/outputs/metrics.json`。

```json
{
  "tool_calls": {
    "Read": 5,
    "Write": 2,
    "Bash": 8,
    "Edit": 1,
    "Glob": 2,
    "Grep": 0
  },
  "total_tool_calls": 18,
  "total_steps": 6,
  "files_created": ["filled_form.pdf", "field_values.json"],
  "errors_encountered": 0,
  "output_chars": 12450,
  "transcript_chars": 3200
}
```

**字段：**
- `tool_calls`：各类工具的调用次数
- `total_tool_calls`：全部工具调用次数之和
- `total_steps`：主要执行步骤数
- `files_created`：生成的输出文件列表
- `errors_encountered`：执行中遇到的错误数量
- `output_chars`：所有输出文件的字符总数
- `transcript_chars`：执行记录的字符数

---

## timing.json

一次运行的实际经过时间，位于 `<run-dir>/timing.json`。

以下耗时为教学示例，并非实测：执行 165 秒、评分 26 秒，合计 191 秒。

**采集方式：** 子代理任务完成时，任务通知包含 `total_tokens` 和 `duration_ms`。应立即保存这些数据，因为它们不会持久化到其他位置，事后无法恢复。

```json
{
  "total_tokens": 84852,
  "duration_ms": 191000,
  "total_duration_seconds": 191.0,
  "executor_start": "2026-01-15T10:30:00Z",
  "executor_end": "2026-01-15T10:32:45Z",
  "executor_duration_seconds": 165.0,
  "grader_start": "2026-01-15T10:32:45Z",
  "grader_end": "2026-01-15T10:33:11Z",
  "grader_duration_seconds": 26.0
}
```

---

## benchmark.json

基准测试模式的输出，位于 `benchmarks/<timestamp>/benchmark.json`。

```json
{
  "metadata": {
    "skill_name": "pdf",
    "skill_path": "/path/to/pdf",
    "executor_model": "claude-sonnet-4-20250514",
    "analyzer_model": "most-capable-model",
    "timestamp": "2026-01-15T10:30:00Z",
    "evals_run": [1, 2, 3],
    "runs_per_configuration": 3
  },

  "runs": [
    {
      "eval_id": 1,
      "eval_name": "海洋",
      "configuration": "with_skill",
      "run_number": 1,
      "result": {
        "pass_rate": 0.85,
        "passed": 6,
        "failed": 1,
        "total": 7,
        "time_seconds": 42.5,
        "tokens": 3800,
        "tool_calls": 18,
        "errors": 0
      },
      "expectations": [
        {"text": "...", "passed": true, "evidence": "..."}
      ],
      "notes": [
        "使用了 2023 年数据，可能已经过时",
        "对不可填写字段改用文字叠加方式处理"
      ]
    }
  ],

  "run_summary": {
    "with_skill": {
      "pass_rate": {"mean": 0.85, "stddev": 0.05, "min": 0.80, "max": 0.90},
      "time_seconds": {"mean": 45.0, "stddev": 12.0, "min": 32.0, "max": 58.0},
      "tokens": {"mean": 3800, "stddev": 400, "min": 3200, "max": 4100}
    },
    "without_skill": {
      "pass_rate": {"mean": 0.35, "stddev": 0.08, "min": 0.28, "max": 0.45},
      "time_seconds": {"mean": 32.0, "stddev": 8.0, "min": 24.0, "max": 42.0},
      "tokens": {"mean": 2100, "stddev": 300, "min": 1800, "max": 2500}
    },
    "delta": {
      "pass_rate": "+0.50",
      "time_seconds": "+13.0",
      "tokens": "+1700"
    }
  },

  "notes": [
    "断言‘输出为 PDF 文件’在两种配置下的通过率均为 100%，可能无法区分技能价值",
    "评测 3 的波动较大（50% ± 40%），可能是不稳定现象或受模型影响",
    "未使用技能的运行在表格提取预期上均失败",
    "技能使平均执行时间增加 13 秒，但通过率提升了 50%"
  ]
}
```

**字段：**
- `metadata`：本次基准测试的信息
  - `skill_name`：技能名称
  - `timestamp`：基准测试的运行时间
  - `evals_run`：评测名称或 ID 的列表
  - `runs_per_configuration`：每种配置的运行次数，例如 3 次
- `runs[]`：各次运行的结果
  - `eval_id`：数字形式的评测标识
  - `eval_name`：供人阅读的评测名称，在查看器中用作章节标题
  - `configuration`：必须为 `"with_skill"` 或 `"without_skill"`，查看器依赖这些精确字符串分组和配色
  - `run_number`：整数形式的运行序号，例如 1、2、3
  - `result`：嵌套对象，包含 `pass_rate`、`passed`、`total`、`time_seconds`、`tokens`、`errors`
- `run_summary`：按配置汇总的统计数据
  - `with_skill` / `without_skill`：各自包含 `pass_rate`、`time_seconds`、`tokens` 对象，这些对象包含 `mean` 和 `stddev` 字段
  - `delta`：差值字符串，例如 `"+0.50"`、`"+13.0"`、`"+1700"`
- `notes`：分析代理的自由格式观察备注

**注意：** 查看器严格按这些字段名读取数据。将 `configuration` 写成 `config`，或将 `pass_rate` 放在某次运行的顶层而非嵌套在 `result` 中，都会使查看器显示空值或零值。手动生成 benchmark.json 时，务必参照此结构。

---

## comparison.json

盲评比较代理的输出，位于 `<grading-dir>/comparison-N.json`。

```json
{
  "winner": "A",
  "reasoning": "输出 A 提供了完整方案，格式规范，包含所有必需字段。输出 B 缺少日期字段，且格式不一致。",
  "rubric": {
    "A": {
      "content": {
        "correctness": 5,
        "completeness": 5,
        "accuracy": 4
      },
      "structure": {
        "organization": 4,
        "formatting": 5,
        "usability": 4
      },
      "content_score": 4.7,
      "structure_score": 4.3,
      "overall_score": 9.0
    },
    "B": {
      "content": {
        "correctness": 3,
        "completeness": 2,
        "accuracy": 3
      },
      "structure": {
        "organization": 3,
        "formatting": 2,
        "usability": 3
      },
      "content_score": 2.7,
      "structure_score": 2.7,
      "overall_score": 5.4
    }
  },
  "output_quality": {
    "A": {
      "score": 9,
      "strengths": ["方案完整", "格式规范", "所有字段齐全"],
      "weaknesses": ["页眉样式略有不一致"]
    },
    "B": {
      "score": 5.4,
      "strengths": ["输出可读", "基本结构正确"],
      "weaknesses": ["缺少日期字段", "格式不一致", "仅提取了部分数据"]
    }
  },
  "expectation_results": {
    "A": {
      "passed": 4,
      "total": 5,
      "pass_rate": 0.80,
      "details": [
        {"text": "输出包含姓名", "passed": true}
      ]
    },
    "B": {
      "passed": 3,
      "total": 5,
      "pass_rate": 0.60,
      "details": [
        {"text": "输出包含姓名", "passed": true}
      ]
    }
  }
}
```

---

## analysis.json

事后分析代理的输出，位于 `<grading-dir>/analysis.json`。

平局时 `comparison_summary.winner` 保持 `"TIE"`，不强行指定胜负；沿用现有字段及类型，按 A/B 顺序承载双方资料，仅作双向差异分析。具体规则见 [analyzer.md](../agents/analyzer.md) 的“平局处理”。

```json
{
  "comparison_summary": {
    "winner": "A",
    "winner_skill": "path/to/winner/skill",
    "loser_skill": "path/to/loser/skill",
    "comparator_reasoning": "简要概述比较代理选择胜方的原因"
  },
  "winner_strengths": [
    "提供了处理多页文档的清晰分步指令",
    "包含验证脚本，发现了格式错误"
  ],
  "loser_weaknesses": [
    "‘妥善处理文档’这一含糊指令导致执行方式不一致",
    "没有验证脚本，代理只能临时自行处理"
  ],
  "instruction_following": {
    "winner": {
      "score": 9,
      "issues": ["轻微问题：跳过了可选的日志记录步骤"]
    },
    "loser": {
      "score": 6,
      "issues": [
        "未使用技能的格式模板",
        "自行设计了处理方式，未遵循第 3 步"
      ]
    }
  },
  "improvement_suggestions": [
    {
      "priority": "high",
      "category": "instructions",
      "suggestion": "将‘妥善处理文档’替换为明确步骤",
      "expected_impact": "消除歧义，避免执行方式不一致"
    }
  ],
  "transcript_insights": {
    "winner_execution_pattern": "阅读技能 -> 遵循 5 步流程 -> 使用验证脚本",
    "loser_execution_pattern": "阅读技能 -> 处理方式不明确 -> 尝试 3 种不同方法"
  }
}
```