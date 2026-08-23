# REST & WebSocket API Specification

A.E.G.I.S. Hyperion exposes an asynchronous FastAPI application in `web.server:app`.

## REST Endpoints

### `GET /api/status`
* **Description:** Returns system runtime status, platform metrics, active LLM provider, and memory state.

### `POST /api/task`
* **Description:** Submits a new autonomous task for DAG execution.
* **Payload:** `{"task": "Task description string", "profile": "lean_dev"}`

### `GET /api/agents`
* **Description:** Lists all 13 specialized agents, their roles, and registered tools.

### `GET /api/telemetry`
* **Description:** Returns real-time host CPU, RAM, and platform telemetry.

## WebSocket Channel (`/ws/events`)
* **Description:** Streams real-time `EventBus` events (`agent_thought`, `agent_tool_call`, `agent_complete`) to web clients and monitoring interfaces.
