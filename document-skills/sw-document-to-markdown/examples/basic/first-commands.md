# 基础命令

以下示例未执行。先确认现有依赖、输入授权和输出位置；安装、联网抓取及转换不会由阅读本文自动执行。

## 单文件 PDF

```bash
markitdown report.pdf -o report.md
```

目标已存在时改用新名称，或沿用明确的覆盖授权。不要把目录或通配符展开的多个文件交给一次 CLI。

## 按需依赖

仅在环境确实缺少相应功能且安装已获授权时参考：

```bash
pip install 'markitdown[pdf,docx,pptx,xlsx]'
```

不需要这些格式时按 [extras 对照](../../references/ecosystem/optional-features.md) 缩小依赖范围。

## YouTube 字幕或转写

以下是独立的联网分支，需要相应功能依赖、可访问的已授权 URL 及服务可用性，不保证任意视频可获取：

```bash
# 仅在缺依赖且获准安装时参考
pip install 'markitdown[youtube-transcription]'
# 将占位 URL 换成已获授权的实际目标
markitdown "https://www.youtube.com/watch?v=<video-id>" -o transcript.md
```

会访问远端服务；输出内容、可用字幕及限制需按实际结果记录。

## 插件与参数

```bash
markitdown --list-plugins
markitdown --help
```

两条命令均只是教学，未在本次维护中运行。离线对照见 [CLI 参数](../../references/cli/cheatsheet.md)；CLI 不提供 `--llm-client` / `--llm-model`，视觉 OCR 参考 [Python 包装](../../references/ocr.md)。