# Agent Specification: DocEngine

## 1. Identification
- **Canonical Name:** `DocEngine`
- **Legacy Alias:** `DocWriter`
- **Python Module:** `agents.doc_engine.DocEngine`

## 2. Objective
Produces technical documentation, user manuals, and API specifications.

## 3. Primary Responsibilities
- Generates architecture documentation, installation guides, and OpenAPI schemas.
- Synchronizes documentation with code updates.
- Structures OS-specific guides for Linux and Windows platforms.

## 4. Inputs and Outputs
- **Inputs:** Source code, endpoint signatures, and architectural blueprints.
- **Outputs:** Markdown documentation in `docs/` and API references.

## 5. Tool Registry
- Registered tools: `write_file`, `read_file`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Synthesizes artifacts from all specialized agents into consolidated documentation.

## 9. Validation & Testing
Validated by documentation path accuracy and structural completeness.

## 10. Known Limitations
Documentation quality depends on existing code docstrings and clarity.
