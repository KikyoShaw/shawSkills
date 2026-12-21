# GPT Image API 参考

本文件仅用于 `scripts/image_gen.py` CLI 后端。它不描述当前宿主是否提供内置图像生成工具，也不把 CLI 参数当成内置工具参数。

## 接口

- 生成：OpenAI Images generations API；
- 编辑：OpenAI Images edits API；
- 脚本接收 Base64 图片结果并写入本地文件。

## 主要参数

- `prompt`：图像提示词；
- `model`：GPT Image 模型，默认 `gpt-image-1.5`；
- `n`：生成数量，1–10；
- `size`：`1024x1024`、`1536x1024`、`1024x1536` 或 `auto`；
- `quality`：`low`、`medium`、`high` 或 `auto`；
- `background`：`transparent`、`opaque` 或 `auto`；
- `output_format`：`png`、`jpeg` 或 `webp`；
- `output_compression`：JPEG/WebP 的 0–100 压缩值；
- `moderation`：按实际模型支持情况传递。

## 编辑参数

- `image`：一张或多张输入图；
- `mask`：可选蒙版；
- `input_fidelity`：`low` 或 `high`。

输入图片和蒙版需要存在且小于脚本规定的大小限制。蒙版是提示引导的编辑区域，不保证像素级精确边界；高保真和高质量通常增加输入量、耗时或费用。

## 运行限制

模型、参数、账户权限、内容审核和服务端限制可能变化。遇到不支持的参数，应根据实际错误人工调整，不自动换模型或修改用户意图。API Key 只从本地环境读取，不写进提示词、JSONL、日志或输出文件。