# CLI 参考

本文件说明 `scripts/image_gen.py` 的 Shaw 可移植 CLI。它只在用户明确选择 CLI 后端并准备好 OpenAI API 环境时使用。

## 前提

真实 API 调用需要 Python 3.10+、`openai` Python 包、网络和 `OPENAI_API_KEY`。脚本不会自动安装依赖或设置密钥。`--dry-run` 不访问网络，也不需要 `openai` 包。

```text
python "<skill-root>/scripts/image_gen.py" generate --prompt "Test" --out outputs/imagegen/test.png --dry-run
```

## 子命令

- `generate`：根据提示词生成新图；
- `edit`：编辑一个或多个输入图片；
- `generate-batch`：读取 JSONL 并发执行多个任务。

## 常用参数

```text
--model MODEL
--prompt TEXT | --prompt-file PATH
--n 1..10
--size 1024x1024|1536x1024|1024x1536|auto
--quality low|medium|high|auto
--background transparent|opaque|auto
--output-format png|jpeg|webp
--output-compression 0..100
--moderation VALUE
--out PATH
--out-dir DIR / --output-dir DIR
--force
--dry-run
--augment / --no-augment
--downscale-max-dim N
--downscale-suffix SUFFIX
```

编辑额外支持：

```text
--image PATH       可重复传入
--mask PATH
--input-fidelity low|high
```

批量额外支持：

```text
--input PROMPTS.jsonl
--concurrency N
--max-attempts N
--fail-fast
--output-dir DIR
```

`generate-batch` 每行是一个 JSON 对象，任务级字段可以覆盖提示词、模型、尺寸、质量、背景、输出格式和输出文件名。批量输出目录必须明确指定。

## 输出

默认单图路径为 `outputs/imagegen/output.png`，相对当前工作目录解析。`--out` 可以指定文件，`--out-dir` 和 `--output-dir` 可以指定目录。脚本默认不覆盖已有文件；只有明确传入 `--force` 才允许覆盖。

`--downscale-max-dim` 会在原图之外生成一个带 `-web` 后缀的缩小副本。透明背景只能配合 PNG 或 WebP。尺寸和质量越高，通常需要更多时间和费用；未运行时不承诺具体耗时或成本。

## 提示词字段

脚本可将以下字段整理进提示词：

```text
--use-case
--scene
--subject
--style
--composition
--lighting
--palette
--materials
--text
--constraints
--negative
```

字段增强默认开启；需要完全使用原始提示词时传 `--no-augment`。图像中的文字应放在 `--text` 或提示词中，并要求逐字渲染；生成后仍需人工检查。