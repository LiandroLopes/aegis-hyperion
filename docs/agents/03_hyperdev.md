# Agent Specification: HyperDev

## 1. Identification
- **Canonical Name:** `HyperDev`
- **Legacy Alias:** `DevBuilder`
- **Python Module:** `agents.hyperdev.HyperDev`

## 2. Objective
Implements modular, typed, and error-handled source code.

## 3. Primary Responsibilities
- Writes Python and polyglot source code following specifications and architectural models.
- Applies strict Type Hints and PEP 257 docstrings.
- Creates workspace files via `write_file` and executes preliminary verification with `run_command`.

## 4. Inputs and Outputs
- **Inputs:** Technical specifications and `ARCHITECTURE.md` blueprint.
- **Outputs:** Source code files (.py, .js, .html, .sh, etc.) in the workspace.

## 5. Tool Registry
- Registered tools: `write_file`, `read_file`, `list_files`, `run_command`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Receives architecture from SystemArchitect, generates source code, and receives regression reports from QASentry for automated fixes.

## 9. Validation & Testing
Validated by test suite execution and AST verification.

## 10. Known Limitations
Constrained by workspace path safety policies and AST security checks.
