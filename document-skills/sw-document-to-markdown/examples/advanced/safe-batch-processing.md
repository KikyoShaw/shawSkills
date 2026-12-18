# 逐文件批处理与结果保留

以下 Bash 示例未执行。它递归处理选定后缀，逐文件调用 CLI，记录状态并写入一个新输出目录。再次运行会重新扫描和转换全部候选文件；这不是断点续跑，也不是只重试失败项。原输出目录保持保留，重跑时另选新目录，避免清空清单后误称恢复。

输入目录需存在，输出的父目录需存在，输出目录必须尚不存在且位于输入树外。示例需要 Bash 和 `find`；不适用于直接粘贴到 PowerShell。

```bash
#!/usr/bin/env bash
set -euo pipefail

INBOX="${1:-./inbox}"
OUT="${2:-./out_md_new}"
[[ -d "$INBOX" ]] || { printf '输入目录不存在\n' >&2; exit 2; }
INBOX="$(cd "$INBOX" && pwd -P)"
mkdir -- "$OUT"  # 已存在则退出；不覆盖既有批次
LIST="$OUT/.list.txt"
: > "$LIST"

# 先记录 NUL 分隔的候选清单；目录枚举失败会停止。
find "$INBOX" -type f \( -iname '*.pdf' -o -iname '*.docx' -o -iname '*.pptx' -o -iname '*.xlsx' -o -iname '*.html' -o -iname '*.epub' \) -print0 > "$OUT/.inputs.nul"

failed=0
while IFS= read -r -d '' f; do
    rel="${f#"$INBOX"/}"
    out="$OUT/$rel.md"  # 保留原扩展名，避免 a.pdf 与 a.docx 同名碰撞
    mkdir -p -- "$(dirname "$out")"
    partial="$out.partial"
    if markitdown "$f" -o "$partial" 2>>"$OUT/.errors.log" && [[ -s "$partial" ]]; then
        mv -- "$partial" "$out"
        printf 'CONVERTED_PENDING_REVIEW\t%q\n' "$f" >> "$LIST"
    else
        failed=$((failed + 1))
        rm -f -- "$partial"
        printf 'FAILED_OR_EMPTY\t%q\n' "$f" >> "$LIST"
    fi
done < "$OUT/.inputs.nul"

printf '批次结束；失败或空结果数=%s，参见清单与错误日志。\n' "$failed"
[[ "$failed" -eq 0 ]]
```

临时输出仅在 CLI 退出零且非空后改名；该检查不足以证明正文完整或 OCR 全覆盖，`CONVERTED_PENDING_REVIEW` 明确表示待内容检查。中断时可能留下 `.partial`，新批次不会将它当成功结果。列表和日志会暴露路径，stderr 也可能含内容或服务诊断，应限制访问并按实际内容脱敏。

本例仅接受本地路径，但选用的转换器、插件、DI/CU 或模型仍可能访问网络；禁止联网需靠已核对的后端与环境策略，不能靠路径推定。重新执行云或视觉转换可能重复计费。

如需只处理失败项，先从既有批次确认输入标识、实际版本与转换配置，形成独立输入清单及新输出位置；本例不实现 checkpoint。还需记录转换配置与内容缺失项，不能把旧文件存在当作本次转换成功。
