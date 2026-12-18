# Docker 与 CI 集成示例

本文中的 Dockerfile、Bash、YAML 和 Make 片段均为未执行的教学资料。本包不附带镜像、构建上下文或流水线，也不要求为阅读资料安装 Docker、SDK 或其他工具。执行构建、依赖安装、服务调用及产物上传需沿用当前任务的明确授权。

## Docker 镜像入口

不要直接在技能包目录运行 `docker build .`。若需要新建镜像，应在另行准备的构建目录中保存明确的 Dockerfile；以下只展示一种以 `markitdown` 为入口的约定，不代表官方镜像：

```dockerfile
FROM python:3.12-slim
RUN pip install --no-cache-dir 'markitdown[pdf,docx,pptx,xlsx]'
ENTRYPOINT ["markitdown"]
```

镜像与依赖版本未锁定，仅作形态说明；实际集成需选择已核对的版本和许可。构建会拉取基础镜像、访问包索引、下载依赖并写入本机镜像与缓存；未传入文档不等于构建离线。

以下假设另行准备的目录为 `./converter-image`，其中只包含所需构建文件：

```bash
docker build -t markitdown-docs:local ./converter-image
```

该入口约定下，只向镜像追加输入和参数，不再重复写 `markitdown`：

```bash
# Bash 二进制 stdin；运行容器时禁用网络。
docker run --rm --network none -i markitdown-docs:local -x pdf \
  < ./input.pdf > ./output-new.md

# 分开挂载只读输入和可写输出，假设两个目录都已准备好。
docker run --rm --network none \
  -v "$PWD/data":/input:ro \
  -v "$PWD/out":/output \
  markitdown-docs:local /input/in.pdf -o /output/in.pdf.md
```

这是 Bash 路径写法；宿主系统、挂卷权限及 Docker 实际运行模式需核实。`--network none` 限制运行阶段网络，云 OCR、DI/CU 或其他联网转换器会因此不可用；不影响前面的构建下载。stdin 不保证低内存，输出路径可能被覆盖，shell 重定向也会在容器启动前创建或截断文件；先选新名称，失败时检查并保留诊断。

## GitHub Actions 步骤片段

这是已有 workflow 中的 `steps` 示例，假设已完成 checkout、Python 环境配置，且 `reports` 是已授权目录。未提供 workflow 触发器，不会由本次维护自动运行；GitLab CI 需使用其自己的语法，不能直接复制这段 YAML。

```yaml
- name: Prepare conversion dependencies
  run: pip install 'markitdown[pdf,docx,pptx,xlsx]'
- name: Convert reports
  shell: bash
  run: |
    set -euo pipefail
    shopt -s nullglob
    mkdir out
    count=0
    for f in reports/*; do
      [[ -f "$f" ]] || continue
      case "${f##*.}" in
        pdf|docx|pptx|xlsx)
          out="out/$(basename "$f").md"
          markitdown "$f" -o "$out.partial"
          [[ -s "$out.partial" ]]
          mv -- "$out.partial" "$out"
          count=$((count + 1))
          ;;
      esac
    done
    [[ "$count" -gt 0 ]] || { printf '没有候选文档\n' >&2; exit 2; }
- name: Upload converted Markdown
  uses: actions/upload-artifact@v4
  with:
    name: markdown-reports-pending-review
    path: out/
    if-no-files-found: error
    retention-days: 14
```

采用并运行该片段会产生以下实际副作用：

- runner 访问包索引并安装 Python 依赖；所用 action 本身也需要获取和执行。
- runner 读取候选文档，创建输出目录及 Markdown；转换器是否另有网络请求需按实际格式和配置核实。
- `upload-artifact` 把 `out/` 中的全文及相对路径发送到 GitHub 的 artifact 存储，按平台权限和保留策略提供访问；示例申请保留 14 天，受平台政策约束。CI 日志也可能保存文件名或错误诊断。

单次退出零且非空不证明转换内容完整，产物名称明确保留待检查含义。仅在已允许上传这些内容时使用上传步骤；只要求本地转换时省略该步骤。本次维护未安装依赖、运行流水线或上传产物。

## 与 Make 集成

以下 GNU Make 示例保留源扩展名，因此 `report.pdf` 和 `report.docx` 分别映射到不同文件。它按修改时间重建，可能替换已有输出；采用前需明确该目录的覆盖规则。输入目录保持只读，输出选择约定目录。

```make
MARKITDOWN ?= markitdown
OUTDIR ?= out
SRC := $(wildcard docs/*.pdf docs/*.docx)
OUT := $(patsubst docs/%,$(OUTDIR)/%.md,$(SRC))

.PHONY: all
all: $(OUT)

$(OUTDIR)/%.md: docs/%
	@mkdir -p "$(@D)"
	$(MARKITDOWN) "$<" -o "$@.partial"
	@test -s "$@.partial"
	@mv -- "$@.partial" "$@"
```

该映射不支持含空格的源文件名，也不提供版本/配置哈希、checkpoint 或内容验收。依赖、模型、配置发生变化不一定被文件时间规则察觉；需要保留批次时指定新的 `OUTDIR`。失败可能留下 `.partial`；中断或重新运行不得称作已恢复全部状态。更明确的每文件清单见 [批处理示例](../advanced/safe-batch-processing.md)。
