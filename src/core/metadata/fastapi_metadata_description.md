# Agent Platform API

> A platform API for running AI Agents and Agentic Workflows.
> Provides LangChain-based autonomous agents and LangGraph-based stateful workflows.

---

## 📌 Overview

| Item | Details |
|------|---------|
| **Base URL** | `/api/v1` |
| **Protocol** | HTTPS (REST) |
| **Auth** | Bearer Token (JWT) |
| **Request Format** | `application/json` |
| **Response Format** | `application/json` |

---

## 🚀 Key Features

### 🤖 Agents
Run and manage autonomous agents powered by LangChain.

- Execute and interrupt agents
- Query execution history
- Stream tool call results in real time

### 🔄 Workflows
Run and manage stateful workflows powered by LangGraph.

- Define and register workflows
- Track step-by-step execution state
- Support conditional branching and parallel execution

### 📊 Observability
Track execution history and performance metrics.

- LangSmith-integrated tracing
- Token usage monitoring
- Error logs and retry history

---

## 🔐 Authentication

All API requests require an `Authorization` header.

```
Authorization: Bearer <your_token>
```

Tokens are issued via the `/auth/token` endpoint.

> ⚠️ Token expiry: **1 hour**. Use `/auth/refresh` to renew before expiry.

---

## 📐 Common Response Structure

### Success Response

```json
{
  "status": "success",
  "data": {},
  "meta": {
    "request_id": "uuid-v4",
    "timestamp": "2025-01-01T00:00:00Z"
  }
}
```

### Error Response

```json
{
  "status": "error",
  "error": {
    "code": "AGENT_NOT_FOUND",
    "message": "The requested agent could not be found.",
    "detail": {}
  },
  "meta": {
    "request_id": "uuid-v4",
    "timestamp": "2025-01-01T00:00:00Z"
  }
}
```

---

## ⚠️ HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| `200` | OK | Request succeeded |
| `201` | Created | Resource created successfully |
| `202` | Accepted | Async task accepted |
| `400` | Bad Request | Invalid request parameters |
| `401` | Unauthorized | Missing or expired auth token |
| `403` | Forbidden | Insufficient permissions |
| `404` | Not Found | Resource does not exist |
| `422` | Unprocessable Entity | Validation failed |
| `429` | Too Many Requests | Rate limit exceeded |
| `500` | Internal Server Error | Unexpected server-side error |

---

## 🔁 Rate Limiting

| Plan | Requests / Min | Requests / Day |
|------|---------------|----------------|
| Free | 10 | 100 |
| Pro | 100 | 10,000 |
| Enterprise | Unlimited | Unlimited |

When the rate limit is exceeded, a `429` response is returned along with a `Retry-After` header.

---

## 📦 Versioning

The API version is embedded in the URL path.

```
/api/v1/agents
/api/v2/agents   ← next version (released on breaking changes)
```

Previous versions are **maintained for 6 months** after a new version is released.

---

## 🔗 References

- 📘 [Architecture Guide](https://docs.your-company.com/architecture)
- 🧪 [SDK Examples](https://docs.your-company.com/sdk)
- 📣 [Changelog](https://docs.your-company.com/changelog)
- 🐛 [Issue Tracker](https://github.com/your-company/agent-platform/issues)