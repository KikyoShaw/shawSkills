# YouTube 视频下载

下载单个 YouTube 视频，选择画质上限和视频容器，或提取 MP3。通过 Python 调用已有的 yt-dlp，输出实际文件路径和处理状态。

## 需要什么

- 脚本自身需要 Python 3.10+；具体 yt-dlp 版本以其运行要求为准。
- yt-dlp 安装在运行脚本的同一个 Python 环境中。
- FFmpeg 和 ffprobe 可从 PATH 找到，用于音视频合并、重封装和音频转换。
- 当前环境可以访问所给 YouTube 视频，且 yt-dlp 支持对应的站点变化和脚本参数。

工具由使用者准备，本包不包含 yt-dlp、FFmpeg 等外部程序，也不自动安装、更新依赖或修改环境。需要了解外部工具时，可查看 [yt-dlp](https://github.com/yt-dlp/yt-dlp) 和 [FFmpeg](https://ffmpeg.org/download.html) 的说明；阅读这些地址不表示已经联网检查或安装。

yt-dlp 需要支持 `--match-filters` 的正则条件、YouTube 的 `live_status` 字段、`--remux-video` 和 `--print after_move`。不兼容时保留工具错误，不静默降低约束。部分站点功能还可能依赖所选版本要求的额外运行时或组件，按实际工具提示处理，不自动补装。

## 安装与调用

保留完整技能目录，安装方法见 [开发与测试](../README.md)。复制技能不会同时安装 Python、yt-dlp 或 FFmpeg。

```text
/sw-youtube-downloader 把这个 YouTube 视频下载为最高不超过 720p 的 MP4，输出到 ./downloads。
/sw-youtube-downloader 将这个 YouTube 视频提取为 MP3，放到指定目录。
/sw-youtube-downloader 说明需要哪些工具，先不运行或下载。
```

直接调用时，将 `<skill-root>` 替换为实际技能目录，选择已准备好依赖的 Python。以下是教学命令，未实际下载；下载链接须使用用户确认的真实地址。

```text
python "<skill-root>/scripts/download_video.py" "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -q 720p -f mp4 -o "./downloads"
python "<skill-root>/scripts/download_video.py" "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -a -o "./downloads"
```

仅了解用法不需要运行脚本。脚本的 `--help` 只显示参数，不安装工具、检查链接或下载；实际执行仍按当前请求与项目规定处理。

## 参数

| 参数 | 默认与含义 |
|---|---|
| `url` | 必填；YouTube 单视频链接 |
| `-q` / `--quality` | best；可选 best、worst、1080p、720p、480p、360p |
| `-f` / `--format` | mp4；可选 mp4、webm、mkv |
| `-a` / `--audio-only` | 提取 MP3；不能与显式 `-q` 或 `-f` 同时使用 |
| `-o` / `--output` | 用户主目录下的 Downloads/YouTube；相对路径以本次工作目录为基准 |

视频链接支持 watch、youtu.be、shorts、live、embed；只接受可识别的视频 ID。规范化时移除列表、时间等附加参数，不提供片段截取。带视频 ID 的列表链接只下载该视频，纯播放列表或频道链接直接拒绝。

普通视频和工具识别为已完成回放的内容可处理；正在直播、预约和仍在处理的回放不下载。工具不能提供必要状态时也不尝试猜测。

## 文件和格式

例如视频 ID 为 `dQw4w9WgXcQ`：

- 720p 上限的 MP4：`dQw4w9WgXcQ_720p_mp4.mp4`。
- 最佳 WebM：`dQw4w9WgXcQ_best_webm.webm`。
- MP3：`dQw4w9WgXcQ_audio_mp3.mp3`。

采用稳定名称，不依赖视频标题；不同画质、容器和音频模式分开保存。同一输出只串行处理，不支持并发启动相同视频和配置的任务。用户手动重命名后，再次执行可能生成新的目标文件，不维护额外下载历史或注册表。

画质是上限，不保证恰好有该分辨率。MP4 与 WebM 约束相应源流，MKV 可以接受较宽的源流组合；无法满足时失败。视频只在需要时合并或重封装，默认不转码，因此容器名不保证 H.264 等特定编码。MP3 按音频提取模式转换，可能有损。

合并可能同时保留源流和最终文件，需要相应磁盘空间；MP3 转换会增加 CPU 工作。本包不承诺具体速度、大小、画质评分或播放器兼容性。

## 结果

正常调用向 stdout 写一个 JSON；工具错误写入 stderr。使用 `--help` 时 stdout 为帮助文本。失败返回非零退出码，中断返回 130；`completed` 和 `existing` 返回 0。

下面是教学结果，路径仅作示意，不是实际下载记录：

```json
{
  "video_id": "dQw4w9WgXcQ",
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "requested_quality": "720p",
  "format": "mp4",
  "integrity": "not_verified",
  "status": "completed",
  "path": "/example/downloads/dQw4w9WgXcQ_720p_mp4.mp4",
  "message": "工具已完成处理并返回文件；可能包含续传或复用中间流，未验证播放或内容完整性。"
}
```

| 状态 | 可以确认什么 |
|---|---|
| `completed` | 工具成功退出、返回唯一最终路径，文件存在且符合所选扩展名；可能包含续传或复用中间流 |
| `existing` | 稳定目标位置已有文件，未重新下载或覆盖，也未验证完整性或查询线上状态 |
| `failed` | 输入、环境、下载、后处理或最终结果不满足要求；查看 `error_code`、`message` 和 stderr |
| `cancelled` | 任务中断；重试前核对现有任务、后处理与部分文件状态 |

失败结果示意：

```json
{"status":"failed","error_code":"missing_dependency","message":"当前 Python 未安装 yt-dlp；请先按 README 准备环境。"}
```

成功结果来自工具的最终路径输出，不由标题、进度条或“下载完某一条流”推测。JSON 为方便终端编码采用 Unicode 转义，解析后的中文与路径不变；`requested_quality` 是请求上限，不是实际分辨率。

## 常见问题

**为什么不自动安装工具？**

运行环境由使用者管理。依赖检查发现缺项时停止，避免下载请求顺带修改 Python 环境或系统配置。明确要求安装时，再选择相应环境和来源处理。

**已有文件会覆盖吗？**

已有最终文件返回 `existing`，不自动覆盖；已有文件是否可播放或完整仍未知。目录同名、损坏符号链接等冲突返回错误。需要重新下载时，优先选择另一个已确认目录，不自动删除旧文件。

**失败后能继续吗？**

保留部分文件和中间流，以相同视频、画质、容器及目录重试时，由 yt-dlp 在可用条件下续传；网络响应、版本和后处理阶段可能导致无法续传。不会循环重试、自动换格式或删除现场。中断后应先确认此前的下载和后处理已结束。

**链接可打开，为什么脚本仍失败？**

可能涉及工具版本、网络、地区或账号访问条件，也可能没有满足画质及容器的流。根据实际 stderr 区分，不将所有错误都归为网络问题。本包不自动导入浏览器账号或添加登录参数。

**为什么不读取我已有的 yt-dlp 配置？**

脚本忽略外部配置，以保持单视频、目录、格式和禁止覆盖规则一致。它没有批量、账号、插件配置或自定义命令透传入口。

**安装技能就表示已验证下载了吗？**

不表示。文件编写、静态自检、实际下载、容器探测和播放验收分别记录。示例不是实测；效果需在目标环境、实际工具版本和允许下载的输入上确认。

## 文件说明

- [SKILL.md](SKILL.md)：任务选择、输入、执行及交付流程。
- [scripts/download_video.py](scripts/download_video.py)：单视频下载与 JSON 结果入口。

外部工具由各自项目分发并遵循各自许可；本目录不包含其程序、源码或许可证，也不将依赖项目的许可套用为本包授权声明。
