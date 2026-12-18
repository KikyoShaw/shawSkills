# 自定义转换器与插件生命周期

只在注册、扩展或排查转换器时读取。SDK 和插件不随本包分发；这里的接口形态是教学资料，按实际安装版适配。

## 接口与调度

`DocumentConverter` 提供 `accepts(file_stream, stream_info, **kwargs)` 与 `convert(file_stream, stream_info, **kwargs)`。前者判断格式，后者返回 `DocumentConverterResult`。优先级数值越小越早尝试；资料中内置精确格式为 `0.0`、通用兜底为 `10.0`，OCR 插件用 `-1.0`。

`accepts()` 先查扩展名和 MIME，必要时读取少量 magic bytes；读后恢复位置，不做整个文件的解码或网络请求。无法匹配返回 `False`。不要吞掉真正转换阶段的错误并伪装成功。

## 教学：自定义文本格式

```python
from markitdown import (
    DocumentConverter, DocumentConverterResult, MarkItDown,
    PRIORITY_SPECIFIC_FILE_FORMAT,
)

class NotesConverter(DocumentConverter):
    def accepts(self, file_stream, stream_info, **kwargs):
        return (stream_info.extension or "").lower() == ".notes"

    def convert(self, file_stream, stream_info, **kwargs):
        file_stream.seek(0)
        text = file_stream.read().decode("utf-8")
        return DocumentConverterResult(markdown=text)

converter = MarkItDown(enable_builtins=False, enable_plugins=False)
converter.register_converter(NotesConverter(), priority=PRIORITY_SPECIFIC_FILE_FORMAT)
# result = converter.convert_local("example.notes")
```

该例没有运行，只展示最小调度；真实转换器还应限定输入大小、处理编码与格式异常，并交付来源可追溯的结果。不要默认以 `errors="replace"` 隐藏损坏文本。

## 可选插件封装

将模块声明为 Python 入口点即可参与发现：

```toml
[project.entry-points."markitdown.plugin"]
notes = "notes_converter"
```

模块实现 `register_converters(markitdown_instance, **kwargs)`，在其中注册转换器；调用方显式 `enable_plugins=True`。模块名为教学占位，不是本包提供的安装包。

使用公开导出优先于内部模块路径。排查先检查实际注册、匹配与异常输出；仅提高 logging 级别不保证 SDK 暴露所需事件。插件修改应保留已有输出契约，OCR 机制见 [internals](../plugin/internals.md)。测试、安装或发布按当前任务授权执行，不由本参考自动触发。