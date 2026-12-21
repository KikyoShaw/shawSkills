#!/usr/bin/env python3
"""下载单个 YouTube 视频或提取 MP3；不自动安装依赖。"""

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import parse_qs, urlsplit


QUALITY_CHOICES = ("best", "worst", "1080p", "720p", "480p", "360p")
FORMAT_CHOICES = ("mp4", "webm", "mkv")
VIDEO_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{11}")
YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com"}
SHORT_HOSTS = {"youtu.be", "www.youtu.be"}


class DownloadError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise DownloadError("invalid_arguments", message)


def parse_arguments(argv=None):
    parser = ArgumentParser(description="下载单个 YouTube 视频或提取 MP3。")
    parser.add_argument("url", help="YouTube 视频链接，不接受纯列表或频道链接")
    parser.add_argument("-q", "--quality", choices=QUALITY_CHOICES, help="视频高度上限，默认 best")
    parser.add_argument("-f", "--format", choices=FORMAT_CHOICES, help="视频容器，默认 mp4")
    parser.add_argument("-a", "--audio-only", action="store_true", help="仅提取 MP3")
    parser.add_argument("-o", "--output", help="输出目录，默认用户目录下的 Downloads/YouTube")
    args = parser.parse_args(argv)
    if args.audio_only and (args.quality is not None or args.format is not None):
        parser.error("音频模式不能同时指定视频画质或视频容器。")
    if args.output == "":
        parser.error("显式指定的输出目录不能为空。")
    return args


def normalize_video_url(url: str) -> tuple[str, str]:
    try:
        parts = urlsplit(url.strip())
        host = (parts.hostname or "").lower()
        if parts.scheme not in {"http", "https"} or parts.username is not None or parts.port is not None:
            raise ValueError("unsupported address")
        segments = [part for part in parts.path.split("/") if part]
        if host in SHORT_HOSTS and len(segments) == 1:
            video_id = segments[0]
        elif host in YOUTUBE_HOSTS and segments == ["watch"]:
            values = parse_qs(parts.query).get("v", [])
            video_id = values[0] if len(values) == 1 else ""
        elif host in YOUTUBE_HOSTS and len(segments) == 2 and segments[0] in {"shorts", "live", "embed"}:
            video_id = segments[1]
        else:
            video_id = ""
    except ValueError as exc:
        raise DownloadError("invalid_url", "请提供不带账号或端口的 YouTube 单视频链接。") from exc
    if not VIDEO_ID_PATTERN.fullmatch(video_id):
        raise DownloadError("invalid_url", "无法从链接识别 YouTube 视频 ID；不支持纯列表、频道或其他站点。")
    return video_id, f"https://www.youtube.com/watch?v={video_id}"


def check_dependencies():
    if importlib.util.find_spec("yt_dlp") is None:
        raise DownloadError("missing_dependency", "当前 Python 未安装 yt-dlp；请先按 README 准备环境。")
    missing = [name for name in ("ffmpeg", "ffprobe") if shutil.which(name) is None]
    if missing:
        raise DownloadError("missing_dependency", f"PATH 中缺少 {', '.join(missing)}；请先准备 FFmpeg 工具。")


def select_video_format(quality: str, container: str) -> str:
    video, audio, combined = (
        ("worstvideo", "worstaudio", "worst")
        if quality == "worst"
        else ("bestvideo", "bestaudio", "best")
    )
    if container == "mp4":
        video += "[ext=mp4]"
        audio += "[ext=m4a]"
        combined += "[ext=mp4]"
    elif container == "webm":
        video += "[ext=webm]"
        audio += "[ext=webm]"
        combined += "[ext=webm]"
    if quality not in {"best", "worst"}:
        height_filter = f"[height<={quality.removesuffix('p')}]"
        video += height_filter
        combined += height_filter
    return f"{video}+{audio}/{combined}"


def build_command(url: str, output: Path, stem: str, quality: str, container: str, audio_only: bool):
    command = [
        sys.executable, "-m", "yt_dlp",
        "--ignore-config", "--no-playlist", "--no-simulate",
        "--quiet", "--no-progress", "--no-colors",
        "--continue", "--part", "--no-overwrites", "--no-post-overwrites",
        "--match-filters", "live_status ~= '^(not_live|was_live)$'",
        "--paths", str(output), "--output", f"{stem}.%(ext)s",
        "--print", "after_move:%(filepath)j",
    ]
    if audio_only:
        command.extend(["--format", "bestaudio/best", "--extract-audio", "--audio-format", "mp3", "--audio-quality", "0"])
    else:
        command.extend([
            "--format", select_video_format(quality, container),
            "--merge-output-format", container, "--remux-video", container,
        ])
    command.extend(["--", url])
    return command


def download_video(args) -> dict:
    video_id, url = normalize_video_url(args.url)
    quality = None if args.audio_only else (args.quality or "best")
    container = "mp3" if args.audio_only else (args.format or "mp4")
    profile = "audio_mp3" if args.audio_only else f"{quality}_{container}"
    stem = f"{video_id}_{profile}"
    output = (Path(args.output).expanduser() if args.output else Path.home() / "Downloads" / "YouTube").resolve()
    expected_path = output / f"{stem}.{container}"
    summary = {
        "video_id": video_id,
        "url": url,
        "requested_quality": quality,
        "format": container,
        "integrity": "not_verified",
    }

    if expected_path.exists() or expected_path.is_symlink():
        if not expected_path.is_file():
            raise DownloadError("output_conflict", "目标位置已存在，且不是普通文件；未覆盖。")
        return {
            **summary,
            "status": "existing",
            "path": str(expected_path.resolve()),
            "message": "目标文件已存在，已保留；未重新下载或验证其完整性。",
        }

    check_dependencies()
    output.mkdir(parents=True, exist_ok=True)
    command = build_command(url, output, stem, quality or "best", container, args.audio_only)
    environment = os.environ.copy()
    environment["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=None,
        text=True,
        encoding="utf-8",
        errors="strict",
        env=environment,
        check=False,
    )
    if result.returncode:
        raise DownloadError("download_failed", f"yt-dlp 退出码为 {result.returncode}；请查看 stderr，中间文件已保留。")
    records = [line for line in result.stdout.splitlines() if line.strip()]
    if len(records) != 1:
        raise DownloadError("no_final_result", "工具未返回唯一的最终路径；可能因直播状态过滤或版本不兼容，未确认下载完成。")
    try:
        actual_path = json.loads(records[0])
    except json.JSONDecodeError as exc:
        raise DownloadError("invalid_result", "工具返回的最终路径不是有效 JSON；未确认下载完成。") from exc
    if not isinstance(actual_path, str) or not actual_path:
        raise DownloadError("invalid_result", "工具未提供有效文件路径；未确认下载完成。")
    final_path = Path(actual_path)
    if (
        not final_path.is_absolute()
        or final_path.resolve() != expected_path.resolve()
        or final_path.suffix.lower() != f".{container}"
        or not final_path.is_file()
    ):
        raise DownloadError("invalid_result", "最终文件的路径、容器扩展名或存在状态不符；未报告成功。")
    return {
        **summary,
        "status": "completed",
        "path": str(final_path.resolve()),
        "message": "工具已完成处理并返回文件；可能包含续传或复用中间流，未验证播放或内容完整性。",
    }


def emit_result(result: dict):
    print(json.dumps(result, ensure_ascii=True))


def main(argv=None) -> int:
    try:
        result = download_video(parse_arguments(argv))
    except DownloadError as exc:
        emit_result({"status": "failed", "error_code": exc.code, "message": str(exc)})
        return 1
    except KeyboardInterrupt:
        emit_result({"status": "cancelled", "error_code": "interrupted", "message": "任务已中断；保留部分文件，重试前核对当前任务和后处理状态。"})
        return 130
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        emit_result({"status": "failed", "error_code": "environment_error", "message": str(exc)})
        return 1
    emit_result(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
