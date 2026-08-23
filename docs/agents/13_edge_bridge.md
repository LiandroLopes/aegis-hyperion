# Agent Specification: EdgeBridge

## 1. Identification
- **Canonical Name:** `EdgeBridge`
- **Legacy Alias:** `IoTAgent`
- **Python Module:** `agents.edge_bridge.EdgeBridge`

## 2. Objective
Integrates with Home Assistant ecosystems and dispatches mobile notifications.

## 3. Primary Responsibilities
- Controls smart home entities via Home Assistant REST API.
- Sends mobile alerts and completion notices via Telegram, Pushover, and ADB.
- Queries connected IoT device statuses.

## 4. Inputs and Outputs
- **Inputs:** Home automation commands or notification dispatch requests.
- **Outputs:** Notification delivery confirmations and IoT entity states.

## 5. Tool Registry
- Registered tools: `run_command`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.system_tools`, `tools.iot_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Notifies operators upon completion of long-running DAG pipelines.

## 9. Validation & Testing
Validated by IoT configuration tests and mock dispatch calls.

## 10. Known Limitations
Requires valid tokens and URLs configured in `configs/default.json` or environment variables.
