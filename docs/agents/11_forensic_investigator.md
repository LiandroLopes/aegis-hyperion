# Agent Specification: ForensicInvestigator

## 1. Identification
- **Canonical Name:** `ForensicInvestigator`
- **Legacy Alias:** `ForensicAnalyzer`
- **Python Module:** `agents.forensic_investigator.ForensicInvestigator`

## 2. Objective
Conducts digital forensics, read-only database analysis, and timeline reconstruction.

## 3. Primary Responsibilities
- Inspects SQLite schemas and records in read-only mode (`mode=ro`).
- Reconstructs chronological file creation and modification timelines.
- Calculates SHA-256 and MD5 hashes to guarantee chain of custody.

## 4. Inputs and Outputs
- **Inputs:** Target file paths, directories, or SQLite databases.
- **Outputs:** Forensic inspection reports with hashes and event timelines.

## 5. Tool Registry
- Registered tools: `inspect_sqlite`, `build_file_timeline`, `hash_file`, `write_file`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.forensic_tools`, `tools.security_tools`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Triggered for forensic audits, database inspection, and integrity checks.

## 9. Validation & Testing
Validated by forensic tool unit tests in `tests/unit/test_tools.py`.

## 10. Known Limitations
Operates strictly in user-space read-only mode; does not perform raw disk sector carving.
