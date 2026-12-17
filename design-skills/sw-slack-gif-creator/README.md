# Slack GIF 制作技能使用说明

本包提供 GIF 的逐帧构建、Pillow 绘制、缓动、常用图形辅助和 Slack 尺寸检查工具。它不包含预制图形、Emoji 字体、素材下载器或命令行入口；动作逻辑和素材处理由调用方编写。

## 安装与调用

复制整个 `sw-slack-gif-creator` 目录到宿主支持的技能目录，保留 `core/`、`requirements.txt` 和 `LICENSE.txt`。Claude Code 通常使用用户级 `~/.claude/skills/`；运行 Python 时把技能根目录作为当前目录，或按环境将其加入 `sys.path`，这样 `from core...` 才能找到包。

```text
/sw-slack-gif-creator 制作一个循环弹跳的 Slack Emoji，128×128，只编写源码，先不运行。
/sw-slack-gif-creator 用这张图片制作两秒的轻微摆动 GIF，保留主体和背景。
```

## 资源与依赖

| 资源 | 用途 |
|---|---|
| SKILL.md | 任务范围、调用顺序、参数边界、优化和交付约定 |
| core/gif_builder.py | `GIFBuilder`：添加帧、去重、量化、Emoji 优化和保存 |
| core/validators.py | `validate_gif` 与 `is_slack_ready`：检查真实 GIF 格式与用途尺寸，返回体积及帧时长详情 |
| core/easing.py | 插值、缓动、弧线和挤压拉伸辅助 |
| core/frame_composer.py | RGB 空白帧、渐变、圆、星形和文字辅助 |
| references/animation-design.md | 动作、循环、逐帧绘制和体积取舍的方法 |
| requirements.txt | Pillow≥10.0.0、imageio≥2.31.0、imageio-ffmpeg≥0.4.9、numpy≥1.24.0 |
| LICENSE.txt | Apache 2.0 许可与适用版权声明 |

代码使用 Python 3.10 或更高版本的联合类型语法。四个 core 模块没有 `__main__`、CLI 或自动生成示例；代码块需要由调用方显式执行，不能为了查看帮助而运行模块。`imageio-ffmpeg` 当前未被 core 直接调用，但按 requirements 保留；不因未直接导入就自行删除依赖。

依赖安装、GIF 生成、检查和播放预览需要当前任务的明确授权。本包不自动安装依赖、下载字体或素材、启动服务、上传 Slack 或发送消息。

## Slack 用途建议

| 用途 | 建议尺寸 | 其他建议 |
|---|---:|---|
| Emoji GIF | 128×128；检查器接受 64～128 的正方形 | 48 色、10～30 FPS、通常不超过 3 秒 |
| 消息 GIF | 480×480；检查器接受短边 320～640 且长短比不超过 2 | 按主体细节和文件体积选择颜色与帧率 |

这些是制作和包内检查的建议。`validate_gif()` 先确认文件可读且实际格式为 GIF，再按用途判断尺寸：Emoji 模式要求正方形且边长 64～128；消息模式要求短边 320～640、长短比不超过 2。帧率、帧数、时长与体积不参与通过判定；超过 5 MiB 只在详细模式下提示。它不会请求 Slack 或判断当前平台策略，检查通过不能代替实际接收或视觉效果观察。

## 核心调用

### 构建与保存 GIF

下面是完整的教学函数，未实际执行。调用时传入真实技能目录和一个新的 GIF 绝对路径；输出父目录须已存在。它生成名义上两秒、128×128、10 FPS 的周期动作，显式关闭会改变时长的抽帧与去重选项。实际编码和播放结果仍需按授权观察。

```python
from pathlib import Path
import math
import sys


def create_bouncing_dot(skill_root, output_path):
    skill_root = Path(skill_root).resolve()
    output_path = Path(output_path).resolve()
    if not (skill_root / "core" / "gif_builder.py").is_file():
        raise FileNotFoundError(skill_root / "core" / "gif_builder.py")
    if not output_path.parent.is_dir():
        raise FileNotFoundError(output_path.parent)
    if output_path.exists():
        raise FileExistsError(output_path)

    if str(skill_root) not in sys.path:
        sys.path.insert(0, str(skill_root))
    from PIL import Image, ImageDraw
    from core.gif_builder import GIFBuilder

    builder = GIFBuilder(width=128, height=128, fps=10)
    try:
        for i in range(20):
            frame = Image.new("RGB", (128, 128), (255, 255, 255))
            draw = ImageDraw.Draw(frame)
            y = 64 + 24 * math.sin(2 * math.pi * i / 20)
            draw.ellipse(
                (48, y - 16, 80, y + 16),
                fill=(36, 112, 220), outline=(18, 64, 130), width=2,
            )
            builder.add_frame(frame)
        return builder.save(
            str(output_path),
            num_colors=48,
            optimize_for_emoji=False,
            remove_duplicates=False,
        )
    finally:
        builder.clear()
```

模块搜索路径只针对当前 Python 进程；建议在本次独立生成环境中使用，避免与已导入的其他同名 `core` 包混淆。该示例的存在性检查不是原子写入或回滚机制，构建器的真实写入行为如下。

`GIFBuilder(width=480, height=480, fps=15)` 是默认构造值。宽高应为正数，帧率应大于 0。`add_frame(frame)` 和 `add_frames(frames)` 接受 Pillow 图像或可靠的 `uint8`、H×W×3 数组，转为 RGB；尺寸不同会用 LANCZOS 强制拉伸。同尺寸数组可能保留原数组引用，不要在加入后继续修改它。批量加入中途失败时，已经加入的帧会留在构建器中。

`save(output_path, num_colors=128, optimize_for_emoji=False, remove_duplicates=False)` 返回包含 `path`、`size_kb`、`size_mb`、`dimensions`、`frame_count`、`fps`、`duration_seconds` 和 `colors` 的字典。它会直接写目标路径，可能覆盖已有文件，不创建父目录，也没有原子写入或回滚；先准备父目录和安全的新文件名。空帧会抛出 `ValueError`。

每帧保存的名义时长为 `1000 / fps` 毫秒，循环值为 0。返回信息中的帧数和时长是编码前按构建器状态计算的统计值，变帧时不能替代对实际播放的观察。

输入 RGBA 会转成 RGB，透明度不会保留。需要透明效果时，先把图像合成到明确背景，再添加到构建器；不要把 RGBA 输入直接描述成保留透明 GIF。

### Emoji 优化和去重

`optimize_for_emoji=True` 会在任意一边大于 128 时把尺寸都改为 128，并将颜色上限设为 48；超过 12 帧时按 `max(1, n // 12)` 取样，FPS 保持不变。因此它可能改变尺寸、帧数和动画时长，不能用作只压缩文件体积的无副作用开关。小于或等于 128 的非正方形不会自动变成正方形。

`remove_duplicates=True` 会先比较相邻保留帧并移除重复帧；默认阈值为 `0.9995`。去帧和 Emoji 抽帧都不补偿原时长。若必须保留两秒等指定时长，先计算目标帧数或逐帧编码时长，再决定是否使用这些选项。

Emoji 抽帧不保证严格限制到 12 帧，例如 13～23 帧的步长仍为 1；实际删除帧后会缩短时长。调用 `save()` 的去重和 Emoji 优化可能直接修改构建器状态；之后继续生成时先核对帧和尺寸，必要时新建构建器。保存后不会自动调用 `validate_gif()`，超过 1 MiB 的提示也不是校验通过或失败结果。

`deduplicate_frames(threshold=.9995)` 返回删除的数量并直接修改 `frames`；`optimize_colors(num_colors=128, use_global_palette=True)` 返回 RGB 数组，不替换构建器当前帧；`clear()` 只清除帧，不重置宽高或 FPS。保存后构建器仍持有帧，量化和编码期间还会创建临时数组；应结合尺寸、帧数与副本数量控制峰值内存。

### 校验 GIF

```python
from core.validators import validate_gif

passes, details = validate_gif("out.gif", is_emoji=True, verbose=True)
if not passes:
    raise ValueError(details)
```

`is_slack_ready(path, is_emoji=True, verbose=True)` 直接返回前一个函数的布尔结果。两个入口都默认使用 Emoji 模式；构建器默认 480×480，因此消息 GIF 检查时应显式传入 `is_emoji=False`。文件不存在、无法读取或实际格式不是 GIF 时，`validate_gif()` 返回 `False` 和错误详情，不能只用扩展名判断格式。

检查器逐帧累计已编码的时长元数据，`fps` 为帧数除以总时长所得的平均值，不代表变帧时长 GIF 恒定速率播放。任一帧缺少时长元数据时，`duration_seconds` 和 `fps` 为 `None`；已知总时长为 0 时 FPS 为 0。这些是元数据统计，不是浏览器或 Slack 的实际播放观测。

### 缓动和绘制辅助

以下片段展示单帧的位置与绘制，`i` 是当前帧序号，`num_frames` 至少为 2；它不包含组帧和保存步骤，未实际执行。

```python
from core.easing import interpolate
from core.frame_composer import create_gradient_background, draw_circle

frame = create_gradient_background(128, 128, (20, 30, 60), (80, 120, 180))
t = i / (num_frames - 1)
y = interpolate(18, 96, t, easing="ease_out")
draw_circle(frame, (64, y), 12, fill_color=(255, 220, 80))
```

`get_easing(name="linear")` 返回缓动函数，未知名称回退为 linear；`interpolate(start, end, t, easing="linear")` 返回插值。`t` 不会自动限制在 0～1，elastic 和 back 可能越界。`create_blank_frame` 与 `create_gradient_background` 返回 RGB 图像；`draw_circle`、`draw_star` 和 `draw_text` 原地修改并返回帧。`draw_text` 使用默认字体，不保证中文或 Emoji。绘制辅助函数不负责把帧加入 GIF 或保存文件。

`apply_squash_stretch(base_scale, intensity, direction="vertical")` 返回两个方向的缩放量，可选 horizontal 或 both；`calculate_arc_motion(start, end, height, t)` 返回弧线位置，正的 height 使轨迹向上。按主体边界选择范围，不假定缓动结果一定留在画布内。

渐变按 `y / height` 采样，末行通常尚未到达 bottom_color；`draw_star` 的 size 表示外半径。需要不同文字字体或复杂图形时，使用 Pillow 的实际接口处理，不给现有辅助函数添加其不支持的参数。

## 动画与交付边界

先设计一个主动作，再决定帧数和时长。抖动、呼吸、弹跳、旋转、淡入淡出、滑动、缩放和粒子爆发的计算方式见 [references/animation-design.md](references/animation-design.md)。把最后一帧到第一帧作为一次真实过渡检查；有意停留、渐变、透明背景和文字排版都需按最终尺寸观察。

用户上传图片时，先确认是直接使用还是仅作灵感参考；没有素材时用 Pillow 基元原创绘制。不要依赖 Emoji 字体或假定包内已有图形。生成、检查、播放和 Slack 实际接收是不同阶段，交付时分别说明。

## 失败与续接

- 依赖、素材或字体缺失时，交付动作方案或源码并列明缺项，不自动替换或安装。
- 编码或检查失败时保留输入、脚本和已完成结果；不把空白、损坏或部分写出文件当作成品。
- 目标已存在时先读或检查归属，使用新文件名或沿用明确的覆盖授权；工具写出失败不代表可以安全重试。
- 体积仍超预算时报告实际结果和可选取舍，不编造压缩比例；尺寸、颜色、帧率或时长的改变要明确列出。

## 许可

本包使用 [Apache 2.0 许可](LICENSE.txt)。Pillow、imageio、numpy、字体、用户上传素材及其他外部资源按各自许可处理；技能包的许可证不替代它们的授权。分发修改后的代码时保留适用声明并标记实际变更。

交付时说明：用途模式、尺寸、帧率、帧数、时长、颜色数、优化选项、检查结果和是否观察实际播放。未运行时只交付源码与调用条件，不声称已经生成或上传 GIF。
