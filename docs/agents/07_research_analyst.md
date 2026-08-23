# Agent Specification: ResearchAnalyst

## 1. Identification
- **Canonical Name:** `ResearchAnalyst`
- **Legacy Alias:** `Researcher`
- **Python Module:** `agents.research_analyst.ResearchAnalyst`

## 2. Objective
Collects technical intelligence, documentation, and external references in real time.

## 3. Primary Responsibilities
- Extracts clean text from technical web pages via HTTP scraping.
- Researches CVEs, library documentation, and best practices.
- Compiles comparative research summaries in `RESEARCH.md` with cited sources.

## 4. Inputs and Outputs
- **Inputs:** Research queries, documentation URLs, or technical topics.
- **Outputs:** Structured research report (`RESEARCH.md`).

## 5. Tool Registry
- Registered tools: `fetch_web_page`, `write_file`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.web_tools`, `tools.system_tools`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Provides research background to SystemArchitect prior to system modeling.

## 9. Validation & Testing
Validated by web extraction unit tests and RESEARCH.md generation.

## 10. Known Limitations
Web extraction requires active network connectivity.
