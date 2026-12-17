<!-- 已整理工作流程与示例说明。 -->

<a id="nodetypescript-mcp-server-implementation-guide-sdk-v2"></a>
# Node/TypeScript MCP 服务实现指南（SDK v2）

本指南介绍 MCP TypeScript SDK v2（`@modelcontextprotocol/server`）的服务实现。已依赖 v1 包 `@modelcontextprotocol/sdk` 的工程可继续使用 [v1 指南](./node_mcp_server.md)，或先参阅[迁移指南](#migrating-a-v1-server)。依赖范围、协议日期及兼容性说明以目标工程锁定依赖和对应官方文档为准；本文不作实时版本状态判断。

v2 文档索引为 `https://ts.sdk.modelcontextprotocol.io/v2/llms.txt`，各页面也提供 `.md` 地址。

示例边界：`api.example.com`、API key 和用户数据契约需要替换为实际服务；鉴权片段中的 `verifyWithYourAuthServer` 是待实现占位。

---

<a id="quick-reference"></a>
## 速查

<a id="install"></a>
### 安装命令

```bash
npm install @modelcontextprotocol/server zod
npm install @modelcontextprotocol/express @modelcontextprotocol/node express   # Streamable HTTP only
npm install -D @modelcontextprotocol/client typescript tsx @types/node @types/express
```

<a id="a-server-in-one-screen"></a>
### 最小服务示例

```typescript
import { McpServer } from "@modelcontextprotocol/server";
import { serveStdio } from "@modelcontextprotocol/server/stdio";
import * as z from "zod/v4";

function createServer(): McpServer {
  const server = new McpServer({ name: "example-mcp-server", version: "1.0.0" });

  server.registerTool(
    "example_greet",
    {
      title: "Greet",
      description: "Greet someone by name",
      inputSchema: z.object({ name: z.string().describe("Who to greet") }),
      annotations: { readOnlyHint: true }
    },
    async ({ name }) => ({ content: [{ type: "text", text: `Hello, ${name}!` }] })
  );

  return server;
}

serveStdio(createServer);
console.error("example-mcp-server running on stdio"); // stderr: stdout carries the protocol
```

<a id="v1--v2-at-a-glance"></a>
### v1 → v2 迁移速查

示例提醒：已有公开示例或训练资料可能使用 v1 写法，应用到 v2 前需完成对应替换。

| v1（`@modelcontextprotocol/sdk`） | v2 |
|---|---|
| `import ... from "@modelcontextprotocol/sdk/server/mcp.js"` | `import ... from "@modelcontextprotocol/server"` |
| `import ... from "@modelcontextprotocol/sdk/server/stdio.js"` | `import ... from "@modelcontextprotocol/server/stdio"` |
| `zod ^3`、`import { z } from "zod"` | `zod ^4.2.0`、`import * as z from "zod/v4"` |
| `inputSchema: { q: z.string() }`（raw shape） | `inputSchema: z.object({ q: z.string() })` |
| `server.tool(...)`、`server.resource(...)`、`server.prompt(...)` | 已移除，改用 `registerTool`、`registerResource`、`registerPrompt` |
| `new StdioServerTransport()` + `server.connect(transport)` | `serveStdio(createServer)`；也可继续使用 `@modelcontextprotocol/server/stdio` 的 `StdioServerTransport` |
| 每次请求手动创建 `StreamableHTTPServerTransport` + `express.json()` | `createMcpHandler(createServer)` + `createMcpExpressApp()` + `toNodeHandler()` |
| 处理器 `extra.signal`、`extra.authInfo` | 处理器 `ctx.mcpReq.signal`、`ctx.http?.authInfo` |
| `McpError`、`ErrorCode` | `ProtocolError`、`ProtocolErrorCode` |
| Node.js 18+ | Node.js 20+ |

按本指南的 v2 模式，不使用 `@modelcontextprotocol/sdk/...` 导入、raw shape schema、Zod 3 或 `zod/v3`，也不手动拼装 `StreamableHTTPServerTransport`。工厂每次必须创建新 `McpServer`，不能返回模块级共享实例供多个 HTTP 请求复用。

---

<a id="project-setup"></a>
## 工程配置

```text
{service}-mcp-server/
├── package.json
├── tsconfig.json
├── README.md
├── src/
│   ├── index.ts          # createServer() factory and transport selection
│   ├── api.ts            # Upstream API client and error messages
│   ├── tools/            # One registerXxxTools(server) function per domain
│   └── constants.ts      # API_BASE_URL, CHARACTER_LIMIT
├── scripts/
│   └── smoke.ts          # Self-check client (see Verify Your Server)
└── dist/                 # Build output (entry point: dist/index.js)
```

包名和服务名使用 `{service}-mcp-server`：小写、连字符分隔，不带版本号，如 `github-mcp-server`、`jira-mcp-server`。

<a id="packagejson"></a>
### package.json

```json
{
  "name": "{service}-mcp-server",
  "version": "1.0.0",
  "description": "MCP server for the {Service} API",
  "type": "module",
  "bin": { "{service}-mcp-server": "dist/index.js" },
  "files": ["dist"],
  "scripts": {
    "build": "tsc",
    "start": "node dist/index.js",
    "dev": "tsx watch src/index.ts",
    "smoke": "tsx scripts/smoke.ts"
  },
  "engines": { "node": ">=20.3" },
  "dependencies": {
    "@modelcontextprotocol/express": "^2.0.2",
    "@modelcontextprotocol/node": "^2.1.1",
    "@modelcontextprotocol/server": "^2.3.1",
    "express": "^5.1.0",
    "zod": "^4.2.0"
  },
  "devDependencies": {
    "@modelcontextprotocol/client": "^2.3.1",
    "@types/express": "^5.0.0",
    "@types/node": "^24.0.0",
    "tsx": "^4.19.2",
    "typescript": "^5.9.3"
  }
}
```

- `bin` 配合 `src/index.ts` 首行的 `#!/usr/bin/env node`，使宿主可用 `npx -y {service}-mcp-server` 启动。
- 仅使用 stdio 时，可移除 `express`、`@types/express`、`@modelcontextprotocol/express` 和 `@modelcontextprotocol/node`。
- 示例要求 `zod` 使用 `^4.2.0` 或更高版本：v2 不支持 Zod 3，Zod 4.0–4.1 schema 在 `registerTool` 中类型检查失败。若用跳过类型检查的 `tsx` 运行，SDK 会输出回退警告；早于 4.1.13 的版本还会丢失对外 schema 中的 `.describe()` 文本。具体兼容范围须按锁定 SDK 核对。

<a id="tsconfigjson"></a>
### tsconfig.json

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "Node16",
    "moduleResolution": "Node16",
    "lib": ["ES2022"],
    "outDir": "./dist",
    "rootDir": "./src",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "declaration": true,
    "sourceMap": true
  },
  "include": ["src/**/*"]
}
```

---

<a id="the-server-factory"></a>
## 服务工厂

`createServer()` 每次创建新 `McpServer`，并在其中注册全部 tools、resources 和 prompts；由传输入口调用工厂。

- `serveStdio(createServer)` 为 stdio 连接调用一次工厂。
- `createMcpHandler(createServer)` 为**每个 HTTP 请求**调用一次工厂；这种模式不在请求之间保留服务实例状态，可水平扩展。
- 所有注册都在工厂内部完成。若工厂返回模块级共享实例，串行手测和本文自检可能通过，但并发请求会出现 `-32603`、`Internal server error`，原因仅通过 handler 的 `onerror` 选项报告。
- API 客户端、连接池、缓存和配置可在模块级创建并通过闭包共享，避免工厂重复执行昂贵初始化。
- HTTP 工厂可接收请求上下文：`createMcpHandler(({ authInfo }) => ...)` 为已鉴权调用方建立实例。

一个入口可支持两种传输；[完整示例](#complete-example) 使用环境变量 `TRANSPORT` 选择。

<a id="calling-the-upstream-api"></a>
## 调用上游 API

在模块级封装共享的 `apiRequest`，供所有工具使用。Node 20+ 内置 `fetch`，[完整示例](#complete-example) 的请求核心如下。

```typescript
const response = await fetch(url, {
  headers: { Authorization: `Bearer ${API_KEY}`, Accept: "application/json" },
  // Aborts when the client cancels the call, or after 30 seconds
  signal: AbortSignal.any([signal, AbortSignal.timeout(30_000)])
});
if (!response.ok) throw new ApiError(response.status);
```

- API key、`User-Agent`、版本头等统一在请求函数内设置。
- 工具传入 `ctx.mcpReq.signal`，使客户端取消调用时，上游请求也取消；同时保留 30 秒超时。
- 将 HTTP 状态和超时映射为可恢复的错误提示，如限流后稍等重试。完整示例的 `httpErrorMessage` 负责生成消息。
- `ApiError` 同时保留 HTTP 状态，方便调用方区分 404、401、429 等错误。
- 按示例 SDK 行为，工具处理器可让异常向上传播：SDK 将其转为 `isError: true` 的结果，文本取错误的 `message`。

---

<a id="designing-tools"></a>
## 工具设计

<a id="names-and-descriptions"></a>
### 名称与描述

- 使用表达动作、带服务前缀的 snake_case 名称，如 `slack_send_message`、`github_create_issue`、`asana_list_tasks`。
- 模型通过 `description` 判断何时及如何调用工具。描述应说明操作、返回内容、何时改用其他工具，并给出一两个请求示例；JSDoc 不会自动提取。
- 每个工具提供 `title`、`description`、`annotations`，有参数时提供 `inputSchema`。

<a id="annotations"></a>
### annotations 提示

这些字段给客户端提供只读审批、破坏性操作确认等提示，不会改变 SDK 的实际执行行为。

| 字段 | 何时设为 `true` |
|---|---|
| `readOnlyHint` | 不修改任何内容 |
| `destructiveHint` | 可能删除或覆盖数据 |
| `idempotentHint` | 同参重复调用不产生额外影响 |
| `openWorldHint` | 访问外部系统，多数 API 工具属于此类 |

<a id="input-schemas"></a>
### 输入 schema

`inputSchema` 使用 Zod 对象 schema：`z.object({...})`；需要拒绝未知参数时用 `z.strictObject({...})`。SDK 据此生成供客户端读取的 JSON Schema，在处理器运行前校验输入，并推断参数类型，无需重复标注。

```typescript
const SearchInput = z.strictObject({
  query: z.string().min(2).max(200).describe("Text to match against user names and emails"),
  limit: z.number().int().min(1).max(100).default(20).describe("Maximum number of users to return"),
  offset: z.number().int().min(0).default(0).describe("Number of matches to skip, for pagination"),
  response_format: z.enum(ResponseFormat).default(ResponseFormat.MARKDOWN)
    .describe("'markdown' for readable text, 'json' for structured data")
});
```

- `.describe()` 转为参数 JSON Schema 的 `description`，是模型获得的参数文档。
- 带 `.default()` 的字段对调用方可选，但会出现在处理器参数中。
- 校验失败时不会进入处理器，客户端收到 `isError: true`，例如 `Input validation error: Invalid arguments for tool example_search_users: query: Too small: expected string to have >=2 characters`。
- 示例列出的 Zod 4 写法：用 `z.strictObject({...})` 替代 `.strict()`、`z.enum(MyTsEnum)` 替代 `z.nativeEnum`，使用 `z.email()` / `z.url()` / `z.uuid()` 代替 `z.string().email()` 等旧写法。

<a id="output-markdown-json-and-structuredcontent"></a>
### 输出：Markdown、JSON 与 structuredContent

用 `response_format` 让调用方选择格式。

- **Markdown（默认）**：供模型阅读；用标题、列表、易读日期，显示名后附 ID，省略冗长元数据。
- **JSON**：供程序处理；保留完整数据，字段名保持一致。

示例所述协议建议（SHOULD）：返回 `structuredContent` 时，文本块也应包含同一份数据序列化后的 JSON。因此：

- JSON 模式同时返回 `structuredContent` 和 `JSON.stringify` 文本；Markdown 模式仅返回 Markdown 文本。
- 仅对始终返回 JSON 的工具声明 `outputSchema`。声明后，每次成功结果都必须包含匹配的 `structuredContent`，否则 SDK 返回输出校验错误。
- 对外 `outputSchema` 不允许额外字段，应根据 schema 构造 `structuredContent`；如 `UserSchema.parse(raw)`，也能同步校验上游数据。

<a id="pagination"></a>
### 分页

列表和搜索工具接收 `limit`、`offset`，返回下一页位置。

```typescript
const nextOffset = offset + users.length;
const hasMore = data.total > nextOffset;
const page = {
  total: data.total,
  count: users.length,
  offset,
  users,
  has_more: hasMore,
  ...(hasMore ? { next_offset: nextOffset } : {})
};
```

Markdown 末尾应说明如何继续，例如 `More results: call again with offset=20.`。

<a id="character-limit"></a>
### 字符上限

用 `CHARACTER_LIMIT` 控制体积，示例默认 25,000 字符。通过减少完整条目，而非直接截断文本来缩小响应，使 `next_offset` 指向首个未返回条目，JSON 文本与 `structuredContent` 保持一致。计量最终发送文本，包含格式化空白和分页字段。

```typescript
let users = data.users;
let result = render(users);
while (users.length > 1 && result.text.length > CHARACTER_LIMIT) {
  users = users.slice(0, Math.ceil(users.length / 2));
  result = render(users);
}
```

`render(users)` 构造分页结果和对应格式的文本，详见[完整示例](#complete-example)。示例循环在只剩一条记录时停止，单条记录仍可能超限；示例没有覆盖这一边界。

<a id="errors"></a>
### 错误通道

- **工具错误**：结果含 `isError: true`，模型可读，因此文本应说明恢复方法。处理器可显式返回该字段，或抛出异常，由 SDK 将 `message` 转成结果文本。
- **协议错误**：JSON-RPC 错误由客户端应用处理，模型不可见。Resource 和 prompt 回调没有 `isError` 通道，应抛出 `ProtocolError`，见 [Resources 与 Prompts](#resources-and-prompts)。

---

<a id="complete-example"></a>
## 完整示例

单文件、两个工具、两种传输：`example_search_users` 展示分页、字符裁减和双输出格式；`example_get_user` 展示 `outputSchema`。

```typescript
#!/usr/bin/env node
/**
 * MCP server for the Example API.
 * Serves stdio by default, Streamable HTTP when TRANSPORT=http.
 */
import { createMcpExpressApp } from "@modelcontextprotocol/express";
import { toNodeHandler } from "@modelcontextprotocol/node";
import { createMcpHandler, McpServer } from "@modelcontextprotocol/server";
import { serveStdio } from "@modelcontextprotocol/server/stdio";
import * as z from "zod/v4";

const API_BASE_URL = "https://api.example.com/v1";
const API_KEY = process.env.EXAMPLE_API_KEY;
const CHARACTER_LIMIT = 25_000;

if (!API_KEY) {
  console.error("EXAMPLE_API_KEY environment variable is required");
  process.exit(1);
}

// ---- Upstream API client: module scope, shared by every server instance ----

async function apiRequest<T>(
  path: string,
  params: Record<string, string | number>,
  signal: AbortSignal
): Promise<T> {
  const url = new URL(`${API_BASE_URL}/${path}`);
  for (const [key, value] of Object.entries(params)) url.searchParams.set(key, String(value));

  let response: Response;
  try {
    response = await fetch(url, {
      headers: { Authorization: `Bearer ${API_KEY}`, Accept: "application/json" },
      // Aborts when the client cancels the call, or after 30 seconds
      signal: AbortSignal.any([signal, AbortSignal.timeout(30_000)])
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "TimeoutError") {
      throw new Error("The Example API did not respond within 30 seconds. Try again, or narrow the query.");
    }
    throw error;
  }
  if (!response.ok) throw new ApiError(response.status);
  return (await response.json()) as T;
}

// Thrown errors reach the model as the tool result's text, so say how to recover
function httpErrorMessage(status: number): string {
  switch (status) {
    case 401:
      return "The Example API rejected the API key. Check that EXAMPLE_API_KEY is valid.";
    case 403:
      return "Permission denied: this API key cannot access that resource.";
    case 404:
      return "Not found. Check the ID; example_search_users returns valid user IDs.";
    case 429:
      return "Rate limit exceeded. Wait a minute before making more requests.";
    default:
      return `The Example API returned HTTP ${status}.`;
  }
}

// Keeps the HTTP status so callers can tell a 404 from other failures
class ApiError extends Error {
  constructor(readonly status: number) {
    super(httpErrorMessage(status));
  }
}

// ---- Schemas and formatting ----

enum ResponseFormat {
  MARKDOWN = "markdown",
  JSON = "json"
}

const UserSchema = z.object({
  id: z.string(),
  name: z.string(),
  email: z.string(),
  team: z.string().optional(),
  active: z.boolean()
});

type User = z.infer<typeof UserSchema>;

const UserPageSchema = z.object({
  users: z.array(UserSchema),
  total: z.number()
});

function formatUser(user: User): string {
  const lines = [`## ${user.name} (${user.id})`, `- Email: ${user.email}`];
  if (user.team) lines.push(`- Team: ${user.team}`);
  if (!user.active) lines.push("- Inactive");
  return lines.join("\n");
}

// ---- Server factory: serveStdio calls it per connection, createMcpHandler per HTTP request ----

function createServer(): McpServer {
  const server = new McpServer({ name: "example-mcp-server", version: "1.0.0" });

  server.registerTool(
    "example_search_users",
    {
      title: "Search Users",
      description: `Search Example users by name or email.

Returns one page of matches. When more matches exist, the result says so and gives next_offset; call again with that offset for the next page.

Examples:
  - "Find people on the marketing team" -> query="marketing"
  - "Look up john@acme.com" -> query="john@acme.com"
Use example_get_user instead when you already have a user ID.`,
      inputSchema: z.strictObject({
        query: z.string().min(2).max(200).describe("Text to match against user names and emails"),
        limit: z.number().int().min(1).max(100).default(20).describe("Maximum number of users to return"),
        offset: z.number().int().min(0).default(0).describe("Number of matches to skip, for pagination"),
        response_format: z.enum(ResponseFormat).default(ResponseFormat.MARKDOWN)
          .describe("'markdown' for readable text, 'json' for structured data")
      }),
      annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: true }
    },
    async ({ query, limit, offset, response_format }, ctx) => {
      const raw = await apiRequest<unknown>("users/search", { q: query, limit, offset }, ctx.mcpReq.signal);
      const data = UserPageSchema.parse(raw); // Validates the upstream data and drops fields outside the schema

      // Builds the page for these users and its text in the requested format
      const render = (users: User[]) => {
        const nextOffset = offset + users.length;
        const hasMore = data.total > nextOffset;
        const page = {
          total: data.total,
          count: users.length,
          offset,
          users,
          has_more: hasMore,
          ...(hasMore ? { next_offset: nextOffset } : {})
        };
        if (response_format === ResponseFormat.JSON) return { page, text: JSON.stringify(page, null, 2) };
        const lines = [`# Users matching '${query}'`, `Showing ${users.length} of ${data.total}.`, ""];
        lines.push(users.map(formatUser).join("\n\n"));
        if (hasMore) lines.push("", `More results: call again with offset=${nextOffset}.`);
        return { page, text: lines.join("\n") };
      };

      // Stay under CHARACTER_LIMIT by returning fewer users; next_offset then points at the first one left out
      let users = data.users;
      let result = render(users);
      while (users.length > 1 && result.text.length > CHARACTER_LIMIT) {
        users = users.slice(0, Math.ceil(users.length / 2));
        result = render(users);
      }

      if (response_format === ResponseFormat.JSON) {
        return { content: [{ type: "text", text: result.text }], structuredContent: result.page };
      }
      if (users.length === 0) {
        return { content: [{ type: "text", text: `No users match '${query}'. Try a shorter or different query.` }] };
      }
      return { content: [{ type: "text", text: result.text }] };
    }
  );

  server.registerTool(
    "example_get_user",
    {
      title: "Get User",
      description: "Get one Example user by ID. Use example_search_users to find IDs.",
      inputSchema: z.strictObject({
        user_id: z.string().min(1).describe("User ID, e.g. 'U123456789'")
      }),
      outputSchema: UserSchema,
      annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: true }
    },
    async ({ user_id }, ctx) => {
      const raw = await apiRequest<unknown>(`users/${encodeURIComponent(user_id)}`, {}, ctx.mcpReq.signal);
      const user = UserSchema.parse(raw); // Validates the upstream data and drops fields outside the schema
      return {
        content: [{ type: "text", text: JSON.stringify(user, null, 2) }],
        structuredContent: user
      };
    }
  );

  return server;
}

// ---- Transport selection ----

if (process.env.TRANSPORT === "http") {
  const handler = createMcpHandler(createServer);
  const app = createMcpExpressApp(); // express.json() plus Host/Origin checks for localhost
  const nodeHandler = toNodeHandler(handler);
  app.all("/mcp", (req, res) => void nodeHandler(req, res, req.body));

  const port = Number(process.env.PORT ?? 3000);
  app.listen(port, "127.0.0.1", () => {
    console.error(`example-mcp-server listening on http://127.0.0.1:${port}/mcp`);
  });
} else {
  serveStdio(createServer);
  console.error("example-mcp-server running on stdio");
}
```

---

<a id="serving"></a>
## 传输与部署

<a id="stdio-local-servers"></a>
### stdio（本地服务）

`serveStdio(createServer)` 从 stdin 读取请求，向 stdout 写入响应。stdout 专用于协议，不能使用 `console.log` 输出日志，否则会破坏 JSON-RPC 流；日志使用 `console.error`。

<a id="streamable-http-remote-servers"></a>
### Streamable HTTP（远程服务）

`createMcpHandler(createServer)` 返回符合 Web 标准的 handler，由 `toNodeHandler` 适配 Express。

```typescript
const handler = createMcpHandler(createServer);
const app = createMcpExpressApp();
const nodeHandler = toNodeHandler(handler);
app.all("/mcp", (req, res) => void nodeHandler(req, res, req.body));
app.listen(3000, "127.0.0.1");
```

- 示例涉及 `2026-07-28` 协议和 `2025` 年代旧客户端共用工厂、无会话的模式；实际兼容范围须核对目标 SDK 版本。
- `createMcpExpressApp()` 安装 `express.json()`；绑定 localhost 时校验 `Host`、`Origin`，防御 DNS rebinding。监听全部接口时明确允许的主机：`createMcpExpressApp({ host: "0.0.0.0", allowedHosts: ["mcp.example.com"] })`。
- Hono 和 Fastify 适配包为 `@modelcontextprotocol/hono`、`@modelcontextprotocol/fastify`。
- Cloudflare Workers、Deno、Bun 等符合 Web 标准的运行时可直接 `export default handler`；仍需在入口添加 Host/Origin 检查，参阅 [Web 标准部署文档](https://ts.sdk.modelcontextprotocol.io/v2/serving/web-standard.md)。

<a id="authentication"></a>
### 鉴权

handler 本身不校验 token。服务暴露到 localhost 之外时，在路由前接入 `requireBearerAuth`。

```typescript
import { createMcpExpressApp, requireBearerAuth, type OAuthTokenVerifier } from "@modelcontextprotocol/express";
import { OAuthError, OAuthErrorCode, type AuthInfo } from "@modelcontextprotocol/server";

const serverUrl = new URL("https://mcp.example.com/mcp");

const verifier: OAuthTokenVerifier = {
  async verifyAccessToken(token): Promise<AuthInfo> {
    // Replace with JWT verification or token introspection against your authorization server
    const claims = await verifyWithYourAuthServer(token);
    if (!claims) throw new OAuthError(OAuthErrorCode.InvalidToken, "Unknown or expired token");
    return {
      token,
      clientId: claims.clientId,
      scopes: claims.scopes,
      expiresAt: claims.exp, // Required: tokens without an expiry are rejected
      resource: new URL(claims.aud) // Compared with expectedResource below
    };
  }
};

const app = createMcpExpressApp({ host: "0.0.0.0", allowedHosts: ["mcp.example.com"] });
const requireAuth = requireBearerAuth({ verifier, requiredScopes: ["mcp"], expectedResource: serverUrl });
app.all("/mcp", requireAuth, (req, res) => void nodeHandler(req, res, req.body));
```

- `verifyWithYourAuthServer` 需替换为实际 JWT 验签或授权服务器 token introspection；片段依赖前文的 `nodeHandler`。
- `AuthInfo` 提供 `expiresAt`；按示例，没有到期时间的 token 会被拒绝。
- `expectedResource` 只接受签发给当前服务的 token，拒绝面向其他服务的 token。
- 验证后的 `AuthInfo` 通过 `createMcpHandler(({ authInfo }) => ...)` 传给工厂，通过 `ctx.http?.authInfo` 传给工具；stdio 中为 undefined。
- OAuth 发现元数据和按工具区分 scopes，参阅 [oauth](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/oauth)、[scoped-tools](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/scoped-tools) 示例及[授权文档](https://ts.sdk.modelcontextprotocol.io/v2/serving/authorization.md)。

传输选择：宿主通过子进程启动的本地工具使用 stdio；远程服务和多客户端使用 Streamable HTTP。

---

<a id="resources-and-prompts"></a>
## Resources 与 Prompts

Resources 通过 URI 暴露只读数据，由客户端读取并加入上下文；Prompts 是用户按名称调用的消息模板；Tools 用于模型主动调用的操作，包括有副作用的操作。

```typescript
import { completable, ProtocolError, ProtocolErrorCode, ResourceNotFoundError, ResourceTemplate } from "@modelcontextprotocol/server";

// A resource at a fixed URI
server.registerResource(
  "example-teams",
  "example://teams",
  { title: "Teams", description: "Every team in the Example workspace", mimeType: "application/json" },
  async (uri, ctx) => {
    const teams = await apiRequest<unknown>("teams", {}, ctx.mcpReq.signal);
    return { contents: [{ uri: uri.href, mimeType: "application/json", text: JSON.stringify(teams) }] };
  }
);

// A URI template: the matched variables arrive as the second argument
server.registerResource(
  "example-user",
  new ResourceTemplate("example://users/{userId}", { list: undefined }),
  { title: "User profile", description: "One Example user by ID", mimeType: "application/json" },
  async (uri, { userId }, ctx) => {
    if (!/^U\d+$/.test(String(userId))) {
      throw new ProtocolError(ProtocolErrorCode.InvalidParams, `User IDs look like U123, got "${userId}"`);
    }
    const user = await apiRequest<unknown>(`users/${userId}`, {}, ctx.mcpReq.signal).catch((error: unknown) => {
      // Only a 404 means the resource is missing; a 401, 429, or timeout keeps its own error
      if (error instanceof ApiError && error.status === 404) throw new ResourceNotFoundError(uri.href);
      throw error;
    });
    return { contents: [{ uri: uri.href, mimeType: "application/json", text: JSON.stringify(user) }] };
  }
);

// A prompt; completable() lets clients autocomplete the argument as the user types
const TEAMS = ["engineering", "marketing", "sales"];

server.registerPrompt(
  "example_team_report",
  {
    title: "Team report",
    description: "Summarize who is on a team",
    argsSchema: z.object({
      team: completable(z.string().describe("Team name"), value => TEAMS.filter(team => team.startsWith(value)))
    })
  },
  async ({ team }) => ({
    messages: [
      {
        role: "user",
        content: { type: "text", text: `Use example_search_users to find everyone on the ${team} team, then summarize the team in a short table.` }
      }
    ]
  })
);
```

- 固定 URI 和 URI 模板均可注册。模板变量作为回调第二个参数传入；`completable()` 为 prompt 参数提供输入补全。
- 模板的 `list` 回调返回 `{ resources: [...] }`，其资源实例才会出现在 `resources/list`；`{ list: undefined }` 表示可读取但不列出。
- 参数错误抛 `ProtocolError`；仅将上游 404 映射为 `ResourceNotFoundError`，401、429、超时等保留原错误。
- 模板变量若转换为文件路径，读取前用 `realpath` 解析，并拒绝根目录之外的路径。
- 此扩展示例依赖前文的 `server`、`apiRequest`、`ApiError` 和 `z`；按服务工厂模式使用时，在工厂内完成注册。

<a id="notifications"></a>
## 通知

`registerTool`、`registerResource`、`registerPrompt` 返回的句柄在修改时发送对应的 `list_changed` 通知。

```typescript
const exportTool = server.registerTool(
  "example_export_data",
  { description: "Export workspace data (export-enabled plans only)" },
  async () => ({ content: [{ type: "text", text: "Export started" }] })
);
exportTool.disable(); // Sends notifications/tools/list_changed
exportTool.enable(); // So do enable(), update(), and remove()
```

`createMcpHandler` 下每个请求都有独立服务实例，因此应通过 handler 发布变化：`handler.notify.toolsChanged()`、`handler.notify.resourcesChanged()`。只在服务能力确实变化时发送通知。

---

<a id="verify-your-server"></a>
## 服务自检

编写自检脚本：启动构建后的服务，像客户端一样列出并调用工具，任一检查失败时以非零状态退出。实际开发中，每次修改后执行构建和自检，工具名及断言需适配实际服务。

```typescript
/**
 * Self-check: starts the built server over stdio, calls its tools, and exits non-zero on any failure.
 * Run with: npm run build && npm run smoke
 */
import { strict as assert } from "node:assert";
import { Client } from "@modelcontextprotocol/client";
import { getDefaultEnvironment, StdioClientTransport } from "@modelcontextprotocol/client/stdio";

const client = new Client({ name: "smoke-test", version: "1.0.0" });
await client.connect(
  new StdioClientTransport({
    command: "node",
    args: ["dist/index.js"],
    // The child gets only a safe default environment; pass the server's own variables explicitly
    env: { ...getDefaultEnvironment(), EXAMPLE_API_KEY: process.env.EXAMPLE_API_KEY ?? "" }
  })
);

const { tools } = await client.listTools();
assert.deepEqual(tools.map(tool => tool.name).sort(), ["example_get_user", "example_search_users"]);

const search = await client.callTool({
  name: "example_search_users",
  arguments: { query: "john", limit: 5, response_format: "json" }
});
assert.ok(!search.isError, `search failed: ${JSON.stringify(search.content)}`);
const page = search.structuredContent as { users: { id: string }[]; total: number };
assert.ok(Array.isArray(page.users), "search should return a users array");

if (page.users.length > 0) {
  const user = await client.callTool({ name: "example_get_user", arguments: { user_id: page.users[0].id } });
  assert.ok(!user.isError, `get_user failed: ${JSON.stringify(user.content)}`);
}

// Invalid arguments must come back as a tool error the model can read
const invalid = await client.callTool({ name: "example_search_users", arguments: { query: "j" } });
assert.equal(invalid.isError, true, "a one-character query should be rejected");

await client.close();
console.error("Smoke test passed");
```

- 用真实参数调用只读工具，并检查至少一个无效输入被拒绝。以上串行脚本不覆盖 HTTP 并发行为。
- `StdioClientTransport` 仅向子进程传递 `PATH`、`HOME` 等安全默认环境，API key 和其他配置需通过 `env` 显式传入。
- HTTP 服务可按示例命令启动（`TRANSPORT=http npm start`），再用 `@modelcontextprotocol/client` 的 `new StreamableHTTPClientTransport(new URL("http://127.0.0.1:3000/mcp"))` 连接。
- 手动探索命令为 `npx @modelcontextprotocol/inspector node dist/index.js`，会打开交互界面。
- 更多测试模式（含不启动子进程的进程内测试）见 `https://ts.sdk.modelcontextprotocol.io/v2/testing.md`。

---

<a id="more-features"></a>
## 更多能力

以下 SDK 示例覆盖相应服务端和客户端能力，使用时选取与目标依赖匹配的版本。

| 需求 | 示例 |
|---|---|
| 长任务进度、日志与取消 | [streaming](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/streaming) |
| 调用过程中向用户请求输入（elicitation） | [elicitation](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/elicitation) |
| 资源变化时通知订阅客户端 | [subscriptions](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/subscriptions) |
| OAuth 登录（authorization code flow） | [oauth](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/oauth) |
| 机器间 OAuth（client credentials） | [oauth-client-credentials](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/oauth-client-credentials) |
| 按工具要求不同 scopes | [scoped-tools](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/scoped-tools) |
| Hono 或其他符合 Web 标准的运行时 | [hono](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/hono)、[bearer-auth-web](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/bearer-auth-web) |
| 带会话的 2025 年代 HTTP 部署 | [standalone-get](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/standalone-get)、[sse-polling](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/sse-polling) |
| 集中展示全部服务能力的参考实现 | [todos-server](https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples/todos-server) |

---

<a id="migrating-a-v1-server"></a>
## 从 v1 迁移

迁移 `@modelcontextprotocol/sdk` 工程时，在包根目录执行官方 codemod，再处理标记项。

```bash
npx @modelcontextprotocol/codemod@latest v1-to-v2 .
grep -rn '@mcp-codemod-error' .   # Spots the codemod could not rewrite safely
npx tsc --noEmit
```

codemod 会重写导入、`package.json`、注册调用及处理器上下文访问；检查 `zod` 为 `^4.2.0` 或更高版本，再运行工程的格式化和测试流程。完整指南为 `https://ts.sdk.modelcontextprotocol.io/v2/migration/upgrade-to-v2.md`。这些版本要求和 codemod 行为沿用示例，实际迁移需核对目标版本。

---

<a id="quality-checklist"></a>
## 质量清单

下列项目供实际服务开发验收。

<a id="tool-design"></a>
### 工具设计

- [ ] 工具支持完整工作流，而非仅包装 API 端点。
- [ ] 工具名使用 snake_case，并带服务前缀。
- [ ] 每个工具有 `title`、说明适用场景的 `description` 和正确的 `annotations`。
- [ ] 输入使用带约束和 `.describe()` 的 Zod 对象 schema；需拒绝未知参数时使用 `z.strictObject`。
- [ ] 列表和搜索支持 `limit` / `offset` 分页，并返回 `next_offset`。
- [ ] 通过减少条目使响应符合 `CHARACTER_LIMIT`，同时处理单条记录超限边界。
- [ ] `structuredContent` 对应相同数据的 JSON 文本；仅对始终返回 JSON 的工具声明 `outputSchema`。
- [ ] 错误说明原因及恢复方法。

<a id="implementation"></a>
### 实现

- [ ] `createServer()` 每次返回新 `McpServer`，所有注册都在工厂内部完成；共享客户端位于模块级。
- [ ] 上游请求传入 `ctx.mcpReq.signal`，并设置超时。
- [ ] TypeScript 启用严格模式，不使用 `any`；进入 `structuredContent` 的上游数据经过校验。
- [ ] stdio 服务不向 stdout 输出协议外内容。
- [ ] HTTP 保留 Host/Origin 校验；暴露到 localhost 之外时增加 bearer 鉴权。

<a id="project"></a>
### 工程

- [ ] `package.json` 依赖 `@modelcontextprotocol/server`，而非 `@modelcontextprotocol/sdk`；`zod` 使用示例要求的 `^4.2.0` 或更高版本，并核对兼容性。
- [ ] 无 `@modelcontextprotocol/sdk/...` 或 `zod/v3` 导入。
- [ ] `bin` 指向 `dist/index.js`，`src/index.ts` 首行为 `#!/usr/bin/env node`。

<a id="verification"></a>
### 验证

- [ ] `npm run build` 无错误。
- [ ] 自检脚本针对构建产物执行并通过。
