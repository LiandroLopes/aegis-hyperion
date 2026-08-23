# Agent Specification: DataScientist

## 1. Identification
- **Canonical Name:** `DataScientist`
- **Legacy Alias:** `DataAnalyst`
- **Python Module:** `agents.data_scientist.DataScientist`

## 2. Objective
Processes structured datasets, calculates descriptive statistics, and extracts analytical metrics.

## 3. Primary Responsibilities
- Ingests and transforms CSV, JSON, and SQLite data.
- Calculates statistical metrics and summarizes data patterns.
- Generates structured analytical reports in Markdown.

## 4. Inputs and Outputs
- **Inputs:** Structured data files (.csv, .json, .sqlite).
- **Outputs:** Analytical reports and summary tables.

## 5. Tool Registry
- Registered tools: `read_file`, `write_file`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Activated on-demand for dataset inspection, log analysis, and telemetry reporting.

## 9. Validation & Testing
Validated by deterministic calculation tests.

## 10. Known Limitations
In-memory dataset processing is bounded by host RAM capacity.
