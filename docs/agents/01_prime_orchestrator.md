# Agent Specification: PrimeOrchestrator

## 1. Identification
- **Canonical Name:** `PrimeOrchestrator`
- **Legacy Alias:** `SysOrchestrator / PrimeDirector`
- **Python Module:** `agents.prime_orchestrator.PrimeOrchestrator`

## 2. Objective
Coordinates the multi-agent workflow, compiles meta-prompts into technical specifications, and consolidates executive summaries.

## 3. Primary Responsibilities
- Compiles user requests into a 4-section technical specification (Perfect Prompt).
- Orchestrates DAG execution pipelines for development and security.
- Persists specifications and task records in episodic SQLite memory (.aegis_memory.db).
- Emits executive summaries and triggers optional voice feedback.

## 4. Inputs and Outputs
- **Inputs:** Natural language user requests via CLI, Web REST/WebSocket, or Desktop UI.
- **Outputs:** Refined technical specifications and consolidated executive summaries.

## 5. Tool Registry
- Registered tools: `run_command`, `list_files`, `get_system_telemetry`

## 6. Internal Dependencies
- Core modules: `core.bus`, `core.llm`, `core.memory`, `core.security`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_complete`
- **Emitted Events:** `agent_start`, `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Initializes workflow, delegates design to SystemArchitect, and consolidates deliverables from QASentry and SecuritySentinel.

## 9. Validation & Testing
Validated by unit tests in `tests/unit/test_agents.py` and pipeline integration tests.

## 10. Known Limitations
Requires a configured LLM provider endpoint for semantic compilation.
