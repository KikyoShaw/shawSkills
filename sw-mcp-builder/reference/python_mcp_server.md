# Python MCP 服务器实现指南

<!-- 已整理实现说明并保留示例接口。 -->

<a id="python-mcp-server-implementation-guide"></a>
<a id="overview"></a>
## 概述

本文介绍使用 MCP Python SDK 实现服务器的做法，包括服务器初始化、工具注册、Pydantic 输入校验、错误处理和完整结构示例。

示例以 `mcp.server.fastmcp`、Pydantic v2 API 和 `httpx` 为基础。片段可能省略导入、辅助函数或外部服务实现；示例域名、占位内容和版本相关调用需要按目标工程补齐或核对。本文不声称原稿对应最新 SDK，也不保证全部片段可以直接独立运行。

---

<a id="quick-reference"></a>
## 速查

<a id="key-imports"></a>
### 关键导入

```python
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, List, Dict, Any
from enum import Enum
import httpx
```

<a id="server-initialization"></a>
### 服务器初始化

```python
mcp = FastMCP("service_mcp")
```

<a id="tool-registration-pattern"></a>
### 工具注册模式

```python
@mcp.tool(name="tool_name", annotations={...})
async def tool_function(params: InputModel) -> str:
    # Implementation
    pass
```

这里的 `InputModel`、`annotations={...}` 和函数体是结构占位，实际实现需提供具体模型、注解及业务逻辑。

---

<a id="mcp-python-sdk-and-fastmcp"></a>
## MCP Python SDK 与 FastMCP

官方 MCP Python SDK 提供用于构建服务器的高层框架 FastMCP。与目标版本匹配时，可利用以下能力：

- 从函数签名和 docstring 生成工具描述与 `inputSchema`。
- 集成 Pydantic 模型进行输入校验。
- 使用 `@mcp.tool` 装饰器注册工具。

完整 SDK 文档可参考以下官方地址；实现时应选择与目标依赖版本对应的文档，`main` 分支内容不等于工程安装的版本。本次未联网读取该地址。

`https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md`

<a id="server-naming-convention"></a>
## 服务器命名约定

Python MCP 服务器采用 `{service}_mcp` 格式，使用小写字母和下划线，例如 `github_mcp`、`jira_mcp`、`stripe_mcp`。

名称应概括服务整体，描述所集成的服务或 API，便于从任务描述中推断；不局限于某个具体功能，也不附带版本号或日期。

<a id="tool-implementation"></a>
## 工具实现

<a id="tool-naming"></a>
### 工具命名

使用 snake_case 和明确的动作名称，例如 `search_users`、`create_project`、`get_channel_info`。为防止与其他服务器的工具重名，加入服务前缀：

- 使用 `slack_send_message`，避免仅命名为 `send_message`。
- 使用 `github_create_issue`，避免仅命名为 `create_issue`。
- 使用 `asana_list_tasks`，避免仅命名为 `list_tasks`。

<a id="tool-structure-with-fastmcp"></a>
### 使用 FastMCP 定义工具

通过 `@mcp.tool` 注册工具，并使用 Pydantic 模型校验输入。以下代码保留原稿的导入、字段、约束、注解和函数签名；`Field` 参数及装饰器对注解的接受方式需要与目标依赖版本核对。

```python
from pydantic import BaseModel, Field, ConfigDict
from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP("example_mcp")

# Define Pydantic model for input validation
class ServiceToolInput(BaseModel):
    '''Input model for service tool operation.'''
    model_config = ConfigDict(
        str_strip_whitespace=True,  # Auto-strip whitespace from strings
        validate_assignment=True,    # Validate on assignment
        extra='forbid'              # Forbid extra fields
    )

    param1: str = Field(..., description="First parameter description (e.g., 'user123', 'project-abc')", min_length=1, max_length=100)
    param2: Optional[int] = Field(default=None, description="Optional integer parameter with constraints", ge=0, le=1000)
    tags: Optional[List[str]] = Field(default_factory=list, description="List of tags to apply", max_items=10)

@mcp.tool(
    name="service_tool_name",
    annotations={
        "title": "Human-Readable Tool Title",
        "readOnlyHint": True,     # Tool does not modify environment
        "destructiveHint": False,  # Tool does not perform destructive operations
        "idempotentHint": True,    # Repeated calls have no additional effect
        "openWorldHint": False     # Tool does not interact with external entities
    }
)
async def service_tool_name(params: ServiceToolInput) -> str:
    '''Tool description automatically becomes the 'description' field.

    This tool performs a specific operation on the service. It validates all inputs
    using the ServiceToolInput Pydantic model before processing.

    Args:
        params (ServiceToolInput): Validated input parameters containing:
            - param1 (str): First parameter description
            - param2 (Optional[int]): Optional parameter with default
            - tags (Optional[List[str]]): List of tags

    Returns:
        str: JSON-formatted response containing operation results
    '''
    # Implementation here
    pass
```

<a id="pydantic-v2-key-features"></a>
## Pydantic v2 关键用法

以下约定面向使用 Pydantic v2 API 的工程；旧接口的弃用状态和具体兼容性以所用版本为准。

- 使用 `model_config`，替代嵌套的 `Config` 类。
- 使用 `field_validator`，替代旧的 `validator`。
- 使用 `model_dump()`，替代旧的 `dict()`。
- 对示例中的字段校验器使用 `@classmethod`，并明确参数和返回值的类型注解；其他校验器模式的签名按目标版本文档处理。

```python
from pydantic import BaseModel, Field, field_validator, ConfigDict

class CreateUserInput(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True
    )

    name: str = Field(..., description="User's full name", min_length=1, max_length=100)
    email: str = Field(..., description="User's email address", pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    age: int = Field(..., description="User's age", ge=0, le=150)

    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Email cannot be empty")
        return v.lower()
```

<a id="response-format-options"></a>
## 响应格式选项

通过明确的枚举和输入字段支持多种输出格式。下面的 `response_format` 是工具自行定义的参数，不应假设 SDK 会自动为所有工具提供该参数。

```python
from enum import Enum

class ResponseFormat(str, Enum):
    '''Output format for tool responses.'''
    MARKDOWN = "markdown"
    JSON = "json"

class UserSearchInput(BaseModel):
    query: str = Field(..., description="Search query")
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable"
    )
```

**Markdown 格式**：

- 使用标题、列表和适当排版提高可读性，并按逻辑组织关联信息。
- 将时间戳转为人可读的时间，例如 `2024-01-15 10:30:00 UTC`，避免直接展示 epoch 数值。
- 展示名称，并在括号中附上 ID，例如 `@john.doe (U123456)`。
- 省略冗长元数据，例如只展示一个头像 URL，而不是列出所有尺寸。

**JSON 格式**：

- 返回适合程序处理的完整结构化数据。
- 包含可用字段和元数据。
- 保持字段名称与类型一致。

<a id="pagination-implementation"></a>
## 分页实现

列举资源时，遵守 `limit` 和 `offset`，并在响应中返回总数、本页条数、当前偏移和下一页信息。以下片段保留原稿字段，依赖工程提供 `api_request` 和 `json` 导入；通用指南中的 `total_count` 在此示例里写作 `total`，实际接口应明确并保持一致。

```python
class ListInput(BaseModel):
    limit: Optional[int] = Field(default=20, description="Maximum results to return", ge=1, le=100)
    offset: Optional[int] = Field(default=0, description="Number of results to skip for pagination", ge=0)

async def list_items(params: ListInput) -> str:
    # Make API request with pagination
    data = await api_request(limit=params.limit, offset=params.offset)

    # Return pagination info
    response = {
        "total": data["total"],
        "count": len(data["items"]),
        "offset": params.offset,
        "items": data["items"],
        "has_more": data["total"] > params.offset + len(data["items"]),
        "next_offset": params.offset + len(data["items"]) if data["total"] > params.offset + len(data["items"]) else None
    }
    return json.dumps(response, indent=2)
```

<a id="error-handling"></a>
## 错误处理

错误提示应清楚、具体，并指导调用方采取下一步操作。示例分别处理资源不存在、权限不足、限流、超时及其他错误，避免直接暴露内部异常详情。

```python
def _handle_api_error(e: Exception) -> str:
    '''Consistent error formatting across all tools.'''
    if isinstance(e, httpx.HTTPStatusError):
        if e.response.status_code == 404:
            return "Error: Resource not found. Please check the ID is correct."
        elif e.response.status_code == 403:
            return "Error: Permission denied. You don't have access to this resource."
        elif e.response.status_code == 429:
            return "Error: Rate limit exceeded. Please wait before making more requests."
        return f"Error: API request failed with status {e.response.status_code}"
    elif isinstance(e, httpx.TimeoutException):
        return "Error: Request timed out. Please try again."
    return f"Error: Unexpected error occurred: {type(e).__name__}"
```

该辅助函数返回普通字符串；是否将工具执行错误标记为 `isError`，还需按目标 SDK 和工具结果契约处理，不能仅凭字符串以 `Error:` 开头就认定协议错误标记已设置。

<a id="shared-utilities"></a>
## 共享辅助函数

将公共 API 请求、错误处理等能力提取为可复用函数。下例通过异步上下文管理器管理 HTTP 客户端，设置超时，检查 HTTP 状态后解析 JSON；详细复用检查项集中在后文的“代码组合与复用”。

```python
# Shared API request function
async def _make_api_request(endpoint: str, method: str = "GET", **kwargs) -> dict:
    '''Reusable function for all API calls.'''
    async with httpx.AsyncClient() as client:
        response = await client.request(
            method,
            f"{API_BASE_URL}/{endpoint}",
            timeout=30.0,
            **kwargs
        )
        response.raise_for_status()
        return response.json()
```

<a id="asyncawait-best-practices"></a>
## async/await 最佳实践

网络请求及其他 I/O 操作优先使用异步接口与 async/await，避免在异步处理路径中执行阻塞调用。

```python
# Good: Async network request
async def fetch_data(resource_id: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}/resource/{resource_id}")
        response.raise_for_status()
        return response.json()

# Bad: Synchronous request
def fetch_data(resource_id: str) -> dict:
    response = requests.get(f"{API_URL}/resource/{resource_id}")  # Blocks
    return response.json()
```

<a id="type-hints"></a>
## 类型注解

为函数参数与返回值提供完整的类型注解。

```python
from typing import Optional, List, Dict, Any

async def get_user(user_id: str) -> Dict[str, Any]:
    data = await fetch_user(user_id)
    return {"id": data["id"], "name": data["name"]}
```

<a id="tool-docstrings"></a>
## 工具 docstring

每个工具都应提供完整的 docstring，明确功能边界、输入与输出类型、返回 schema、适用与不适用场景，以及错误行为。下面保留原稿文案，方便对照示例接口；实现时需使描述与真实代码一致，不能把文中列出的错误处理自动视为已经实现。

```python
async def search_users(params: UserSearchInput) -> str:
    '''
    Search for users in the Example system by name, email, or team.

    This tool searches across all user profiles in the Example platform,
    supporting partial matches and various search filters. It does NOT
    create or modify users, only searches existing ones.

    Args:
        params (UserSearchInput): Validated input parameters containing:
            - query (str): Search string to match against names/emails (e.g., "john", "@example.com", "team:marketing")
            - limit (Optional[int]): Maximum results to return, between 1-100 (default: 20)
            - offset (Optional[int]): Number of results to skip for pagination (default: 0)

    Returns:
        str: JSON-formatted string containing search results with the following schema:

        Success response:
        {
            "total": int,           # Total number of matches found
            "count": int,           # Number of results in this response
            "offset": int,          # Current pagination offset
            "users": [
                {
                    "id": str,      # User ID (e.g., "U123456789")
                    "name": str,    # Full name (e.g., "John Doe")
                    "email": str,   # Email address (e.g., "john@example.com")
                    "team": str     # Team name (e.g., "Marketing") - optional
                }
            ]
        }

        Error response:
        "Error: <error message>" or "No users found matching '<query>'"

    Examples:
        - Use when: "Find all marketing team members" -> params with query="team:marketing"
        - Use when: "Search for John's account" -> params with query="john"
        - Don't use when: You need to create a user (use example_create_user instead)
        - Don't use when: You have a user ID and need full details (use example_get_user instead)

    Error Handling:
        - Input validation errors are handled by Pydantic model
        - Returns "Error: Rate limit exceeded" if too many requests (429 status)
        - Returns "Error: Invalid API authentication" if API key is invalid (401 status)
        - Returns formatted list of results or "No users found matching 'query'"
    '''
```

<a id="complete-example"></a>
## 完整结构示例

以下保留原稿的 Python MCP 服务器示例，展示输入模型、公共请求与错误处理、工具注册、响应格式选择和运行入口的组合方式。它实际展开的是用户搜索工具；模块说明中提到的项目管理和数据导出并未在此实现。`api.example.com` 是示例地址，工具 docstring 仍有占位内容；认证、实际 API、完整分页元数据及依赖兼容性需要工程自行落实，本次未验证其可运行性。

```python
#!/usr/bin/env python3
'''
MCP Server for Example Service.

This server provides tools to interact with Example API, including user search,
project management, and data export capabilities.
'''

from typing import Optional, List, Dict, Any
from enum import Enum
import httpx
from pydantic import BaseModel, Field, field_validator, ConfigDict
from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP("example_mcp")

# Constants
API_BASE_URL = "https://api.example.com/v1"

# Enums
class ResponseFormat(str, Enum):
    '''Output format for tool responses.'''
    MARKDOWN = "markdown"
    JSON = "json"

# Pydantic Models for Input Validation
class UserSearchInput(BaseModel):
    '''Input model for user search operations.'''
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True
    )

    query: str = Field(..., description="Search string to match against names/emails", min_length=2, max_length=200)
    limit: Optional[int] = Field(default=20, description="Maximum results to return", ge=1, le=100)
    offset: Optional[int] = Field(default=0, description="Number of results to skip for pagination", ge=0)
    response_format: ResponseFormat = Field(default=ResponseFormat.MARKDOWN, description="Output format")

    @field_validator('query')
    @classmethod
    def validate_query(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Query cannot be empty or whitespace only")
        return v.strip()

# Shared utility functions
async def _make_api_request(endpoint: str, method: str = "GET", **kwargs) -> dict:
    '''Reusable function for all API calls.'''
    async with httpx.AsyncClient() as client:
        response = await client.request(
            method,
            f"{API_BASE_URL}/{endpoint}",
            timeout=30.0,
            **kwargs
        )
        response.raise_for_status()
        return response.json()

def _handle_api_error(e: Exception) -> str:
    '''Consistent error formatting across all tools.'''
    if isinstance(e, httpx.HTTPStatusError):
        if e.response.status_code == 404:
            return "Error: Resource not found. Please check the ID is correct."
        elif e.response.status_code == 403:
            return "Error: Permission denied. You don't have access to this resource."
        elif e.response.status_code == 429:
            return "Error: Rate limit exceeded. Please wait before making more requests."
        return f"Error: API request failed with status {e.response.status_code}"
    elif isinstance(e, httpx.TimeoutException):
        return "Error: Request timed out. Please try again."
    return f"Error: Unexpected error occurred: {type(e).__name__}"

# Tool definitions
@mcp.tool(
    name="example_search_users",
    annotations={
        "title": "Search Example Users",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def example_search_users(params: UserSearchInput) -> str:
    '''Search for users in the Example system by name, email, or team.

    [Full docstring as shown above]
    '''
    try:
        # Make API request using validated parameters
        data = await _make_api_request(
            "users/search",
            params={
                "q": params.query,
                "limit": params.limit,
                "offset": params.offset
            }
        )

        users = data.get("users", [])
        total = data.get("total", 0)

        if not users:
            return f"No users found matching '{params.query}'"

        # Format response based on requested format
        if params.response_format == ResponseFormat.MARKDOWN:
            lines = [f"# User Search Results: '{params.query}'", ""]
            lines.append(f"Found {total} users (showing {len(users)})")
            lines.append("")

            for user in users:
                lines.append(f"## {user['name']} ({user['id']})")
                lines.append(f"- **Email**: {user['email']}")
                if user.get('team'):
                    lines.append(f"- **Team**: {user['team']}")
                lines.append("")

            return "\n".join(lines)

        else:
            # Machine-readable JSON format
            import json
            response = {
                "total": total,
                "count": len(users),
                "offset": params.offset,
                "users": users
            }
            return json.dumps(response, indent=2)

    except Exception as e:
        return _handle_api_error(e)

if __name__ == "__main__":
    mcp.run()
```

---

<a id="advanced-fastmcp-features"></a>
## FastMCP 进阶能力

<a id="context-parameter-injection"></a>
### Context 参数注入

在目标 SDK 支持时，FastMCP 可向工具注入 `Context`，用于日志、进度报告、资源读取和用户交互。

以下代码及能力清单保留原稿接口写法。`report_progress` 的位置参数含义、日志方法名、`elicit` 的参数与返回结构均需对照目标 SDK 和客户端能力，不能据此认定当前版本支持。片段还依赖 `datetime`、`search_api`、`format_results`、`api_call` 等导入或实现。

原稿用获取 API key 演示用户交互；实际接入前必须核对协议及客户端对敏感输入的限制，使用其明确支持的安全授权方式，不能将该片段作为允许通过普通 elicitation 收集凭据的依据。

```python
from mcp.server.fastmcp import FastMCP, Context

mcp = FastMCP("example_mcp")

@mcp.tool()
async def advanced_search(query: str, ctx: Context) -> str:
    '''Advanced tool with context access for logging and progress.'''

    # Report progress for long operations
    await ctx.report_progress(0.25, "Starting search...")

    # Log information for debugging
    await ctx.log_info("Processing query", {"query": query, "timestamp": datetime.now()})

    # Perform search
    results = await search_api(query)
    await ctx.report_progress(0.75, "Formatting results...")

    # Access server configuration
    server_name = ctx.fastmcp.name

    return format_results(results)

@mcp.tool()
async def interactive_tool(resource_id: str, ctx: Context) -> str:
    '''Tool that can request additional input from users.'''

    # Request sensitive information when needed
    api_key = await ctx.elicit(
        prompt="Please provide your API key:",
        input_type="password"
    )

    # Use the provided key
    return await api_call(resource_id, api_key)
```

**原稿列出的 Context 能力与接口写法**：

- `ctx.report_progress(progress, message)`：报告耗时操作的进度。
- `ctx.log_info(message, data)` / `ctx.log_error()` / `ctx.log_debug()`：记录日志。
- `ctx.elicit(prompt, input_type)`：请求用户输入。
- `ctx.fastmcp.name`：读取服务器配置。
- `ctx.read_resource(uri)`：读取 MCP 资源。

<a id="resource-registration"></a>
### 资源注册

将数据暴露为资源，通过 URI 模板访问。以下文件读取示例仅展示注册方式；实际使用时还需落实访问权限和路径校验，`./docs/{name}` 的字符串拼接本身不构成目录遍历防护。片段中的 `Context`、`json` 和辅助函数依赖由工程补齐。

```python
@mcp.resource("file://documents/{name}")
async def get_document(name: str) -> str:
    '''Expose documents as MCP resources.

    Resources are useful for static or semi-static data that doesn't
    require complex parameters. They use URI templates for flexible access.
    '''
    document_path = f"./docs/{name}"
    with open(document_path, "r") as f:
        return f.read()

@mcp.resource("config://settings/{key}")
async def get_setting(key: str, ctx: Context) -> str:
    '''Expose configuration as resources with context.'''
    settings = await load_settings()
    return json.dumps(settings.get(key, {}))
```

**资源与工具的选择**：

- **Resources**：适用于静态或半静态数据，通过 URI 模板和简单参数访问。
- **Tools**：适用于包含输入校验、业务逻辑的复杂操作。

<a id="structured-output-types"></a>
### 结构化输出类型

在对应版本支持时，FastMCP 可以处理字符串以外的返回类型，例如 `TypedDict` 和 Pydantic 模型。序列化及输出 schema 的生成规则应与目标 SDK、协议版本和客户端核对。

```python
from typing import TypedDict
from dataclasses import dataclass
from pydantic import BaseModel

# TypedDict for structured returns
class UserData(TypedDict):
    id: str
    name: str
    email: str

@mcp.tool()
async def get_user_typed(user_id: str) -> UserData:
    '''Returns structured data - FastMCP handles serialization.'''
    return {"id": user_id, "name": "John Doe", "email": "john@example.com"}

# Pydantic models for complex validation
class DetailedUser(BaseModel):
    id: str
    name: str
    email: str
    created_at: datetime
    metadata: Dict[str, Any]

@mcp.tool()
async def get_user_detailed(user_id: str) -> DetailedUser:
    '''Returns Pydantic model - automatically generates schema.'''
    user = await fetch_user(user_id)
    return DetailedUser(**user)
```

<a id="lifespan-management"></a>
### 生命周期管理

对跨请求持有的资源，在服务器启动阶段建立连接、加载配置，并在关闭时释放；工具通过上下文访问这些资源。

下面保留原稿的 `app_lifespan()` 回调和 `ctx.request_context.lifespan_state` 写法，具体回调签名及状态访问路径须与目标 SDK 对照。真实实现还需保证初始化失败、请求异常和退出时都能释放已建立的资源，例如按实际所有权使用 `try/finally` 或异步上下文管理器；不能仅凭示例在 `yield` 后调用 `db.close()` 就认定全部异常路径已覆盖。

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def app_lifespan():
    '''Manage resources that live for the server's lifetime.'''
    # Initialize connections, load config, etc.
    db = await connect_to_database()
    config = load_configuration()

    # Make available to all tools
    yield {"db": db, "config": config}

    # Cleanup on shutdown
    await db.close()

mcp = FastMCP("example_mcp", lifespan=app_lifespan)

@mcp.tool()
async def query_data(query: str, ctx: Context) -> str:
    '''Access lifespan resources through context.'''
    db = ctx.request_context.lifespan_state["db"]
    results = await db.query(query)
    return format_results(results)
```

<a id="transport-options"></a>
### 传输方式

原稿给出 stdio 和 Streamable HTTP 两种典型运行方式。以下代码仅作示例，不在本次整理中执行；`transport="streamable_http"` 的枚举拼写、`port` 参数应放置的位置及 `mcp.run()` 接受的参数，均需按目标 SDK 版本核对，不能视为固定可用的调用契约。

```python
# stdio transport (for local tools) - default
if __name__ == "__main__":
    mcp.run()

# Streamable HTTP transport (for remote servers)
if __name__ == "__main__":
    mcp.run(transport="streamable_http", port=8000)
```

**选型建议**：

- **stdio**：命令行工具、本地集成、作为子进程执行；原稿将其列为默认方式，实际默认值以目标版本为准。日志应写入 stderr，避免干扰 stdout 上的协议通信。
- **Streamable HTTP**：Web 服务、远程访问、多客户端场景；配合适用的认证与授权、本地部署的 DNS 重绑定防护以及连接清理要求。

---

<a id="code-best-practices"></a>
## 代码最佳实践

<a id="code-composability-and-reusability"></a>
### 代码组合与复用

实现时优先保证功能可组合、公共能力可复用，将原稿中重复的抽取与去重要求合并为以下检查项：

- 多个工具共用的操作应提取为辅助函数；出现两段相似逻辑时，检查是否应合并，避免在工具间复制粘贴。
- HTTP 请求通过共享 API 客户端或请求函数组织，避免重复实现。
- 错误处理集中在公共辅助函数中。
- 业务逻辑提取为职责明确、可以组合的函数。
- 分页、过滤、字段选择及 Markdown / JSON 格式化等公共能力统一复用。
- 认证与授权逻辑集中管理。

<a id="python-specific-best-practices"></a>
### Python 专项约定

1. **类型注解**：函数参数和返回值都应有明确类型。
2. **Pydantic 模型**：为所有工具输入定义清楚的模型，优先通过字段约束和校验器完成校验，避免重复手写同一校验逻辑。
3. **导入分组**：按标准库、第三方库、工程本地模块组织导入。
4. **异常类型**：优先处理 `httpx.HTTPStatusError` 等具体异常，避免用笼统的 `Exception` 代替所有分类处理；完整结构示例保留了原稿的外层兜底捕获。
5. **资源清理**：对需要释放的异步资源使用 `async with` 等上下文管理方式。
6. **常量**：在模块级定义，名称使用 UPPER_CASE。

<a id="quality-checklist"></a>
## 质量检查清单

完成 Python MCP 服务器实现时，逐项核对以下内容。它们是待实施的检查要求，未勾选表示本次文档整理没有执行或确认这些检查。

<a id="strategic-design"></a>
### 整体设计

- [ ] 工具能够完成完整工作流，而不只是机械包装 API 端点。
- [ ] 工具名称符合任务的自然划分。
- [ ] 响应格式有利于节省智能体的上下文开销。
- [ ] 在适当位置使用便于人理解的标识符。
- [ ] 错误消息能引导智能体正确使用工具。

<a id="implementation-quality"></a>
### 实现质量

- [ ] 实现范围聚焦，已覆盖最重要、最有价值的工具。
- [ ] 所有工具都有明确名称和文档。
- [ ] 同类操作的返回类型一致。
- [ ] 所有外部调用都有错误处理。
- [ ] 服务器名称符合 `{service}_mcp` 格式。
- [ ] 所有网络操作使用 async/await。
- [ ] 公共功能已提取为可复用函数。
- [ ] 错误消息清楚、可采取行动，并能解释正确用法。
- [ ] 输出经过适当校验和格式化。

<a id="tool-configuration"></a>
### 工具配置

- [ ] 所有工具都在装饰器中设置 `name` 和 `annotations`。
- [ ] 正确设置 `readOnlyHint`、`destructiveHint`、`idempotentHint`、`openWorldHint`。
- [ ] 所有工具使用带 `Field()` 定义的 Pydantic `BaseModel` 校验输入；模型承担输入校验，避免额外重复手工校验。
- [ ] 所有 Pydantic 字段都有明确类型、描述和约束。
- [ ] 所有工具都有完整 docstring，并明确输入、输出类型。
- [ ] 返回 dict / JSON 时，docstring 包含完整 schema 结构。

<a id="advanced-features-where-applicable"></a>
### 进阶能力（按需适用）

- [ ] 使用 Context 注入实现所需的日志、进度报告或用户输入交互。
- [ ] 为合适的数据访问端点注册资源。
- [ ] 为持久连接实现生命周期管理，包括失败和退出时的清理。
- [ ] 按需使用 `TypedDict`、Pydantic 模型等结构化输出类型。
- [ ] 配置合适的传输方式：stdio 或 Streamable HTTP。

<a id="code-quality"></a>
### 代码质量

- [ ] 文件包含正确且完整的导入，包括 Pydantic 导入。
- [ ] 需要分页的场景已正确实现分页。
- [ ] 对可能很大的结果集提供过滤选项。
- [ ] 所有异步函数都使用 `async def` 定义。
- [ ] HTTP 客户端采用异步模式，并使用正确的上下文管理器。
- [ ] 代码各处都有适当的类型注解。
- [ ] 常量在模块级定义，名称使用 UPPER_CASE。

<a id="testing"></a>
### 测试

以下命令和调用仅保留为后续开发的示例，本次不执行。原稿用 `python your_server.py --help` 作为运行检查，但该参数是否受支持取决于实际入口实现，不能仅据此判断服务器已成功启动。

- [ ] 服务器能按实际入口正常运行；原稿检查示例为 `python your_server.py --help`。
- [ ] 所有导入均能正确解析。
- [ ] 示例工具调用结果符合预期。
- [ ] 错误场景得到正确处理。
