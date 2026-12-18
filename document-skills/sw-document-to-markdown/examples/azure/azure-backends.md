# Azure 后端配置示例

以下命令和代码均未执行。DI、CU 需要对应 extras、实际端点及可用凭据；无需为阅读资料安装依赖。它们会向配置的 Azure 服务发送内容，可能产生费用。选择依据是实际文档需求、服务能力与授权，不承诺质量或默认先后顺序。

## 1. Document Intelligence（DI）

用于服务实际支持的文档与扫描件提取。以下为 Bash 单文件示例，变量由调用方显式设置：

```bash
DOCINTEL_ENDPOINT="https://<resource>.cognitiveservices.azure.com/"
markitdown scan.pdf -d -e "$DOCINTEL_ENDPOINT" -o scan-di.md
```

Python 形态：

```python
import os
from markitdown import MarkItDown

converter = MarkItDown(docintel_endpoint=os.environ["DOCINTEL_ENDPOINT"])
print(converter.convert_local("scan.pdf").markdown)
```

## 2. Content Understanding（CU）

CU 服务可覆盖不同模态与 analyzer，但实际 SDK、API 版本、区域和 analyzer 必须支持所选输入；输出为 Markdown 不代表保留所有结构化字段。

```bash
CU_ENDPOINT="https://<resource>.services.ai.azure.com/"
# 按实际类型选择默认 analyzer
markitdown report.pdf --use-cu --cu-endpoint "$CU_ENDPOINT" -o report-cu.md
# 使用已存在且可访问的自定义 analyzer
markitdown invoice.pdf --use-cu --cu-endpoint "$CU_ENDPOINT" \
  --cu-analyzer "my-invoice-analyzer" -o invoice-cu.md
# 仍然是单输入：限制该后端适用的类型，不是批量入口
markitdown report.pdf --use-cu --cu-endpoint "$CU_ENDPOINT" \
  --cu-file-types pdf,jpeg,mp4 -o report-cu-filtered.md
```

类型名称以安装版枚举为准；上例不证明当前环境支持所有列出的类型。未匹配类型是否可由其他转换器处理需单独核实，也不能据此称其离线。

```python
import os
from markitdown import MarkItDown

converter = MarkItDown(
    cu_endpoint=os.environ["CU_ENDPOINT"],
    cu_analyzer_id="my-invoice-analyzer",
)
print(converter.convert_local("invoice.pdf").markdown)
```

Python 的 `cu_file_types` 需要安装版支持的枚举列表，不直接照搬 CLI 的逗号字符串。批量应逐文件调用，见 [工作流示例](../advanced/workflows.md)。

## 3. 凭据与互斥

`-d` 与 `--use-cu` 互斥，同时传入应当作参数错误；Python 也每次只配置一种后端，不依赖覆盖次序。默认凭据链是否可用依对应 SDK 和环境；认证配置或本地登录都不等于已有目标资源访问权限。

需要显式 key 凭据时的独立教学：

```python
import os
from azure.core.credentials import AzureKeyCredential
from markitdown import MarkItDown

converter = MarkItDown(
    docintel_endpoint=os.environ["DOCINTEL_ENDPOINT"],
    docintel_credential=AzureKeyCredential(os.environ["DOCINTEL_KEY"]),
)
# 只有真正调用转换时才处理输入，本片段未执行转换。
```

CU 对应 `cu_credential`。凭据不得写进命令、日志或产物；身份、区域与私有网络配置需按所用服务核实，不能仅因选 Azure 就声称符合某项合规要求。

端点、参数与依赖对照见 [后端矩阵](../../references/azure/endpoint-matrix.md)、[CLI](../../references/cli/cheatsheet.md) 和 [可选功能](../../references/ecosystem/optional-features.md)。输出文件已存在时使用新名称，或沿用明确的覆盖授权。