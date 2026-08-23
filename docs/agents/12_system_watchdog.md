# Agent Specification: SystemWatchdog

## 1. Identification
- **Canonical Name:** `SystemWatchdog`
- **Legacy Alias:** `MonitorAgent`
- **Python Module:** `agents.system_watchdog.SystemWatchdog`

## 2. Objective
Monitors operating system state, hardware utilization, and process telemetry.

## 3. Primary Responsibilities
- Collects real-time CPU, RAM, and platform metrics.
- Detects resource bottlenecks and abnormal process consumption.
- Emits health telemetry to prevent host resource starvation.

## 4. Inputs and Outputs
- **Inputs:** Diagnostic commands and telemetry queries.
- **Outputs:** System health reports and telemetry metrics.

## 5. Tool Registry
- Registered tools: `get_system_telemetry`, `run_command`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Provides telemetry data to PrimeOrchestrator and monitoring dashboards.

## 9. Validation & Testing
Validated by telemetry unit tests in `tests/unit/test_tools.py`.

## 10. Known Limitations
Requires appropriate OS permissions to read process metrics.
