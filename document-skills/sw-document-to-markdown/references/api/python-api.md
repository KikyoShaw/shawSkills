# Python SDK 契约

在应用集成、二进制流、URI、异常或返回值问题时读取。本页是离线参考，不包含 SDK 实现；具体签名以实际安装版公开接口为准。源码位置可在该版本的 `markitdown/_markitdown.py`、`_base_converter.py`、`_stream_info.py` 和 `__init__.py` 查阅。

## 导出及构造配置

常用公开导出为 `MarkItDown`、`DocumentConverter`、`DocumentConverterResult`、`StreamInfo`、`MissingDependencyException`、`UnsupportedFormatException`、`FileConversionException`，以及 `PRIORITY_SPECIFIC_FILE_FORMAT`、`PRIORITY_GENERIC_FILE_FORMAT`。异常层级及内部记录类型不要凭资料伪造。

| 参数 | 用途及边界 |
|---|---|
| `enable_builtins` | 是否注册内置转换器，通常默认开启 |
| `enable_plugins` | 第三方插件发现，通常默认关闭 |
| `requests_session` | HTTP 抓取 session；传 `None` 不代表禁网 |
| `llm_client` / `llm_model` / `llm_prompt` | 图像描述及 OCR 插件客户端、模型与提示词 |
| `exiftool_path` | EXIF 工具定位；是否可用需检查实际环境 |
| `style_map` | DOCX 的 mammoth 样式映射，不是通用版式修复开关 |
| `docintel_endpoint` / `docintel_credential` / `docintel_file_types` / `docintel_api_version` | Azure DI 端点、凭据、类型与 API 版本 |
| `cu_endpoint` / `cu_credential` / `cu_analyzer_id` / `cu_file_types` | Azure CU 对应配置 |

每次选择 DI 或 CU 中一个后端。CLI 的互斥检查不能证明 Python 同时配置时的覆盖次序。后端需要相应 extras；不存在的环境变量不会自动映射到构造参数。

## 输入与输出

| 方法 | 适用输入 | 行为边界 |
|---|---|---|
| `convert(source)` | 路径、URI、response 或二进制流 | 自动分派；不把不受信任字符串直接当路径 |
| `convert_local(path)` | 本地文件路径 | 输入在本地，插件或云后端仍可能发送内容 |
| `convert_stream(stream, stream_info=...)` | 二进制流及 `StreamInfo` | 不保证流式输出或恒定内存 |
| `convert_uri(uri)` | `http(s):`、`file:`、`data:` | HTTP 会抓取；UNC/file URI 能力依版本，不默认支持远端共享 |
| `convert_url(url)` | HTTP URL | 旧接口或别名按安装版核对，优先公开 URI 接口 |
| `convert_response(response)` | 已获取的 HTTP response | 调用方负责抓取、认证与目标控制 |
| `register_converter(converter, priority=...)` | 自定义转换器 | 详见 [生命周期](converter-lifecycle.md) |

`StreamInfo` 常见线索为 `mimetype`、`extension`、`charset`、`filename`、`local_path`、`url`。`data:` 的格式为 `data:<mime>;base64,...`，不是 `data://`。

主结果读取 `result.markdown`。某些版本将 `text_content` 保留为兼容别名；不要声称二者必然独立，也不要把结果类写成未经核对的 dataclass 签名。插件应按实际公开构造函数返回结果。

## 教学：带格式提示的流

```python
from markitdown import MarkItDown, StreamInfo

converter = MarkItDown(enable_plugins=False)
with open("blob", "rb") as source:
    result = converter.convert_stream(
        source,
        stream_info=StreamInfo(extension=".pdf", mimetype="application/pdf"),
    )
markdown = result.markdown
```

流通常需要可读/可 seek；具体适配以安装版为准。不要任意切割 PDF/Office 容器字节做多次转换。大文件应优先讨论受支持的页范围、文档分割或资源隔离，不能承诺 `convert_stream()` 解决内存峰值。

## 插件与失败

安装插件不代表启用。入口点组为 `markitdown.plugin`，模块提供 `register_converters(markitdown_instance, **kwargs)`。加载失败可能仅报告警告，OCR 请求失败也可能被插件吞掉，必须检查内容覆盖范围。

缺依赖、不支持与转换失败应分开记录；原输入与成功产物保留。需要 HTTP、云或模型的例子先检查端点与外发授权；无需打印凭据。完整教学见 [common-scenarios](../../examples/basic/common-scenarios.md)。