---
name: sw-imagegen
description: >-
  当用户需要生成或编辑位图图像时使用，例如照片、插图、产品样图、网站主图、UI样图、纹理、精灵图、透明背景素材或多张视觉变体。
  先判断是生成新图还是编辑现有图，整理主体、构图、风格、准确文字和不可改变项，再选择当前宿主明确提供的图像生成工具，
  或在用户明确同意并准备好 OpenAI API 环境时调用随包 CLI。支持 GPT Image 的单图生成、图片编辑和 JSONL 批量生成；不把 SVG、HTML/CSS、
  原生矢量图标或画布排版当作图像生成。缺少 API 密钥、网络、Python 包或宿主图像工具时说明缺项，不自动安装、联网、调用或覆盖已有资源。
---

# 图像生成与编辑

生成或编辑位图资源，并把选定结果保存到用户指定或项目约定的位置。提示词、API 调用、生成结果和项目资源引用分别说明；Skill 本身不会因为被加载就调用模型。

## 快速开始

```text
/sw-imagegen 生成一张适合网站首页的产品主图，先整理提示词，不调用 API。
/sw-imagegen 编辑这张图片，只替换背景，保留主体和边缘不变。
/sw-imagegen 使用 CLI 生成三张插图，输出到项目的 assets 目录。
```

## 先选执行后端

本技能不假设当前宿主一定有内置 `image_gen` 工具：

1. 如果当前宿主明确提供兼容的原生图像生成工具，按宿主的工具规则使用；不要把 CLI 参数冒充原生工具参数。
2. 如果用户明确要求使用本包 CLI，或当前宿主没有可用的原生工具，在用户已准备好环境后使用 `scripts/image_gen.py`。
3. 原生工具失败时不自动切换到 OpenAI CLI。说明回退方案需要网络、`OPENAI_API_KEY` 和 Python 依赖，等待用户明确选择。

CLI 后端需要 Python 3.10+、`openai` Python 包、OpenAI 网络访问和 `OPENAI_API_KEY`。缺少依赖或凭据时停止并给出准备方式，不自动安装或索要聊天中的完整密钥。

## 按任务读取资料

- 使用 CLI 参数、批量生成、输出路径或失败处理前，读取 [CLI 参考](references/cli.md)。
- 需要核对 GPT Image 参数、编辑输入、蒙版或透明背景时，读取 [API 参考](references/image-api.md)。
- 需要整理复杂提示词或反复编辑时，读取 [提示词原则](references/prompting.md)。
- 需要可复制的生成、编辑或产品图示例时，读取 [示例](references/sample-prompts.md)。

## 工作流程

1. 明确输出是新图、编辑图还是多张变体，以及最终用途和保存位置。
2. 对输入图逐张标注角色：编辑目标、风格参考、构图参考或合成素材。
3. 整理场景、主体、风格/媒介、构图、光照、颜色、材质、逐字文字和避免项。
4. 编辑任务明确写出不变量，例如“只改背景，主体和边缘保持不变”。
5. 先确认执行后端、依赖和用户授权，再调用工具或 CLI。
6. 检查主体、风格、构图、文字准确性和不可改变项；需要迭代时每次只做一个有针对性的调整。
7. 项目资源复制到项目目录或用户指定位置，不能只保存在宿主私有目录。默认不覆盖已有文件，使用新文件名或明确的 `--force`。
8. 交付最终路径、使用的后端、关键提示词、输入图角色和未验证项；未调用 API 不报告生成成功。

## CLI 基本用法

脚本位于 `scripts/image_gen.py`，默认输出到当前工作目录的 `outputs/imagegen/`。`--out` 指定单个输出文件，`--out-dir` 和 `--output-dir` 都可指定输出目录。

```text
python "<skill-root>/scripts/image_gen.py" generate \
  --prompt "A clean product photo of a matte black ceramic mug" \
  --out outputs/imagegen/mug.png \
  --dry-run

python "<skill-root>/scripts/image_gen.py" edit \
  --image input.png \
  --prompt "Change only the background to a warm sunset gradient; keep the subject and edges unchanged" \
  --out outputs/imagegen/edited.png \
  --dry-run

python "<skill-root>/scripts/image_gen.py" generate-batch \
  --input prompts.jsonl \
  --output-dir outputs/imagegen/batch \
  --dry-run
```

`--dry-run`只构造并打印请求，不调用 API；真实调用仍需要网络、API 密钥和 Python 包。批量输入是 JSONL，每行一个任务；输出目录由 `--output-dir` 或 `--out-dir` 指定。

## 能力边界

- 本技能生成的是位图资源，不负责把 SVG、图标、徽标体系或 HTML/CSS 视觉效果改成图片。
- 模型可能无法准确渲染复杂文字、精确几何关系或品牌标识；需要逐字文字时在提示词中明确要求并检查结果。
- 生成质量、耗时、成本、模型可用性、内容审核和 API 限额取决于实际后端与账户，源码或示例不能替代运行验证。
- 参考图、编辑和蒙版需要真实输入文件；不能把路径存在当成图片已读或编辑已成功。
- `sw-canvas-design` 负责画布布局、图层和资产放置；视觉设计技能负责风格方向与评审；本技能只负责位图生成和文件交付。

## 失败与安全边界

将缺少依赖、密钥、网络、输入图片、模型参数不支持、API 错误、输出冲突和内容审核拒绝分别说明。失败不自动重试、换模型、修改提示词或覆盖目标文件。API 密钥只从本地环境读取，不写入日志、提示词、JSONL 或交付内容。

## 许可

本包的 CLI 和参考资料随附 [Apache 2.0 许可](LICENSE.txt)。OpenAI API、模型和生成内容按其实际服务条款使用。 
