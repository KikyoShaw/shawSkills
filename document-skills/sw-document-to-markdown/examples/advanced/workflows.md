# 转换工作流示例

以下 Bash 片段均未执行；假设所需命令已在环境中，输入和联网目的地已获授权。输出文件需尚不存在，或已有明确覆盖授权；短片段遇错停止，不提供续跑或内容验收。

## 1. 目录批量转换

CLI 一次只接受一个输入。递归目录、逐文件状态、临时输出与新批次策略统一见 [逐文件批处理](safe-batch-processing.md)，不将 `inbox/*` 直接作为一次 CLI 输入。默认模板只挑选明确列出的后缀，不声称支持所有格式。

## 2. HTTP 页面到 Markdown

```bash
set -euo pipefail
URL="https://example.com/blog/post.html"
curl -fSs --proto '=https' --max-time 30 "$URL" \
  | markitdown -m text/html -o post.md
```

示例不跟随重定向，但未实现目标 IP 校验、响应体上限或完整 HTTP 状态策略，也不自动防 SSRF。`pipefail` 便于发现抓取或转换报错，不能证明正文完整；失败可能留下输出。网页或 RSS 的真实格式需核实，不能一概当 HTML。

## 3. 扫描 PDF 逐文件走 DI

```bash
set -euo pipefail
shopt -s nullglob
ENDPOINT="https://<resource>.cognitiveservices.azure.com/"
mkdir md_di_new
for pdf in scans/*.pdf; do
  [[ -f "$pdf" ]] || continue
  out="md_di_new/$(basename "$pdf").md"
  markitdown "$pdf" -d -e "$ENDPOINT" -o "$out.partial"
  [[ -s "$out.partial" ]]
  mv -- "$out.partial" "$out"
done
```

目录必须是新目录，输入会发送给服务。非空检查仅作初步筛选，输出待检查；异常中断时保留原输入与当前批次，不把重跑称为恢复。

## 4. 按明确约定分流 DI 与内置提取

```bash
set -euo pipefail
shopt -s nullglob
ENDPOINT="https://<resource>.cognitiveservices.azure.com/"
mkdir mixed_md_new
for pdf in inbox/*.pdf; do
  [[ -f "$pdf" ]] || continue
  out="mixed_md_new/$(basename "$pdf").md"
  if [[ "$(basename "$pdf")" == scan_* ]]; then
    markitdown "$pdf" -d -e "$ENDPOINT" -o "$out.partial"
  else
    markitdown "$pdf" -o "$out.partial"
  fi
  [[ -s "$out.partial" ]]
  mv -- "$out.partial" "$out"
done
```

`scan_` 是调用方的文件命名约定，不能自动判断是否扫描件；内置路径也需按转换器核实是否联网，不以“本地文件”保证离线。

## 5. 从已有产物抽取标题行

```bash
grep -E '^#{1,6} ' report.md > headings.md
```

这是文本筛选，不是 Markdown 语法解析，可能匹配代码块中的同形文本。`grep` 无匹配时通常退出非零，需与读取错误区分；输出文件仍可能创建。

## 6. Docker 处理本地文件

镜像入口、构建和挂卷约定见 [Docker 与 CI](../integration/docker-usage.md)。该页的示例镜像以 `markitdown` 为入口，调用时只追加文件与选项；不要重复追加可执行名。stdin 接口不保证转换器恒定内存。

## 7. CI 失败处理

```bash
set -euo pipefail
if ! markitdown report.pdf -o ci-report.md; then
  printf '文档转换报错\n' >&2
  exit 1
fi
[[ -s ci-report.md ]] || { printf '转换结果为空\n' >&2; exit 2; }
```

退出零且非空仍可能缺正文或图片文字。文档级异常分类见 [常见场景](../basic/common-scenarios.md)，单图静默失败见 [插件机制](../../references/plugin/internals.md)。上传全文属于额外外发，实际副作用见 [CI 示例](../integration/docker-usage.md)。

## 8. 可选的单文件监视

```bash
# 仅演示已安装 entr 时的单输入监听；未启动监视。
printf '%s\n' 'inbox/report.pdf' \
  | entr -c markitdown inbox/report.pdf -o out/report.md
```

需先准备 `out`，并明确允许变更时重复覆盖这个目标。监听持续运行，每次变更都可能触发外发和费用；新增文件不自动加入这个列表。多个文件应由外层逐文件处理，不能用通配符把多个输入交给单次 CLI。安装 `entr` 与启动监听均不由本文授权。

## 9. CU 逐文件处理选定类型

```bash
set -euo pipefail
shopt -s nullglob
CU="https://<resource>.services.ai.azure.com/"
mkdir md_cu_new
for f in media/*; do
  [[ -f "$f" ]] || continue
  case "${f##*.}" in
    pdf|jpeg|mp4)
      out="md_cu_new/$(basename "$f").md"
      markitdown "$f" --use-cu --cu-endpoint "$CU" \
        --cu-file-types pdf,jpeg,mp4 -o "$out.partial"
      [[ -s "$out.partial" ]]
      mv -- "$out.partial" "$out"
      ;;
  esac
done
```

类型、analyzer、API 与服务能力需按实际部署核实；此例仅处理列出的后缀，其余不转换。完整 DI/CU 配置见 [Azure 示例](../azure/azure-backends.md)。

## 10. 同时显示和留存输出

```bash
set -euo pipefail
markitdown report.pdf | tee report.md
# 上一条无报错后，另行筛选标题；无匹配需独立解释。
grep -E '^#{1,6} ' report.md > headings.md
```

`tee` 会把完整正文送往终端并写盘，输出文件可能在失败时不完整，也可能覆盖旧文件。需要保密或原子落盘时采用受控文件输出与内容检查，不把管道退出零当质量验收。
