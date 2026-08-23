# Agent Specification: CodeReviewer

## 1. Identification
- **Canonical Name:** `CodeReviewer`
- **Legacy Alias:** `CodeReviewer`
- **Python Module:** `agents.code_reviewer.CodeReviewer`

## 2. Objective
Audits coding standards, cyclomatic complexity, readability, and architectural compliance.

## 3. Primary Responsibilities
- Reviews source code line-by-line.
- Checks for SOLID violations, tight coupling, and logic duplication.
- Generates structured `REVIEW.md` reports with refactoring recommendations.

## 4. Inputs and Outputs
- **Inputs:** Source code files within the workspace.
- **Outputs:** Structured code review report (`REVIEW.md`).

## 5. Tool Registry
- Registered tools: `read_file`, `write_file`, `list_files`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Executes after QASentry test validation to provide qualitative code audits.

## 9. Validation & Testing
Validated by REVIEW.md completeness and PEP 8 compliance checks.

## 10. Known Limitations
Acts as an advisory auditor; does not modify source code directly.
