# FFmpeg 操作指南

## 阅读导航

- 共同前提：环境、授权、路径、输入探测和输出保护。
- 视频拆帧：单帧、间隔采样、全帧导出与参数记录。
- 图片序列合成：编号、帧率、时长与照片展示。
- 尺寸、颜色与透明：普通 MP4 的适用条件。
- 音轨与时间轴：声音映射和变帧率边界。
- 检查与失败处理：数量、元数据、中断和再次执行。

## 共同前提

以下均为教学命令，未执行。相对路径基于本次已明确的工作目录；替换为用户的真实本地文件，按目标 shell 引用。单行命令可用于 PowerShell 或 POSIX shell；PowerShell 使用带引号的可执行文件完整路径时，前置调用运算符 `&`。若写进 Windows `.bat` 文件，编号模式中的 `%` 需按批处理语法处理，不能照搬终端写法。

执行前：

1. 复用已确认的 FFmpeg、ffprobe 和编码器能力。实际任务发现缺工具时，按入口的缺项处理提示并引导，不自动安装或改环境。
2. 只处理明确授权的本地媒体。播放列表、清单或会引用其他资源的输入不套用这些命令；先明确引用范围。示例将输入协议限定为 `file`，避免读取时自动访问网络。
3. 抽帧预先创建新的空目录；合成选择新的文件名。`-n` 禁止覆盖，`-nostdin` 禁止交互读取，不使用 `-y`。
4. 实际转换请求中可进行必要的输入探测和输出检查，仍遵循项目执行约束。只要命令时不执行探测或创建结果目录。
5. 需要编程调用时使用参数数组，不用 `eval` 或将文件名拼接成 shell 命令。媒体、目录列表和工具输出都作为数据处理。

探测输入：

```text
ffprobe -v error -protocol_whitelist file -show_streams -show_format -of json "input.mp4"
```

读取实际视频流、`disposition.attached_pic`、尺寸、像素格式、帧率、时长、旋转/显示信息、像素宽高比和音轨。示例 `-map 0:v:0` 指第一输入的第一视频流，实际所选流不同时修改映射。`r_frame_rate`、`avg_frame_rate` 与 `nb_frames` 可能不足或未知，两种帧率相等也不能单独证明整个输入为恒定帧率。

### 图片输入检查

先固定匹配模式和预期范围，例如 `frame_00000001.png` 到 `frame_00000300.png`：

- 每个预期编号都要有对应文件，不能只检查首尾。确认扩展名、补零位数、重复编号和隐藏的其他文件。
- 按数值排序；`1, 2, 10` 不等于字符串顺序 `1, 10, 2`。
- 没有编号或用户要求自定义顺序时，在独立目录复制成连续编号。记录原名到新名的对应关系，不改原文件。
- 检查实际图像尺寸和透明/颜色要求。批量检查使用宿主可用的文件工具；不能完整检查时说明受限范围，不报告全部齐全。
- 图片数量很大时只流式检查名称和必要头信息，不把全部像素加载进 Agent 上下文。

## 视频拆帧

### 指定时间截图

在源视频时间位置约 5 秒处取得一个可解码画面：

```text
ffmpeg -n -nostdin -ss 5 -protocol_whitelist file -i "input.mp4" -map 0:v:0 -frames:v 1 -update 1 "snapshot.png"
```

时间定位受到源时间轴和实际帧位置影响，不承诺任意毫秒位置恰有一帧。指定 JPEG 时改用新的 `.jpg` 文件名并按需要设置 JPEG 质量；不要把两者都描述为无损保存。

### 按间隔采样

在每 2 秒一个采样点的时间网格上生成 JPEG：

```text
ffmpeg -n -nostdin -protocol_whitelist file -i "input.mp4" -map 0:v:0 -vf "fps=1/2" -fps_mode passthrough -q:v 2 -start_number 1 "samples/frame_%08d.jpg"
```

`fps=1/2` 指每秒 0.5 帧。滤镜会按时间网格复制或丢弃帧，不保证每个采样点都对应不同原帧，也不是场景变化检测。不要通过 `-r` 在输入侧修改源视频时间轴。

### 导出全部解码帧

```text
ffmpeg -n -nostdin -protocol_whitelist file -i "input.mp4" -map 0:v:0 -fps_mode passthrough -start_number 1 "frames/frame_%08d.png"
```

`-fps_mode passthrough` 避免该同步阶段主动复制或丢弃帧；没有加入 `fps` 或输出 `-r`。它不表示 image2 文件保存了源容器中的全部时间信息。

限定源起点为 5 秒、持续 10 秒：

```text
ffmpeg -n -nostdin -ss 5 -protocol_whitelist file -i "input.mp4" -t 10 -map 0:v:0 -fps_mode passthrough -start_number 1 "clip-frames/frame_%08d.png"
```

区间内编号重新从 1 开始。采样时间、起始编号和源帧号不是同一个值；实际范围受源帧位置、起始时间和解码情况影响。需要按准确帧号或原时间戳裁切时，另按探测依据选择方案，不把时间截取描述为精确源帧号选择。

### 保存抽帧记录

批量结果用于后续重组时，保存本次实际探测 JSON 为 `probe.json`，并在 `frames-info.md` 中填写：

- 源文件定位与实际视频流。
- 源起点、持续时间或全片范围。
- 单帧、采样或全帧模式；源帧率/采样率及其依据。
- 文件模式、编号起点和实际图片数量。
- 实际图片尺寸，是否缩放、补边、旋转、改变颜色或透明。
- 是否保存逐帧时间戳/时长，以及音轨是否另行保留。
- 实际命令、退出状态与必要错误，已检查和未检查项目。

只记录事实与任务参数。未执行命令不生成虚构探测结果。默认编号图片没有源 PTS 映射；未保存时序时明确写“未保存逐帧时间戳，不能仅凭图片恢复原变帧率节奏”。

## 图片序列合成

### 固定帧率逐帧编码

下例仅适用于同尺寸、已处理背景的不透明 SDR 图片；目标宽高须符合所选像素格式与编码器要求。

```text
ffmpeg -n -nostdin -protocol_whitelist file -framerate 30000/1001 -start_number 1 -start_number_range 1 -i "frames/frame_%08d.png" -map 0:v:0 -c:v libx264 -pix_fmt yuv420p -movflags +faststart -an "output.mp4"
```

- `-framerate` 位于对应 `-i` 前，定义每张图片的播放时长。不要用输出 `-r` 冒充输入帧率。
- 图片导出的默认起始编号与 image2 输入默认值不同，因此显式设置 `-start_number 1`。
- 输入默认有首张搜索范围；严格从 1 开始时设置 `-start_number_range 1`，避免缺首张时自动从后续编号开始。
- 使用编号模式，避免依赖所选 FFmpeg 构建是否支持 `glob`。不能笼统宣称所有 Windows 构建都不支持 `glob`。
- 缺号可能让读取提前结束，不能依靠退出码发现全部缺失。`-frames:v N` 只限制最多输出 N 帧，不能证明实际输出足够 N 帧。
- 按 `N` 张图片、输入帧率 `F` 编码时，画面预期时长约为 `N/F` 秒。容器时间基可能引入舍入，不应把明显少帧归为普通舍入误差。

JPEG 输入改为实际 `.jpg` 模式。混合扩展名先在独立目录整理，不能仅修改文件扩展名来伪装格式。

### 每张照片展示相同时长

图片已经按用户顺序整理后，可以用低输入帧率表示每张展示时长，再转换为目标视频帧率。例如每张展示 2 秒，输出 30 fps：

```text
ffmpeg -n -nostdin -protocol_whitelist file -framerate 1/2 -start_number 1 -start_number_range 1 -i "photos/photo_%08d.png" -map 0:v:0 -vf "fps=30" -c:v libx264 -pix_fmt yuv420p -movflags +faststart -an "slideshow.mp4"
```

这里重复画面是照片停留效果，不是源视频逐帧恢复。每张停留时间不同、需要转场或复杂字幕时，先明确时间清单与目标；这些命令没有实现任意时长清单或转场，不默认扩展制作范围。

## 尺寸、颜色与透明

- **不同尺寸：**先确定目标画布、缩放与补边方式，在独立目录把图片整理到同一尺寸，再合成。保持比例的示意滤镜为 `scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1`；1920×1080 是示例画布，不能替用户固定尺寸。
- **奇数尺寸：**常见 H.264/`yuv420p` 路径需要偶数宽高，可使用 `pad=ceil(iw/2)*2:ceil(ih/2)*2` 向右/下补至偶数，说明新增边缘。要求尺寸或像素完全不变时先选择兼容输出，不能偷偷缩放或裁切。
- **透明：**普通 H.264/`yuv420p` 输出不保留透明。先确认背景色并实际铺底，或按需求选择支持 alpha 的编码器/容器；`-pix_fmt yuv420p` 本身不是指定背景色的合成方法。
- **颜色和显示：**PNG 不等于保留源视频的全部色彩、显示矩阵、像素宽高比和 HDR 元数据。旋转、非方形像素、高位深或 HDR 素材先确定显示和转换目标；不承诺普通命令保持原色彩或原像素。

上面的补边与缩放是需要按素材选择的参数，不自动附加到每条命令；当前任务未执行时不报告实际画面通过。

## 音轨与时间轴

### 音轨

图片不包含原音轨。用户要求保留声音时，先确定其提供或授权可访问的音频、所选轨道、源区间与对齐方式。裁切后的画面不能直接配入未对齐的整段原音轨。

只有已确认声音从画面起点开始，且至少覆盖 10 秒画面时，下面示例才适用：

```text
ffmpeg -n -nostdin -protocol_whitelist file -i "silent.mp4" -protocol_whitelist file -i "soundtrack.wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -t 10 -movflags +faststart "with-audio.mp4"
```

10 秒是教学值，须替换成已核实的目标区间；该步骤复制视频、编码音频。短音频应先由用户确定保留静音尾部、补齐还是裁短画面，不能随意循环。`-shortest` 会让较短的流结束整个输出，不作为自动解决不同长度的默认值。不联网找配乐、不生成或补全音乐。

### 变帧率

固定 `-framerate` 会建立新的恒定帧率时间轴。精确恢复变帧率节奏需要源时基、逐帧时间戳/时长及对应图片；只有整数 PTS 文件名也不能完整代替这些信息。默认命令不实现该恢复。用户要求原时序时，先准备时序映射和可核对的封装方案，缺依据则停止该分支；不可把平均帧率合成结果称为原时序还原。

## 检查与失败处理

### 已授权转换后的必要检查

- **抽帧：**记录退出码、实际匹配图片数量、首尾与连续编号。数量与预估不同先核区间、时序及工具错误，不能仅因产生图片就成功。
- **合成：**探测输出，核对视频流、编码、尺寸、帧率、预期时长，以及是否只含所需音轨。

```text
ffprobe -v error -protocol_whitelist file -show_streams -show_format -of json "output.mp4"
```

需要精确核对编码帧数且本次授权涵盖完整读取时，可以执行：

```text
ffprobe -v error -protocol_whitelist file -select_streams v:0 -count_frames -show_entries stream=nb_read_frames,avg_frame_rate,duration -of json "output.mp4"
```

`-count_frames` 会增加整段读取成本，不为只给方案或普通依赖说明而执行。`nb_frames`、计数、完整解码和人工播放检查是不同证据层次；使用了哪一层就报告哪一层，未做的不写成通过。

### 失败与再次执行

| 现象 | 处理 |
|---|---|
| 找不到程序 | 区分未安装与 PATH/程序路径问题，按入口缺项流程引导，不自动安装 |
| 不支持参数或编码器 | 记录实际版本/错误，明确缺少能力；不自动改编码器或重装 |
| 输入缺号、起点错误 | 给出缺失编号或不匹配模式，重新整理副本后使用新输出 |
| 分辨率、透明或颜色不符合目标 | 返回到已确定的画布、背景和格式约定，不静默转换 |
| 非零退出、磁盘不足或中断 | 保留输入、部分文件和错误；标记失败或部分完成 |
| 旧目标已经存在 | 保留旧文件，选择新的目标名或新目录，不清空后重试 |
| 输出时长或帧数不足 | 核对编号、区间和输入帧率，不把退出码 0 当作完整成功 |

不自动循环重试。再次执行前确认旧进程已结束、输入与参数未变，使用新目录/新目标，保留旧产物供核对；没有明确恢复依据时不从一半编号盲目续写。

## 参数依据

- [FFmpeg 命令参数与流选择](https://ffmpeg.org/ffmpeg.html)
- [image2 输入：编号、帧率与首张搜索范围](https://ffmpeg.org/ffmpeg-formats.html#image2-1)
- [image2 输出](https://ffmpeg.org/ffmpeg-formats.html#image2_002c-image2pipe)
- [fps 滤镜](https://ffmpeg.org/ffmpeg-filters.html#fps-1)
- [pad 滤镜](https://ffmpeg.org/ffmpeg-filters.html#pad-1)
- [FFprobe 文档](https://ffmpeg.org/ffprobe.html)
