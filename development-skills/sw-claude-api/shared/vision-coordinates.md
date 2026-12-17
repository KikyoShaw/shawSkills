<a id="image-coordinates-and-resizing"></a>
# 图像坐标与缩放

代码需要使用 Claude 返回的边界框、点击位置、UI 元素坐标，或确认模型实际处理尺寸时，阅读本页。

坐标以**模型处理的图像**左上角为原点，单位为像素。未超过限制时与原图一一对应；超限图先缩小，返回坐标须换算回原图。

| 档位 | 模型 | 最长边上限 | 视觉 token 上限 |
|---|---|---|---|
| 高分辨率 | Claude 4.7 及后续模型 | 2576 px | 4784 |
| 标准 | 其他模型 | 1568 px | 1568 |

视觉 token 为 `ceil(width / 28) * ceil(height / 28)`。Claude 保持比例，取同时满足边长和 token 限制的最大尺寸。照片和截图通常由 token 上限决定，不能只把最长边缩到上限：标准档的 1920x1080 截图会变为 1456x819，而非 1568x882；1075x1520 扫描图虽两边都小于 1568，也会缩为 924x1307。

```python
import math

def resized_size(width, height, max_edge, max_tokens):
    """The size Claude resizes an image to, before padding. When porting, keep
    Python's round(), which sends exact halves to the even neighbor, as the API does."""
    def fits(w, h):
        return (math.ceil(w / 28) * 28 <= max_edge and math.ceil(h / 28) * 28 <= max_edge
                and math.ceil(w / 28) * math.ceil(h / 28) <= max_tokens)
    if fits(width, height):
        return width, height
    if height > width:
        h, w = resized_size(height, width, max_edge, max_tokens)
        return w, h
    aspect = width / height
    lo, hi = 1, width  # lo always fits; hi never fits
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if fits(mid, max(round(mid / aspect), 1)):
            lo = mid
        else:
            hi = mid
    return lo, max(round(lo / aspect), 1)
```

移植代码时保留 Python `round()` 的“正好一半取偶数”规则，与 API 对齐。

- **优先发送前缩放**：按 `resized_size` 的结果发送，在该图上直接使用坐标。标注原图时再按下一条换算。
- **回算坐标**：先将 x、y 限制在缩后宽高内，再计算 `x_original = x * original_width / resized_width`，y 同理。必须用实际调用模型的档位，选错会使所有坐标发生静默偏移。
- **Padding**：Claude 在右侧和下侧补齐到 28 的倍数，原点不动；不要用补齐后尺寸作分母，也不要自行补边。
- **明确要求像素**：提示词请求绝对像素坐标；模型不擅长 0–1000 等归一化坐标，应由应用换算。
- **将隐式缩放变成显式错误**：图像块设置 `"transformations": {"oversized_image": "error"}`，需要缩放时会返回带可接受尺寸的 400。
- **Computer use／browser use**：`computer_toolset_20260801`、`browser_toolset_20260801` 的超限截图作为 `tool_result` 返回时会被拒绝，不会缩放；旧版 computer tool 仍按普通图像缩放。两种情况都应先缩图，再将坐标换算回屏幕。
- **PDF**：服务端栅格化尺寸不可控，坐标不能可靠映回原页；需要坐标时自行将页渲染成图像。

完整官方指南：`https://platform.claude.com/docs/en/build-with-claude/vision-coordinates.md`
