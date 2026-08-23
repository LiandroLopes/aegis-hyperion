# Agent Specification: SystemArchitect

## 1. Identification
- **Canonical Name:** `SystemArchitect`
- **Legacy Alias:** `Architect`
- **Python Module:** `agents.system_architect.SystemArchitect`

## 2. Objective
Designs complete system architecture, folder layouts, interfaces, and modular contracts.

## 3. Primary Responsibilities
- Models system components using SOLID, Clean Code, and C4 patterns.
- Defines minimal dependencies and interface boundaries between modules.
- Generates detailed `ARCHITECTURE.md` documentation prior to code generation.

## 4. Inputs and Outputs
- **Inputs:** Refined technical specifications from PrimeOrchestrator.
- **Outputs:** Structured architectural blueprint (`ARCHITECTURE.md`).

## 5. Tool Registry
- Registered tools: `write_file`, `read_file`, `list_files`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Receives specification from PrimeOrchestrator and passes architecture blueprint to HyperDev.

## 9. Validation & Testing
Validated by architectural documentation existence and structural consistency.

## 10. Known Limitations
Focuses on structural design rather than direct code execution.
