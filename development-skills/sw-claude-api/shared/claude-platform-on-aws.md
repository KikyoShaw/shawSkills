<a id="claude-platform-on-aws"></a>
# Claude Platform on AWS

这是 **Anthropic 运营**、通过 AWS 基础设施访问 Claude Developer Platform 的服务，使用 SigV4 认证、AWS IAM 权限及 AWS Marketplace 计费。按本文件快照，API 与第一方同日对齐；各功能例外统一见 `shared/platform-availability.md`。模型 ID 使用裸第一方字符串（`claude-opus-5-5`、`claude-sonnet-5-5`），不加供应商前缀。

Amazon Bedrock 由 AWS 运营，有自己的发布时间、功能范围和 `anthropic.` 前缀。两者同时存在：需要 AWS IAM／计费且保持 Anthropic API 对齐时选本页服务，需要 Bedrock 生态时选 Bedrock。

<a id="client--install"></a>
## 客户端与安装

| 语言 | 安装 | 客户端 |
|---|---|---|
| Python | `pip install -U "anthropic[aws]"` | `from anthropic import AnthropicAWS` → `AnthropicAWS()` |
| TypeScript | `npm install @anthropic-ai/aws-sdk` | `import AnthropicAws from "@anthropic-ai/aws-sdk"` → `new AnthropicAws()` |
| Go | `go get github.com/anthropics/anthropic-sdk-go/v2` | `import anthropicaws "github.com/anthropics/anthropic-sdk-go/v2/aws"` → `anthropicaws.NewClient(ctx, anthropicaws.ClientConfig{})` |
| C# | `dotnet add package Anthropic.Aws` | `new AnthropicAwsClient()` |
| Java | `com.anthropic:anthropic-java-aws`，版本与 `anthropic-java` 相同 | `import com.anthropic.aws.backends.AwsBackend;` → `AnthropicOkHttpClient.builder().backend(AwsBackend.fromEnv()).build()` |
| Ruby | `gem install anthropic aws-sdk-core` | `Anthropic::AWSClient.new(aws_region: "...", workspace_id: "...")`；下表两项已设置环境变量时可用 `Anthropic::AWSClient.new`。`AWS` 必须大写，`AwsClient` 会报 `NameError`。 |
| PHP | `composer require anthropic-ai/sdk aws/aws-sdk-php` | `new Anthropic\Aws\Client(awsRegion: '...', workspaceId: '...')`；环境已设置下表两项时可无参构造。 |
| `ant` CLI | 见 `shared/anthropic-cli.md` 的 Install and auth | 设置下表两项后，除 `ant beta:worker` 外的命令指向 Claude Platform on AWS；缺 workspace ID 不会在此处抛错，应通过 `ant auth status` 确认。 |

构造后按 `Anthropic()` 的相同方式使用 `client.messages.create(...)`、`client.beta.sessions.*` 等接口，并保留裸模型 ID。

```python
from anthropic import AnthropicAWS

client = AnthropicAWS()  # region + workspace_id from env; see below
client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello"}],
)
```

<a id="required-configuration"></a>
## 必需配置

SDK 必须从构造参数或环境得到以下两项，均无默认回退。

| 值 | 环境变量 | 说明 |
|---|---|---|
| AWS region | `AWS_REGION` | 必填；没有 `AnthropicBedrock` 的 `us-east-1` 回退。 |
| Workspace ID | `ANTHROPIC_AWS_WORKSPACE_ID` | 必填，用于路由到 Claude workspace。 |

端点形式为 `https://aws-external-anthropic.{region}.api.aws/v1/...`，SigV4 服务名为 `aws-external-anthropic`。

<a id="authentication"></a>
## 认证

AWS 凭据按标准顺序解析：显式构造参数 → 环境变量（`AWS_ACCESS_KEY_ID`／`AWS_SECRET_ACCESS_KEY`／`AWS_SESSION_TOKEN`）→ 共享 profile → assumed role／实例元数据。

不便使用 SigV4 的场景（如浏览器、简单脚本）也可使用短期 API key。通过对应语言的 token-generator 包生成，并作为客户端 `api_key` 传入。有效期取请求时长、底层凭据剩余有效期和 **12 小时**中的最小值。包名与 IAM 细节见 `shared/live-sources.md` 中对应官方文档。

<a id="what-to-tell-users"></a>
## 使用与排障要点

- 按第一方功能处理；Managed Agents 有三项专有边界：会话最多自主运行 **6 小时**，之后需重新认证，发送任意 user-role event 可继续；self-hosted 环境会在创建会话时拒绝挂载 memory store，cloud 环境照常；self-hosted worker 使用 IAM／SigV4 或 AWS Console API key，并需 `AnthropicSelfHostedEnvironmentAccess` 托管策略，普通 Console 生成的 environment key 不适用于 AWS 端点。
- 模型 ID 使用 `claude-opus-5-5` 等裸值，不加 `anthropic.`。
- SDK 缺 region 或 `workspace_id` 时在构造阶段报错，请求尚未发送；CLI 的差异见上表。**403** 表示已到服务端，检查 workspace ID 和主体的 IAM action；官方 IAM actions 链接见 `shared/live-sources.md`。
