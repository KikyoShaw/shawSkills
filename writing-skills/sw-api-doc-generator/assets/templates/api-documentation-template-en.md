# {Product Name} - {Module Name} API Documentation {Version}

> 变更说明：保留英文交付骨架，明确教学示例与事实边界。此文件仅用于需要英文输出的任务。Bearer、Tenant-Id、R<T>、分页和状态码必须从目标项目重新确认；不得因模板存在就采用或运行。
> Template only. Examples below are fictional and unexecuted. Replace them from contract/source evidence; mark missing facts as TBD.

## 1. Document Overview

- Scope and documented version: {scope/version}
- Contract/source: {path, revision, evidence location}
- Review status: {source review only / actual execution record}

### 1.1 Version History

| Version | Date | Author | Changes | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| {Version} | {Date} | {Owner} | {Change} | {Source} |

### 1.2 Responsibilities

| Role | Owner | Responsibility |
| :--- | :--- | :--- |
| Product | {Owner} | Requirements and acceptance |
| Frontend | {Owner} | Client integration |
| Backend | {Owner} | Implementation and API documentation |
| Testing | {Owner} | Test definitions and actual result records |

## 2. Endpoint Inventory

| No. | Full Path | Method | Purpose | Implementation/Verification Status | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `{path}` | `{method}` | {purpose} | {confirmed/inferred/TBD with basis} | {source/revision} |

## 3. Endpoint Definitions

### 3.1 {Endpoint Name}

- Endpoint: `{HTTP method} {full path}`
- Handler/controller/operationId: `{identity}`; evidence: {location/revision}
- Purpose and business rules: {facts; label inferences}
- Authentication/authorization: {scheme, scopes/roles, public exceptions, source}
- Content types: {request/response media types}

Illustrative headers only; remove unsupported items and determine requiredness from evidence:

| Header | Example Type | Required | Illustrative Purpose |
| :--- | :--- | :--- | :--- |
| `Authorization` | String | TBD | e.g. Bearer token; use a placeholder |
| `App-Id` | String | TBD | Application identifier |
| `App-Channel` | String | TBD | Application channel |
| `App-Version` | String | TBD | Application version |
| `System-Id` | String | TBD | System identifier |
| `Tenant-Id` | String | TBD | Only when the actual tenant contract requires it |

| Location | Name | Type | Required/Nullable | Default/Enum/Constraints | Meaning and Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| path | `{name}` | {type} | {facts} | {constraints} | {source} |
| query | `{name}` | {type} | {facts} | {constraints} | {source} |
| header/cookie | `{name}` | {type} | {facts} | {constraints} | {source} |
| body/form/file | `{name}` | {type} | {facts} | {constraints} | {source} |

Request bodies depend on the actual method and media type, rather than a POST/PUT-only rule. Fictional teaching example:

```json
{"exampleField": "example-value"}
```

| HTTP Status | Content-Type | Schema/Fields | Meaning and Evidence |
| :--- | :--- | :--- | :--- |
| {status} | {media type} | {required/nullable/constraints/ref} | {source} |

Use an `R<T>` envelope only if confirmed. Fictional, unobserved success example:

```json
{"code": 200, "msg": "success", "data": {"exampleField": "example-value"}}
```

Fictional error example; include it only when the error catalog or implementation supports it:

```json
{"code": 400, "msg": "Example validation error", "data": null}
```

### 3.2 {Another Endpoint Name}

- Endpoint and handler: `{method} {path}`, `{identity}`
- Purpose, authentication, parameters and body: {expand as in 3.1}
- Response schema/content type and error sources: {facts}
- Missing evidence: {TBD items}

Fictional list-envelope teaching example:

```json
{"code": 200, "msg": "success", "data": [{"exampleField": "example-value"}]}
```

## 4. Shared Response, Pagination and Errors (Optional)

Teaching types; do not apply them as a universal contract:

```typescript
interface ApiResponse<T> {
  code: number; // Business code semantics are distinct from HTTP status
  msg: string;
  data: T;
}
interface PageResponse<T> {
  records: T[];
  total: number;
  size: number;
  current: number;
  pages: number;
}
```

Confirm page index origin, limits, empty pages or cursor semantics separately.

| HTTP Status/Business Code | Meaning | Client Handling | Evidence |
| :--- | :--- | :--- | :--- |
| {code} | {meaning} | {actual project policy} | {source/revision} |

200/400/401/403/404/500 are investigation hints, not evidence of supported responses. A 401 response does not by itself mean token expiry.

## 5. Shared Headers and Business Rules (Optional)

Record actual global rules and per-endpoint exceptions for system/application/tenant isolation, permissions, validation, error conversion, time format/timezone, monetary unit and precision. `yyyy-MM-dd HH:mm:ss`, `BigDecimal` with two decimals and App-* injection are possible teaching conventions only.

## 6. Conflicts, TBDs and Verification

| Subject | Contract | Source/Test Definition | Conflict or Missing Evidence | Next Evidence |
| :--- | :--- | :--- | :--- | :--- |
| {endpoint/field} | {source} | {source} | {gap} | {required artifact} |

- Teaching examples and expected results: {separate from observations}
- Actual execution: {not executed / environment, command, date, observed result}
- Skipped endpoints or unresolved references: {scope/reason}

Document version: {Version}; created: {Date}; updated: {Date}; maintainer: {Owner}.