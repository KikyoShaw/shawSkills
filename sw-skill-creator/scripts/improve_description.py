#!/usr/bin/env python3
# 变更说明：基于 skill-creator 原稿中文化，保留接口与行为。
"""根据评测结果改进技能描述。

接收 run_eval.py 的评测结果，通过子进程调用 `claude -p` 生成改进后的描述。
认证方式与 run_eval.py 一致：使用会话的 Claude Code 认证，
无须单独提供 ANTHROPIC_API_KEY。
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from scripts.utils import parse_skill_md


def _call_claude(prompt: str, model: str | None, timeout: int = 300) -> str:
    """将提示词通过 stdin 交给 `claude -p`，返回文本响应。

    提示词通过 stdin 而非 argv 传递，因为其中包含完整的 SKILL.md 正文，
    容易超出适宜的命令行参数长度。
    """
    cmd = ["claude", "-p", "--output-format", "text"]
    if model:
        cmd.extend(["--model", model])

    # Remove CLAUDECODE env var to allow nesting claude -p inside a
    # Claude Code session. The guard is for interactive terminal conflicts;
    # programmatic subprocess usage is safe. Same pattern as run_eval.py.
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}

    result = subprocess.run(
        cmd,
        input=prompt,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        timeout=timeout,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"claude -p 已退出，退出码为 {result.returncode}\nstderr：{result.stderr}"
        )
    return result.stdout


def improve_description(
    skill_name: str,
    skill_content: str,
    current_description: str,
    eval_results: dict,
    history: list[dict],
    model: str,
    test_results: dict | None = None,
    log_dir: Path | None = None,
    iteration: int | None = None,
) -> str:
    """调用 Claude，根据评测结果改进描述。"""
    failed_triggers = [
        r for r in eval_results["results"]
        if r["should_trigger"] and not r["pass"]
    ]
    false_triggers = [
        r for r in eval_results["results"]
        if not r["should_trigger"] and not r["pass"]
    ]

    # Build scores summary
    train_score = f"{eval_results['summary']['passed']}/{eval_results['summary']['total']}"
    if test_results:
        test_score = f"{test_results['summary']['passed']}/{test_results['summary']['total']}"
        scores_summary = f"训练集：{train_score}，测试集：{test_score}"
    else:
        scores_summary = f"训练集：{train_score}"

    prompt = f"""你正在为名为“{skill_name}”的 Claude Code 技能优化描述。“技能”有点像提示词，但采用渐进式披露：Claude 在决定是否使用技能时会看到标题和描述；决定使用后，才会读取包含更多细节的 .md 文件，其中还可能链接到技能文件夹内的辅助文件、脚本、补充文档或示例。

描述会出现在 Claude 的“available_skills”列表中。用户发出查询时，Claude 仅根据标题和这段描述决定是否调用技能。你的目标是让描述在相关查询下触发，在无关查询下不触发。

当前描述如下：
<current_description>
"{current_description}"
</current_description>

当前得分（{scores_summary}）：
<scores_summary>
"""
    if failed_triggers:
        prompt += "漏触发（应触发但未触发）：\n"
        for r in failed_triggers:
            prompt += f'  - "{r["query"]}"（触发 {r["triggers"]}/{r["runs"]} 次）\n'
        prompt += "\n"

    if false_triggers:
        prompt += "误触发（不应触发却触发）：\n"
        for r in false_triggers:
            prompt += f'  - "{r["query"]}"（触发 {r["triggers"]}/{r["runs"]} 次）\n'
        prompt += "\n"

    if history:
        prompt += "此前尝试（不要重复，请尝试结构不同的写法）：\n\n"
        for h in history:
            train_s = f"{h.get('train_passed', h.get('passed', 0))}/{h.get('train_total', h.get('total', 0))}"
            test_s = f"{h.get('test_passed', '?')}/{h.get('test_total', '?')}" if h.get('test_passed') is not None else None
            score_str = f"train={train_s}" + (f", test={test_s}" if test_s else "")
            prompt += f'<attempt {score_str}>\n'
            prompt += f'描述："{h["description"]}"\n'
            if "results" in h:
                prompt += "训练集结果：\n"
                for r in h["results"]:
                    status = "通过" if r["pass"] else "未通过"
                    prompt += f'  [{status}] "{r["query"][:80]}"（触发 {r["triggers"]}/{r["runs"]}）\n'
            if h.get("note"):
                prompt += f'备注：{h["note"]}\n'
            prompt += "</attempt>\n\n"

    prompt += f"""</scores_summary>

技能内容（用于了解技能的用途）：
<skill_content>
{skill_content}
</skill_content>

根据失败情况，写出一段更可能正确触发的新描述。这里的“根据失败情况”需要把握分寸：不要过拟合到眼前的具体用例。不要不断扩充一份列举技能应当或不应当触发的具体查询清单，而要从失败中归纳更广泛的用户意图，以及技能适用或不适用的情境。原因有两个：

1. 避免过拟合。
2. 清单可能变得很长，而且会注入所有查询；系统中可能有很多技能，因此不应让任何一段描述占用过多空间。

具体而言，描述应保持简短：英文通常约 100–200 词，中文优先清楚表达任务范围。另有 1024 个字符的硬上限，超过后会被截断，因此应留出足够余量。

以下是撰写描述时效果较好的做法：
- 使用祈使句，例如“在……时使用此技能”，而非“此技能会……”。
- 聚焦用户的意图和目标，而非技能的实现细节。
- 描述需要与其他技能竞争 Claude 的注意力，因此应具有辨识度，让人立即理解用途。
- 多次尝试后仍有大量失败时，换一种方式，尝试不同的句子结构或措辞。

鼓励你在不同轮次中发挥创造力、变换风格；你会有多次机会尝试不同方法，最后会选择得分最高的描述。

请仅输出由 <new_description> 标签包裹的新描述文本，不要输出其他内容。"""

    text = _call_claude(prompt, model)

    match = re.search(r"<new_description>(.*?)</new_description>", text, re.DOTALL)
    description = match.group(1).strip().strip('"') if match else text.strip().strip('"')

    transcript: dict = {
        "iteration": iteration,
        "prompt": prompt,
        "response": text,
        "parsed_description": description,
        "char_count": len(description),
        "over_limit": len(description) > 1024,
    }

    # Safety net: the prompt already states the 1024-char hard limit, but if
    # the model blew past it anyway, make one fresh single-turn call that
    # quotes the too-long version and asks for a shorter rewrite. (The old
    # SDK path did this as a true multi-turn; `claude -p` is one-shot, so we
    # inline the prior output into the new prompt instead.)
    if len(description) > 1024:
        shorten_prompt = (
            f"{prompt}\n\n"
            f"---\n\n"
            f"此前尝试生成了以下描述，共 {len(description)} 个字符，"
            f"超过了 1024 个字符的硬上限：\n\n"
            f'"{description}"\n\n'
            f"请将其改写至 1024 个字符以内，同时保留最重要的触发词和意图覆盖范围。"
            f"仅输出由 <new_description> 标签包裹的新描述。"
        )
        shorten_text = _call_claude(shorten_prompt, model)
        match = re.search(r"<new_description>(.*?)</new_description>", shorten_text, re.DOTALL)
        shortened = match.group(1).strip().strip('"') if match else shorten_text.strip().strip('"')

        transcript["rewrite_prompt"] = shorten_prompt
        transcript["rewrite_response"] = shorten_text
        transcript["rewrite_description"] = shortened
        transcript["rewrite_char_count"] = len(shortened)
        description = shortened

    transcript["final_description"] = description

    if log_dir:
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / f"improve_iter_{iteration or 'unknown'}.json"
        log_file.write_text(json.dumps(transcript, indent=2), encoding="utf-8")

    return description


def main():
    parser = argparse.ArgumentParser(description="根据评测结果改进技能描述")
    parser.add_argument("--eval-results", required=True, help="评测结果 JSON 路径（来自 run_eval.py）")
    parser.add_argument("--skill-path", required=True, help="技能目录路径")
    parser.add_argument("--history", default=None, help="历史记录 JSON 路径（此前尝试）")
    parser.add_argument("--model", required=True, help="用于改进描述的模型")
    parser.add_argument("--verbose", action="store_true", help="将思考信息输出到 stderr")
    args = parser.parse_args()

    skill_path = Path(args.skill_path)
    if not (skill_path / "SKILL.md").exists():
        print(f"错误：在 {skill_path} 中未找到 SKILL.md", file=sys.stderr)
        sys.exit(1)

    eval_results = json.loads(Path(args.eval_results).read_text(encoding="utf-8"))
    history = []
    if args.history:
        history = json.loads(Path(args.history).read_text(encoding="utf-8"))

    name, _, content = parse_skill_md(skill_path)
    current_description = eval_results["description"]

    if args.verbose:
        print(f"当前描述：{current_description}", file=sys.stderr)
        print(f"得分：{eval_results['summary']['passed']}/{eval_results['summary']['total']}", file=sys.stderr)

    new_description = improve_description(
        skill_name=name,
        skill_content=content,
        current_description=current_description,
        eval_results=eval_results,
        history=history,
        model=args.model,
    )

    if args.verbose:
        print(f"改进后的描述：{new_description}", file=sys.stderr)

    # Output as JSON with both the new description and updated history
    output = {
        "description": new_description,
        "history": history + [{
            "description": current_description,
            "passed": eval_results["summary"]["passed"],
            "failed": eval_results["summary"]["failed"],
            "total": eval_results["summary"]["total"],
            "results": eval_results["results"],
        }],
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
