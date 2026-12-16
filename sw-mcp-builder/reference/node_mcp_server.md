<!-- 已整理工作流程与示例说明。 -->

<a id="nodetypescript-mcp-server-implementation-guide"></a>
# Node/TypeScript MCP 服务实现指南

本指南面向 TypeScript SDK v1（`@modelcontextprotocol/sdk`），适用于已依赖 v1 的工程。使用 v2 的工程请参阅 [v2 指南](./node_mcp_server_v2.md)。实际 SDK 行为以目标工程锁定依赖和对应官方文档为准。

<a id="overview"></a>
## 概览

本文介绍 Node/TypeScript MCP 服务的工程结构、初始化、工具注册、Zod 输入校验、错误处理、传输与资源扩展，并提供代码示例和质量清单。

示例边界：片段需结合上下文使用；后文“完整示例”仍含描述和处理器占位，缺少 HTTP 所需的部分导入与依赖；`EXAMPLE_API_KEY` 虽被检查，却未由请求辅助函数写入鉴权头。资源和通知接口应按工程锁定的 SDK 核对，这些示例不能直接作为完整服务使用。

---

<a id="quick-reference"></a>
## 速查

<a id="key-imports"></a>
### 主要导入
```typescript
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StreamableHTTPServerTransport } from "@modelcontextprotocol/sdk/server/streamableHttp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import express from "express";
import { z } from "zod";
```

<a id="server-initialization"></a>
### 初始化服务
```typescript
const server = new McpServer({
  name: "service-mcp-server",
  version: "1.0.0"
});
```

<a id="tool-registration-pattern"></a>
### 工具注册模式
```typescript
server.registerTool(
  "tool_name",
  {
    title: "Tool Display Name",
    description: "What the tool does",
    inputSchema: { param: z.string() },
    outputSchema: { result: z.string() }
  },
  async ({ param }) => {
    const output = { result: `Processed: ${param}` };
    return {
      content: [{ type: "text", text: JSON.stringify(output) }],
      structuredContent: output // Modern pattern for structured data
    };
  }
);
```

---

<a id="mcp-typescript-sdk"></a>
## MCP TypeScript SDK

SDK 提供 `McpServer` 服务类、`registerTool` 工具注册、Zod 运行时校验及类型安全的处理器。

按示例建议，使用 `server.registerTool()`、`server.registerResource()`、`server.registerPrompt()`；避免旧式 `server.tool()`、`server.setRequestHandler(ListToolsRequestSchema, ...)` 或手动注册处理器。`register*` 方法统一处理 schema，并提供更好的类型约束。具体签名和弃用状态以对应 SDK 文档为准。

<a id="server-naming-convention"></a>
## 服务命名

使用 `{service}-mcp-server`：小写、连字符分隔，如 `github-mcp-server`、`jira-mcp-server`、`stripe-mcp-server`。名称应体现接入的服务/API，便于从任务推断；避免绑定单一功能，不包含版本号或日期。

<a id="project-structure"></a>
## 工程结构

```text
{service}-mcp-server/
├── package.json
├── tsconfig.json
├── README.md
├── src/
│   ├── index.ts          # Main entry point with McpServer initialization
│   ├── types.ts          # TypeScript type definitions and interfaces
│   ├── tools/            # Tool implementations (one file per domain)
│   ├── services/         # API clients and shared utilities
│   ├── schemas/          # Zod validation schemas
│   └── constants.ts      # Shared constants (API_URL, CHARACTER_LIMIT, etc.)
└── dist/                 # Built JavaScript files (entry point: dist/index.js)
```

<a id="tool-implementation"></a>
## 工具实现

<a id="tool-naming"></a>
### 工具命名

使用清晰、表达动作的 snake_case 名称，如 `search_users`、`create_project`、`get_channel_info`。添加服务前缀以避免冲突：`slack_send_message`、`github_create_issue`、`asana_list_tasks`。

<a id="tool-structure"></a>
### 工具结构

通过 `registerTool` 注册，明确提供 `title`、`description`、`inputSchema` 和 `annotations`。JSDoc 不会自动提取为 `description`。使用 Zod schema 做运行时输入校验，不以 JSON Schema 代替；为参数和返回值定义清晰类型。示例同时展示 Zod raw shape 和对象 schema，采用何种写法需以锁定版本签名为准。

```typescript
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";

const server = new McpServer({
  name: "example-mcp",
  version: "1.0.0"
});

// Zod schema for input validation
const UserSearchInputSchema = z.object({
  query: z.string()
    .min(2, "Query must be at least 2 characters")
    .max(200, "Query must not exceed 200 characters")
    .describe("Search string to match against names/emails"),
  limit: z.number()
    .int()
    .min(1)
    .max(100)
    .default(20)
    .describe("Maximum results to return"),
  offset: z.number()
    .int()
    .min(0)
    .default(0)
    .describe("Number of results to skip for pagination"),
  response_format: z.nativeEnum(ResponseFormat)
    .default(ResponseFormat.MARKDOWN)
    .describe("Output format: 'markdown' for human-readable or 'json' for machine-readable")
}).strict();

// Type definition from Zod schema
type UserSearchInput = z.infer<typeof UserSearchInputSchema>;

server.registerTool(
  "example_search_users",
  {
    title: "Search Example Users",
    description: `Search for users in the Example system by name, email, or team.

This tool searches across all user profiles in the Example platform, supporting partial matches and various search filters. It does NOT create or modify users, only searches existing ones.

Args:
  - query (string): Search string to match against names/emails
  - limit (number): Maximum results to return, between 1-100 (default: 20)
  - offset (number): Number of results to skip for pagination (default: 0)
  - response_format ('markdown' | 'json'): Output format (default: 'markdown')

Returns:
  For JSON format: Structured data with schema:
  {
    "total": number,           // Total number of matches found
    "count": number,           // Number of results in this response
    "offset": number,          // Current pagination offset
    "users": [
      {
        "id": string,          // User ID (e.g., "U123456789")
        "name": string,        // Full name (e.g., "John Doe")
        "email": string,       // Email address
        "team": string,        // Team name (optional)
        "active": boolean      // Whether user is active
      }
    ],
    "has_more": boolean,       // Whether more results are available
    "next_offset": number      // Offset for next page (if has_more is true)
  }

Examples:
  - Use when: "Find all marketing team members" -> params with query="team:marketing"
  - Use when: "Search for John's account" -> params with query="john"
  - Don't use when: You need to create a user (use example_create_user instead)

Error Handling:
  - Returns "Error: Rate limit exceeded" if too many requests (429 status)
  - Returns "No users found matching '<query>'" if search returns empty`,
    inputSchema: UserSearchInputSchema,
    annotations: {
      readOnlyHint: true,
      destructiveHint: false,
      idempotentHint: true,
      openWorldHint: true
    }
  },
  async (params: UserSearchInput) => {
    try {
      // Input validation is handled by Zod schema
      // Make API request using validated parameters
      const data = await makeApiRequest<any>(
        "users/search",
        "GET",
        undefined,
        {
          q: params.query,
          limit: params.limit,
          offset: params.offset
        }
      );

      const users = data.users || [];
      const total = data.total || 0;

      if (!users.length) {
        return {
          content: [{
            type: "text",
            text: `No users found matching '${params.query}'`
          }]
        };
      }

      // Prepare structured output
      const output = {
        total,
        count: users.length,
        offset: params.offset,
        users: users.map((user: any) => ({
          id: user.id,
          name: user.name,
          email: user.email,
          ...(user.team ? { team: user.team } : {}),
          active: user.active ?? true
        })),
        has_more: total > params.offset + users.length,
        ...(total > params.offset + users.length ? {
          next_offset: params.offset + users.length
        } : {})
      };

      // Format text representation based on requested format
      let textContent: string;
      if (params.response_format === ResponseFormat.MARKDOWN) {
        const lines = [`# User Search Results: '${params.query}'`, "",
          `Found ${total} users (showing ${users.length})`, ""];
        for (const user of users) {
          lines.push(`## ${user.name} (${user.id})`);
          lines.push(`- **Email**: ${user.email}`);
          if (user.team) lines.push(`- **Team**: ${user.team}`);
          lines.push("");
        }
        textContent = lines.join("\n");
      } else {
        textContent = JSON.stringify(output, null, 2);
      }

      return {
        content: [{ type: "text", text: textContent }],
        structuredContent: output // Modern pattern for structured data
      };
    } catch (error) {
      return {
        content: [{
          type: "text",
          text: handleApiError(error)
        }]
      };
    }
  }
);
```

<a id="zod-schemas-for-input-validation"></a>
## 用 Zod 校验输入

使用长度、范围、格式、枚举和默认值约束输入；`.strict()` 拒绝额外字段。

```typescript
import { z } from "zod";

// Basic schema with validation
const CreateUserSchema = z.object({
  name: z.string()
    .min(1, "Name is required")
    .max(100, "Name must not exceed 100 characters"),
  email: z.string()
    .email("Invalid email format"),
  age: z.number()
    .int("Age must be a whole number")
    .min(0, "Age cannot be negative")
    .max(150, "Age cannot be greater than 150")
}).strict();  // Use .strict() to forbid extra fields

// Enums
enum ResponseFormat {
  MARKDOWN = "markdown",
  JSON = "json"
}

const SearchSchema = z.object({
  response_format: z.nativeEnum(ResponseFormat)
    .default(ResponseFormat.MARKDOWN)
    .describe("Output format")
});

// Optional fields with defaults
const PaginationSchema = z.object({
  limit: z.number()
    .int()
    .min(1)
    .max(100)
    .default(20)
    .describe("Maximum results to return"),
  offset: z.number()
    .int()
    .min(0)
    .default(0)
    .describe("Number of results to skip")
});
```

<a id="response-format-options"></a>
## 响应格式

通过参数提供 Markdown 和 JSON 两种输出。

```typescript
enum ResponseFormat {
  MARKDOWN = "markdown",
  JSON = "json"
}

const inputSchema = z.object({
  query: z.string(),
  response_format: z.nativeEnum(ResponseFormat)
    .default(ResponseFormat.MARKDOWN)
    .describe("Output format: 'markdown' for human-readable or 'json' for machine-readable")
});
```

- **Markdown**：用标题、列表组织相关信息；日期转为易读格式，显示名后附 ID，省略冗长元数据。
- **JSON**：返回适合程序处理的完整结构，保留可用字段和元数据，字段名与类型保持一致。

示例搜索示例在 Markdown 模式下仍附 `structuredContent`，错误分支也未设置 `isError`；这些代码保持原样，实际实现时需核对输出契约和错误语义。

<a id="pagination-implementation"></a>
## 分页

列表工具接收 `limit` 和 `offset`，返回总量、本页数量及下一页位置。

```typescript
const ListSchema = z.object({
  limit: z.number().int().min(1).max(100).default(20),
  offset: z.number().int().min(0).default(0)
});

async function listItems(params: z.infer<typeof ListSchema>) {
  const data = await apiRequest(params.limit, params.offset);

  const response = {
    total: data.total,
    count: data.items.length,
    offset: params.offset,
    items: data.items,
    has_more: data.total > params.offset + data.items.length,
    next_offset: data.total > params.offset + data.items.length
      ? params.offset + data.items.length
      : undefined
  };

  return JSON.stringify(response, null, 2);
}
```

<a id="character-limits-and-truncation"></a>
## 字符上限与裁减

用 `CHARACTER_LIMIT` 控制响应体积，裁减时说明原因，并提示分页或增加筛选条件。下例仅演示一次减半，且依赖外部变量；它不保证最终响应一定低于上限。

```typescript
// At module level in constants.ts
export const CHARACTER_LIMIT = 25000;  // Maximum response size in characters

async function searchTool(params: SearchInput) {
  let result = generateResponse(data);

  // Check character limit and truncate if needed
  if (result.length > CHARACTER_LIMIT) {
    const truncatedData = data.slice(0, Math.max(1, data.length / 2));
    response.data = truncatedData;
    response.truncated = true;
    response.truncation_message =
      `Response truncated from ${data.length} to ${truncatedData.length} items. ` +
      `Use 'offset' parameter or add filters to see more results.`;
    result = JSON.stringify(response, null, 2);
  }

  return result;
}
```

<a id="error-handling"></a>
## 错误处理

错误应说明原因和可采取的动作，区分资源不存在、权限不足、限流、超时与其他错误。

```typescript
import axios, { AxiosError } from "axios";

function handleApiError(error: unknown): string {
  if (error instanceof AxiosError) {
    if (error.response) {
      switch (error.response.status) {
        case 404:
          return "Error: Resource not found. Please check the ID is correct.";
        case 403:
          return "Error: Permission denied. You don't have access to this resource.";
        case 429:
          return "Error: Rate limit exceeded. Please wait before making more requests.";
        default:
          return `Error: API request failed with status ${error.response.status}`;
      }
    } else if (error.code === "ECONNABORTED") {
      return "Error: Request timed out. Please try again.";
    }
  }
  return `Error: Unexpected error occurred: ${error instanceof Error ? error.message : String(error)}`;
}
```

<a id="shared-utilities"></a>
## 共享辅助函数

将 API 请求等公共逻辑集中封装，供各工具复用。

```typescript
// Shared API request function
async function makeApiRequest<T>(
  endpoint: string,
  method: "GET" | "POST" | "PUT" | "DELETE" = "GET",
  data?: any,
  params?: any
): Promise<T> {
  try {
    const response = await axios({
      method,
      url: `${API_BASE_URL}/${endpoint}`,
      data,
      params,
      timeout: 30000,
      headers: {
        "Content-Type": "application/json",
        "Accept": "application/json"
      }
    });
    return response.data;
  } catch (error) {
    throw error;
  }
}
```

<a id="asyncawait-best-practices"></a>
## async/await 实践

网络和 I/O 操作优先使用 async/await，便于阅读和维护。

```typescript
// Good: Async network request
async function fetchData(resourceId: string): Promise<ResourceData> {
  const response = await axios.get(`${API_URL}/resource/${resourceId}`);
  return response.data;
}

// Bad: Promise chains
function fetchData(resourceId: string): Promise<ResourceData> {
  return axios.get(`${API_URL}/resource/${resourceId}`)
    .then(response => response.data);  // Harder to read and maintain
}
```

<a id="typescript-best-practices"></a>
## TypeScript 实践

1. 在 `tsconfig.json` 启用严格模式，并为数据结构定义接口。
2. 使用具体类型或 `unknown`，避免 `any`；外部数据用 Zod 做运行时校验。
3. 复杂类型判断使用类型守卫，异常处理先判断错误类型。
4. 异步函数明确 `Promise<T>` 返回类型；使用 `?.` 和 `??` 处理可空值。

下例同时保留正确写法与反例；同名函数用于对照，不能直接拼成一个实现。

```typescript
// Good: Type-safe with Zod and interfaces
interface UserResponse {
  id: string;
  name: string;
  email: string;
  team?: string;
  active: boolean;
}

const UserSchema = z.object({
  id: z.string(),
  name: z.string(),
  email: z.string().email(),
  team: z.string().optional(),
  active: z.boolean()
});

type User = z.infer<typeof UserSchema>;

async function getUser(id: string): Promise<User> {
  const data = await apiCall(`/users/${id}`);
  return UserSchema.parse(data);  // Runtime validation
}

// Bad: Using any
async function getUser(id: string): Promise<any> {
  return await apiCall(`/users/${id}`);  // No type safety
}
```

<a id="package-configuration"></a>
## 工程配置

<a id="packagejson"></a>
### package.json

```json
{
  "name": "{service}-mcp-server",
  "version": "1.0.0",
  "description": "MCP server for {Service} API integration",
  "type": "module",
  "main": "dist/index.js",
  "scripts": {
    "start": "node dist/index.js",
    "dev": "tsx watch src/index.ts",
    "build": "tsc",
    "clean": "rm -rf dist"
  },
  "engines": {
    "node": ">=18"
  },
  "dependencies": {
    "@modelcontextprotocol/sdk": "^1.6.1",
    "axios": "^1.7.9",
    "zod": "^3.23.8"
  },
  "devDependencies": {
    "@types/node": "^22.10.0",
    "tsx": "^4.19.2",
    "typescript": "^5.7.2"
  }
}
```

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
    "declarationMap": true,
    "sourceMap": true,
    "allowSyntheticDefaultImports": true
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules", "dist"]
}
```

<a id="complete-example"></a>
## 完整示例

保留示例整体结构：共享请求函数、错误映射、工具注册、环境变量检查及两种传输入口。使用时需补齐开头已说明的占位、导入、依赖和鉴权；示例的 `CHARACTER_LIMIT` 在此段仅声明，未接入处理器。

```typescript
#!/usr/bin/env node
/**
 * MCP Server for Example Service.
 *
 * This server provides tools to interact with Example API, including user search,
 * project management, and data export capabilities.
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import axios, { AxiosError } from "axios";

// Constants
const API_BASE_URL = "https://api.example.com/v1";
const CHARACTER_LIMIT = 25000;

// Enums
enum ResponseFormat {
  MARKDOWN = "markdown",
  JSON = "json"
}

// Zod schemas
const UserSearchInputSchema = z.object({
  query: z.string()
    .min(2, "Query must be at least 2 characters")
    .max(200, "Query must not exceed 200 characters")
    .describe("Search string to match against names/emails"),
  limit: z.number()
    .int()
    .min(1)
    .max(100)
    .default(20)
    .describe("Maximum results to return"),
  offset: z.number()
    .int()
    .min(0)
    .default(0)
    .describe("Number of results to skip for pagination"),
  response_format: z.nativeEnum(ResponseFormat)
    .default(ResponseFormat.MARKDOWN)
    .describe("Output format: 'markdown' for human-readable or 'json' for machine-readable")
}).strict();

type UserSearchInput = z.infer<typeof UserSearchInputSchema>;

// Shared utility functions
async function makeApiRequest<T>(
  endpoint: string,
  method: "GET" | "POST" | "PUT" | "DELETE" = "GET",
  data?: any,
  params?: any
): Promise<T> {
  try {
    const response = await axios({
      method,
      url: `${API_BASE_URL}/${endpoint}`,
      data,
      params,
      timeout: 30000,
      headers: {
        "Content-Type": "application/json",
        "Accept": "application/json"
      }
    });
    return response.data;
  } catch (error) {
    throw error;
  }
}

function handleApiError(error: unknown): string {
  if (error instanceof AxiosError) {
    if (error.response) {
      switch (error.response.status) {
        case 404:
          return "Error: Resource not found. Please check the ID is correct.";
        case 403:
          return "Error: Permission denied. You don't have access to this resource.";
        case 429:
          return "Error: Rate limit exceeded. Please wait before making more requests.";
        default:
          return `Error: API request failed with status ${error.response.status}`;
      }
    } else if (error.code === "ECONNABORTED") {
      return "Error: Request timed out. Please try again.";
    }
  }
  return `Error: Unexpected error occurred: ${error instanceof Error ? error.message : String(error)}`;
}

// Create MCP server instance
const server = new McpServer({
  name: "example-mcp",
  version: "1.0.0"
});

// Register tools
server.registerTool(
  "example_search_users",
  {
    title: "Search Example Users",
    description: `[Full description as shown above]`,
    inputSchema: UserSearchInputSchema,
    annotations: {
      readOnlyHint: true,
      destructiveHint: false,
      idempotentHint: true,
      openWorldHint: true
    }
  },
  async (params: UserSearchInput) => {
    // Implementation as shown above
  }
);

// Main function
// For stdio (local):
async function runStdio() {
  if (!process.env.EXAMPLE_API_KEY) {
    console.error("ERROR: EXAMPLE_API_KEY environment variable is required");
    process.exit(1);
  }

  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("MCP server running via stdio");
}

// For streamable HTTP (remote):
async function runHTTP() {
  if (!process.env.EXAMPLE_API_KEY) {
    console.error("ERROR: EXAMPLE_API_KEY environment variable is required");
    process.exit(1);
  }

  const app = express();
  app.use(express.json());

  app.post('/mcp', async (req, res) => {
    const transport = new StreamableHTTPServerTransport({
      sessionIdGenerator: undefined,
      enableJsonResponse: true
    });
    res.on('close', () => transport.close());
    await server.connect(transport);
    await transport.handleRequest(req, res, req.body);
  });

  const port = parseInt(process.env.PORT || '3000');
  app.listen(port, () => {
    console.error(`MCP server running on http://localhost:${port}/mcp`);
  });
}

// Choose transport based on environment
const transport = process.env.TRANSPORT || 'stdio';
if (transport === 'http') {
  runHTTP().catch(error => {
    console.error("Server error:", error);
    process.exit(1);
  });
} else {
  runStdio().catch(error => {
    console.error("Server error:", error);
    process.exit(1);
  });
}
```

---

<a id="advanced-mcp-features"></a>
## MCP 扩展能力

<a id="resource-registration"></a>
### 注册资源

将数据暴露为 URI 资源，支持按模板读取和动态列举。

```typescript
import { ResourceTemplate } from "@modelcontextprotocol/sdk/types.js";

// Register a resource with URI template
server.registerResource(
  {
    uri: "file://documents/{name}",
    name: "Document Resource",
    description: "Access documents by name",
    mimeType: "text/plain"
  },
  async (uri: string) => {
    // Extract parameter from URI
    const match = uri.match(/^file:\/\/documents\/(.+)$/);
    if (!match) {
      throw new Error("Invalid URI format");
    }

    const documentName = match[1];
    const content = await loadDocument(documentName);

    return {
      contents: [{
        uri,
        mimeType: "text/plain",
        text: content
      }]
    };
  }
);

// List available resources dynamically
server.registerResourceList(async () => {
  const documents = await getAvailableDocuments();
  return {
    resources: documents.map(doc => ({
      uri: `file://documents/${doc.name}`,
      name: doc.name,
      mimeType: "text/plain",
      description: doc.description
    }))
  };
});
```

**Resources 与 Tools 的选择**：简单 URI 参数、较静态或模板化的数据适合 Resources；需要复杂校验、业务逻辑、副作用或工作流的操作适合 Tools。示例 v1 仅提及 `registerPrompt()`，未提供 prompt 示例；资源与 prompt 的完整示例另见 [v2 指南](./node_mcp_server_v2.md#resources-and-prompts)，接口不可直接混用。

<a id="transport-options"></a>
### 传输方式

示例介绍 Streamable HTTP 和 stdio 两种方式。

<a id="streamable-http-recommended-for-remote-servers"></a>
#### Streamable HTTP（远程服务）

```typescript
import { StreamableHTTPServerTransport } from "@modelcontextprotocol/sdk/server/streamableHttp.js";
import express from "express";

const app = express();
app.use(express.json());

app.post('/mcp', async (req, res) => {
  // Create new transport for each request (stateless, prevents request ID collisions)
  const transport = new StreamableHTTPServerTransport({
    sessionIdGenerator: undefined,
    enableJsonResponse: true
  });

  res.on('close', () => transport.close());

  await server.connect(transport);
  await transport.handleRequest(req, res, req.body);
});

app.listen(3000);
```

保留每次请求创建 transport、关闭响应时关闭 transport 的生命周期写法。此片段复用外部 `server`，未展示鉴权、Host/Origin 校验或并发隔离；部署前需结合锁定 SDK 的生命周期约束完善。

<a id="stdio-for-local-integrations"></a>
#### stdio（本地集成）

```typescript
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";

const transport = new StdioServerTransport();
await server.connect(transport);
```

Streamable HTTP 适用于 Web 服务、远程访问和多客户端；stdio 适用于命令行、本地开发及子进程集成。

<a id="notification-support"></a>
### 通知

状态变化时通知客户端，仅在服务能力确实变化时发送，避免无意义通知。

```typescript
// Notify when tools list changes
server.notification({
  method: "notifications/tools/list_changed"
});

// Notify when resources change
server.notification({
  method: "notifications/resources/list_changed"
});
```

---

<a id="code-best-practices"></a>
## 代码实践

<a id="code-composability-and-reusability"></a>
### 可组合与复用

将跨工具使用的 API 客户端、错误处理、鉴权/授权、分页、筛选、字段选择以及 Markdown/JSON 格式化提取为共享函数；业务逻辑也应能独立组合。相同逻辑重复出现时就提取，避免在工具间复制实现。

<a id="building-and-running"></a>
## 构建与运行

TypeScript 应先构建再运行，完成实现前确认构建成功。

```bash
# Build the project
npm run build

# Run the server
npm start

# Development with auto-reload
npm run dev
```

<a id="quality-checklist"></a>
## 质量清单

下列项目供实际服务开发验收。

<a id="strategic-design"></a>
### 设计

- [ ] 工具支持完整工作流，而非仅逐一包装 API 端点。
- [ ] 名称符合自然任务划分，适当使用易读标识符。
- [ ] 响应格式节省 agent 上下文；错误提示能引导正确使用。

<a id="implementation-quality"></a>
### 实现质量

- [ ] 优先实现最重要、最有价值的工具。
- [ ] 全部工具使用 `registerTool`，完整提供 `title`、`description`、`inputSchema`、`annotations`。
- [ ] 正确设置 `readOnlyHint`、`destructiveHint`、`idempotentHint`、`openWorldHint`。
- [ ] Zod 输入 schema 具备合理约束、明确错误信息及 `.strict()` 校验。
- [ ] 描述说明输入输出类型、返回示例及完整 schema。
- [ ] 错误信息清晰，并说明恢复方法。

<a id="typescript-quality"></a>
### TypeScript 质量

- [ ] 数据结构有接口，`tsconfig.json` 启用严格模式。
- [ ] 用具体类型或 `unknown` 代替 `any`。
- [ ] 异步函数明确返回 `Promise<T>`。
- [ ] 正确使用错误类型判断，如 `axios.isAxiosError`、`z.ZodError`。

<a id="advanced-features-where-applicable"></a>
### 扩展能力（按需）

- [ ] 合适的数据端点注册为 Resources。
- [ ] 正确配置 stdio 或 Streamable HTTP。
- [ ] 动态能力变化实现通知。
- [ ] 实现符合 SDK 接口的类型约束。

<a id="project-configuration"></a>
### 工程配置

- [ ] `package.json` 包含所需依赖。
- [ ] 构建在 `dist/` 生成可运行 JavaScript，入口为 `dist/index.js`。
- [ ] 服务名称符合 `{service}-mcp-server`。
- [ ] `tsconfig.json` 配置正确且启用严格模式。

<a id="code-quality"></a>
### 代码质量

- [ ] 列表按需分页；大结果集提供筛选。
- [ ] 大响应检查 `CHARACTER_LIMIT`，裁减时给出说明。
- [ ] 网络请求处理超时和连接错误。
- [ ] 公共逻辑已提取，相似操作的返回类型一致。

<a id="testing-and-build"></a>
### 测试与构建

- [ ] `npm run build` 无错误。
- [ ] `dist/index.js` 已生成且可执行。
- [ ] 按示例检查项使用 `node dist/index.js --help` 检查启动；注意示例本身未实现 `--help` 参数处理。
- [ ] 所有导入可解析。
- [ ] 示例工具调用符合预期。
