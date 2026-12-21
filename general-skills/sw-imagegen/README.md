# 图像生成与编辑

`sw-imagegen` 用于生成或编辑位图图像，例如照片、插图、产品图、网站主图、UI 样图、纹理、精灵图和透明背景素材。

## 它能做什么

- 根据提示词生成图片；
- 编辑一张或多张输入图片；
- 使用蒙版、透明背景、质量和尺寸参数；
- 从 JSONL 批量生成多个任务；
- 组织适合图像模型的提示词；
- 将结果写入项目或用户指定目录。

## 后端和依赖

当前 Skill 不假设宿主一定有内置图像生成工具。宿主明确提供兼容工具时，按宿主规则使用；需要本包 CLI 时，准备以下环境：

- Python 3.10 或更高版本；
- `openai` Python 包；
- 可访问 OpenAI API 的网络；
- 本地环境变量 `OPENAI_API_KEY`；
- 有效的 GPT Image 模型权限。

本包不会自动安装依赖、设置密钥、联网或调用 API。不要把 API 密钥粘贴到聊天中。

## 安装与调用

复制整个 `sw-imagegen/` 目录到 Claude Code 支持的用户级技能目录。直接调用脚本时，把 `<skill-root>` 替换为实际目录。

```text
/sw-imagegen 生成一张产品主图，先整理提示词，不调用 API。
/sw-imagegen 编辑这张图，只替换背景，保留主体和边缘。
/sw-imagegen 用 CLI 批量生成这些插图，输出到项目 assets 目录。
```

CLI 示例：

```bash
python "<skill-root>/scripts/image_gen.py" generate \
  --prompt "A clean product photo of a matte black ceramic mug" \
  --out outputs/imagegen/mug.png \
  --dry-run

python "<skill-root>/scripts/image_gen.py" edit \
  --image input.png \
  --prompt "Change only the background; keep the subject and edges unchanged" \
  --out outputs/imagegen/edited.png \
  --dry-run
```

`--dry-run` 不访问网络，也不需要 OpenAI 包；它只打印请求和输出路径。真实调用需要配置完整依赖。

## CLI 参数概览

| 命令 | 用途 |
|---|---|
| `generate` | 从提示词生成新图 |
| `edit` | 编辑一个或多个输入图 |
| `generate-batch` | 从 JSONL 文件并发生成多个任务 |

常用参数：

- `--prompt` 或 `--prompt-file`：提示词；两者不能同时使用；
- `--model`：默认 `gpt-image-1.5`；
- `--size`：`1024x1024`、`1536x1024`、`1024x1536` 或 `auto`；
- `--quality`：`low`、`medium`、`high` 或 `auto`；
- `--background`：`transparent`、`opaque` 或 `auto`；
- `--output-format`：`png`、`jpeg` 或 `webp`；
- `--output-compression`：JPEG/WebP 的 0–100 压缩值；
- `--image`：编辑目标，可重复传入；
- `--mask`：编辑蒙版；
- `--input-fidelity`：编辑输入保真度，`low` 或 `high`；
- `--out`：单个输出文件，默认 `outputs/imagegen/output.png`；
- `--out-dir` / `--output-dir`：输出目录，批量生成必须提供；
- `--force`：允许覆盖已有输出；
- `--dry-run`：只打印请求，不调用 API；
- `--downscale-max-dim`：额外生成缩小版本；
- `--no-augment`：关闭脚本的提示词字段增强。

## 输出和失败

默认最终文件放在当前工作目录的 `outputs/imagegen/` 下。项目资源应复制到项目实际引用的目录，不要只留在某个宿主私有目录。已有输出默认不覆盖；需要新版本时使用新文件名，或在明确授权后使用 `--force`。

失败时区分：缺少依赖、缺少 API Key、网络错误、输入图片不存在、参数不支持、输出文件冲突和 API 拒绝。脚本不会自动换模型、重试或修改用户提示词。

## 提示词原则

按“场景/背景 → 主体 → 细节 → 构图 → 光照/氛围 → 逐字文字 → 约束/避免项”组织提示词。编辑时重复不可改变项，例如：

```text
Change only the background; keep the product, silhouette, edges, lighting on the product, and label unchanged.
```

参考图要明确角色：编辑目标、风格参考、构图参考或合成素材。需要时读取 [references/prompting.md](references/prompting.md) 和 [references/sample-prompts.md](references/sample-prompts.md)。

## 相关技能

- `sw-canvas-design`：制作画布、排版、图层和静态视觉作品；
- `sw-frontend-design`：设计网页界面与视觉方向；
- `sw-imagegen`：生成和编辑位图文件。

本 README 的命令是示例，未在文档编写时调用 API 或生成图片。