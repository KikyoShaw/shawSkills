<a id="claude-models-on-google-cloud-anthropic-managed"></a>
# Claude Models on Google Cloud（Anthropic 托管）

通过 Google Cloud 项目访问、由 **Anthropic 运营**的 Claude API，采用 Google 凭据、Google Cloud IAM 和 Marketplace 计费。请求体、流式事件、响应以及 `anthropic-version`／`anthropic-beta` 头沿用 Claude API；URL 见必需配置。模型 ID 同样使用裸字符串（`claude-opus-5-5`、`claude-sonnet-5-5`），不加前缀，也不使用 `@` 日期分隔符。功能范围见 `shared/platform-availability.md`。

Google 运营的 Vertex AI 在官方文档称为 “Claude Models on Google Cloud (Google managed)”，属于 Google Cloud Agent Platform，端点、请求格式、功能集不同，客户端为 `AnthropicVertex`。

<a id="which-one-is-the-user-on"></a>
## 判断用户使用哪一种服务

| 检查项 | 本页服务 | Vertex AI |
|---|---|---|
| 代码中的客户端 | 名称包含 `GoogleCloud`，Go 为 `googlecloud` | 名称包含 `Vertex`，Go 为 `vertex` |
| 请求主机 | `claude.googleapis.com` | 含 `aiplatform`，如 `aiplatform.googleapis.com` |
| IAM 角色 | `roles/claude.admin`、`roles/claude.user`、`roles/claude.viewer` | Google 的 Vertex AI 角色 |

仅说 “Claude Models on Google Cloud” 或 “Google Cloud” 可能指任一服务；代码和配置也无法确定时，再询问用户。

<a id="client--install"></a>
## 客户端与安装

首次设置需 Marketplace 订阅、启用两个服务并创建 Anthropic organization，步骤见 `shared/live-sources.md` 中官方页面。客户端仍处于 beta；按实际发布版本选择 SDK。新主版本默认发送 `2026-10-21`，会拒绝部分旧请求，升级前见 `shared/api-version-migration.md`。

| 语言 | 安装 | 客户端 |
|---|---|---|
| Python | `pip install -U "anthropic[google_cloud]"` | `from anthropic import AnthropicGoogleCloud` → `AnthropicGoogleCloud()` |
| TypeScript | `npm install @anthropic-ai/google-cloud-sdk` | `import { AnthropicGoogleCloud } from "@anthropic-ai/google-cloud-sdk"` → `new AnthropicGoogleCloud()` |
| Go | `go get github.com/anthropics/anthropic-sdk-go/v2`；仍用裸模块路径的项目可用 `go get github.com/anthropics/anthropic-sdk-go`（v1.83.0 或更高）。所有 import 必须统一，混用不能编译。 | `import "github.com/anthropics/anthropic-sdk-go/v2/googlecloud"`；裸路径对应 `import "github.com/anthropics/anthropic-sdk-go/googlecloud"`。调用 `googlecloud.NewClient(ctx, googlecloud.ClientConfig{})` 返回 `*googlecloud.Client` 和 error。 |
| C# | `dotnet add package Anthropic.GoogleCloud` | `using Anthropic.GoogleCloud;` → `new AnthropicGoogleCloudClient()` |
| Java | `com.anthropic:anthropic-java` 加 `com.anthropic:anthropic-java-google-cloud`，版本保持一致 | `AnthropicOkHttpClient.builder().backend(GoogleCloudBackend.fromEnv()).build()`，包为 `com.anthropic.googlecloud.backends` |
| PHP | `composer require anthropic-ai/sdk google/auth` | `use Anthropic\GoogleCloud\Client;` → `new Client()` |
| Ruby | `gem install anthropic googleauth` | `Anthropic::GoogleCloudClient.new` |
| `ant` CLI | 见下方 CLI 部分 | 无需构造客户端。 |

构造后按 `Anthropic()` 的方式调用 `client.messages.create(...)`、`client.beta.sessions.*` 等接口。

<a id="required-configuration"></a>
## 必需配置

| 值 | 环境变量 | 说明 |
|---|---|---|
| Project ID | 先 `ANTHROPIC_GOOGLE_CLOUD_PROJECT`，再 `GOOGLE_CLOUD_PROJECT` | 两者都无值时，若 ADC 凭据携带项目则使用其项目。 |
| Workspace ID | `ANTHROPIC_GOOGLE_CLOUD_WORKSPACE_ID` | 除非设置 `ANTHROPIC_GOOGLE_CLOUD_BASE_URL`，否则必填，均缺失时客户端报错。`/v1/organizations/` 和 `/v1/user_profiles` 路由不需要 workspace。ID 以 `wrkspc_` 开头，在 Claude Console 的 Settings > Workspaces 获取；没有 Console 权限时请有权限的人提供。 |
| Location | `ANTHROPIC_GOOGLE_CLOUD_LOCATION` | 默认 `global`，保留该值。 |

构造参数优先于环境：Python／Ruby 为 `project`、`workspace_id`；TypeScript／PHP 为 `project`、`workspaceId`；Go 为 `Project`、`WorkspaceID`；Java 在 `GoogleCloudBackend.builder().fromEnv()` 设置 `.project()`、`.workspaceId()`；C# 在 `GoogleCloudClientOptions` 设置 `Project`、`WorkspaceId`。

SDK 代码不要手写端点，由客户端根据配置构造。原始 HTTP 的 URL 应从 `shared/live-sources.md` 的官方页面获取，认证头为 `Authorization: Bearer <Google access token>`；不发送 `x-api-key` 或 `anthropic-workspace-id`，workspace ID 位于 URL 中。

<a id="ant-cli"></a>
## `ant` CLI

使用实际最新 `ant`（本快照要求至少 1.43.0）；1.39.0 之前会忽略这些设置，可能把请求发往 Claude API。设置上述项目和 workspace，或传 `--google-cloud-project`、`--google-cloud-workspace-id`；使用 `gcloud auth application-default login`，不适用 `ant auth login`。平台专用 project、workspace、location 任一变量或标志会选择本服务，单独 `GOOGLE_CLOUD_PROJECT` 不会。

应取消设置优先级更高的 `ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN`、`ANTHROPIC_PROFILE` 和 Anthropic WIF 变量（`ANTHROPIC_FEDERATION_RULE_ID`、`ANTHROPIC_ORGANIZATION_ID`、`ANTHROPIC_SERVICE_ACCOUNT_ID`、`ANTHROPIC_IDENTITY_TOKEN`、`ANTHROPIC_IDENTITY_TOKEN_FILE`），不传 `--profile`、`--api-key-stdin`、`--auth-token-stdin`。也取消 `ANTHROPIC_WORKSPACE_ID`、不传 `--workspace-id`，否则会发送本服务拒绝的头。通过 `ant auth status` 确认活动凭据为 `Google Cloud`。

本服务不使用 `--base-url`／`ANTHROPIC_BASE_URL`；`--google-cloud-base-url`／`ANTHROPIC_GOOGLE_CLOUD_BASE_URL` 会覆盖 URL 且接收 Google token，应清除遗留值。此处不支持 `ant beta:worker`。

<a id="authentication"></a>
## 认证

SDK 从 ADC 获取 Google access token：本地用 `gcloud auth application-default login`，云上用绑定的 service account，或由 `GOOGLE_APPLICATION_CREDENTIALS` 指向 key 文件；Google WIF 与 service account impersonation 也经 ADC 支持。调用身份需项目的 `roles/claude.user`。

此服务没有 API key。SDK 忽略 `ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN`、`ANTHROPIC_BASE_URL`，Claude Console 也不能为该 organization 创建 key。

<a id="what-to-tell-users"></a>
## 使用与迁移边界

- 除本页与 `shared/platform-availability.md` 的例外外，按 Claude API 处理；不要使用 `AnthropicVertex` 或套用 Vertex 限制。
- 设置过程创建独立 Anthropic organization。原有 workspace、Console 配置、文件、skill、batch、Managed Agents 资源和 ZDR 协议不会自动迁移；限制 organization 的 beta 需要为新 organization 单独开通。
- Managed Agents 使用上表客户端。权限只在创建 session／deployment 时检查，撤销身份权限不会停止正在运行的资源。停止会话需单独发送 `user.interrupt`，待 `idle` 后归档或删除；停止部署用 pause／archive。无 MCP tunnel。self-hosted worker 需自行编写，见 `shared/managed-agents-self-hosted-sandboxes.md` 的 What changes vs `cloud`；普通 environment key 和预置 worker 步骤不适用。
- 大部分 Admin API 不提供，见 `shared/admin-api.md` 的 Platform Restrictions。预定义角色中只有 `roles/claude.admin` 能经 Google Cloud Console 打开 Claude Console；可经 API／`ant` 完成的任务优先使用它们。
- 本 skill 未提供本服务的 token 单价，不能假定 `SKILL.md` 的第一方价格适用。`inference_geo: "us"` 的 US-only 推理采用与 Claude API 相同的 1.1x 倍率。
- **403** 可能来自 Google：检查项目已启用 `claude.googleapis.com`，并有 `roles/claude.user` 或 `roles/claude.admin`；organization 级路由要求 admin。均正常再见 `shared/error-codes.md` 的 403 Forbidden。模型的 404 `not_found_error` 表示 organization 未获得访问权，应选其他模型。
- 从 Vertex 迁入：先完成首次设置、授权 `roles/claude.user`，再更换客户端、设置 project／workspace，旧模型 ID 的日期分隔符 `@` 改为连字符。此服务 location 保持 `global`，没有对应 Vertex region／multi-region 的端点，先确认数据地域需求；US-only 需每次请求设置 `inference_geo: "us"`。
