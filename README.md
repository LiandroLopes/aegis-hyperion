# A.E.G.I.S. Hyperion v5.0 — Autonomous Multi-Agent AI Framework

[![CI](https://github.com/leandrolopes/aegis-hyperion/actions/workflows/ci.yml/badge.svg)](https://github.com/leandrolopes/aegis-hyperion/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows%20%7C%20macOS-lightgrey.svg)]()

**A.E.G.I.S. Hyperion** (*Autonomous Enterprise & General Intelligence System*) is a modular multi-agent AI framework designed to orchestrate specialized AI agents, tools, workflows, memory, security controls, and multiple LLM providers through a unified runtime.

The framework provides an asynchronous event-driven architecture, a deterministic DAG execution pipeline, native capability-based security validation, persistent episodic memory, and multi-channel user interfaces (CLI REPL, Web Dashboard via FastAPI/WebSocket, and a Desktop UI).

---

## Key Features

1. **Meta-Prompt Compiler ("Perfect Prompt")**:
   - Compiles natural-language user requests into a structured technical specification with 4 mandatory sections: *Objective*, *Technical Requirements (Clean Code & SOLID)*, *Inputs/Outputs*, and *Pytest Acceptance Criteria*.
2. **Lean Development DAG (Directed Acyclic Graph)**:
   - Orchestrates specialized agents in a sequence designed to optimize token usage:
     `Prompt Refiner -> SystemArchitect -> HyperDev -> QASentry (Pytest Loop) -> CodeReviewer -> SecuritySentinel -> PrimeOrchestrator`.
3. **Asynchronous Event Bus (`EventBus`)**:
   - Pub/Sub bus supporting asynchronous event propagation (`agent_start`, `agent_thought`, `agent_tool_call`, `agent_tool_result`, `agent_complete`) for real-time telemetry across CLI, Web, and Desktop interfaces.
4. **Capability-Based Security & AST Inspection**:
   - Abstract Syntax Tree (AST) validation for generated Python code, shell command sanitization, path traversal guards, and configurable Human-in-the-Loop (HITL) approval.
5. **Persistent Episodic & Semantic Memory (`MemoryEngine`)**:
   - Local SQLite database (`.aegis_memory.db`) with tagged indexing for cross-session task recall and architectural continuity.
6. **Multi-Provider LLM Engine**:
   - Native integration with **DeepSeek**, **Groq**, **OpenAI (GPT-4o)**, **Google Gemini**, **Ollama (100% offline local models)**, and custom OpenAI-compatible endpoints.
7. **Multiple User Interfaces**:
   - Interactive Terminal REPL, FastAPI Web Server with WebSocket event streaming, and Tkinter Arc Reactor Desktop GUI.

---

## Architecture Overview (C4 & DAG)

```
+-------------------------------------------------------------------------+
|                       USER INTERACTION LAYER                            |
|    CLI REPL Shell    |   FastAPI Web Dashboard (WS)   |   Desktop UI    |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                    CENTRAL ASYNCHRONOUS EVENT BUS                       |
|       agent_start | agent_thought | agent_tool_call | agent_complete    |
+-------------------------------------------------------------------------+
          |                         |                         |
          v                         v                         v
+-------------------+     +-------------------+     +-------------------+
|  SECURITY ENGINE  |     |  EPISODIC MEMORY  |     | UNIFIED LLM ENGINE|
| AST / HITL / Path |     | SQLite persistence|     | Multi-provider API|
+-------------------+     +-------------------+     +-------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                      LEAN DEVELOPMENT DAG PIPELINE                      |
| PrimeOrchestrator -> SystemArchitect -> HyperDev -> QASentry (Loop)     |
|                   -> CodeReviewer -> SecuritySentinel -> Deliverable    |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                        NATIVE TOOL REGISTRY                             |
|   system_tools   |   security_tools   |   forensic_tools   | web / iot  |
+-------------------------------------------------------------------------+
```

---

## The 13 Specialized Agents

| Agent | Canonical Class | Legacy Alias | Primary Responsibility |
|---|---|---|---|
| **PrimeOrchestrator** | `PrimeOrchestrator` | `SysOrchestrator` / `PrimeDirector` | Compiles meta-prompts, coordinates DAG pipelines, and consolidates final executive summaries. |
| **SystemArchitect** | `SystemArchitect` | `Architect` | Designs system architecture, SOLID patterns, C4 models, and generates `ARCHITECTURE.md`. |
| **HyperDev** | `HyperDev` | `DevBuilder` | Implements modular, typed (*Type Hints*), and error-handled software components. |
| **QASentry** | `QASentry` | `OpsTester` | Generates unit/integration test suites, runs `pytest`, and manages the automated fix loop. |
| **CodeReviewer** | `CodeReviewer` | `CodeReviewer` | Reviews code line-by-line, analyzes cyclomatic complexity, and generates `REVIEW.md`. |
| **SecuritySentinel** | `SecuritySentinel` | `SecMaster` | Performs static security analysis (SAST), checks OWASP Top 10, and computes SHA-256 hashes. |
| **ResearchAnalyst** | `ResearchAnalyst` | `Researcher` | Gathers technical intelligence, CVEs, and library documentation into `RESEARCH.md`. |
| **CloudOpsEngineer** | `CloudOpsEngineer` | `DevOpsAgent` | Generates multi-stage Dockerfiles, `docker-compose.yml`, and GitHub Actions CI/CD workflows. |
| **DocEngine** | `DocEngine` | `DocWriter` | Produces technical manuals, OpenAPI/Swagger specifications, and installation guides. |
| **DataScientist** | `DataScientist` | `DataAnalyst` | Ingests and processes CSV, JSON, and SQLite datasets, calculating statistical metrics. |
| **ForensicInvestigator** | `ForensicInvestigator` | `ForensicAnalyzer` | Performs read-only SQLite inspection (`mode=ro`), timeline reconstruction, and chain of custody. |
| **SystemWatchdog** | `SystemWatchdog` | `MonitorAgent` | Monitors CPU, RAM, disk, and process telemetry, providing proactive health diagnostics. |
| **EdgeBridge** | `EdgeBridge` | `IoTAgent` | Integrates with Home Assistant and sends mobile alerts via Telegram, Pushover, and ADB. |

---

## Native Tool Registry (`tools/`)

* **`system_tools`**: `run_command` (safe execution with timeout), `write_file` (with automatic `.bak_<timestamp>` backup), `read_file` (paginated), `list_files`, `get_system_telemetry`.
* **`security_tools`**: `hash_file` (SHA-256/MD5), `encrypt_data_aes` (AES-256-CBC), `decrypt_data_aes`, `audit_code_security` (AST parsing).
* **`forensic_tools`**: `inspect_sqlite` (Read-Only URI `mode=ro`), `build_file_timeline`.
* **`web_tools`**: `fetch_web_page` (HTTP text extraction), `navigate_browser` (Playwright Chromium headless).
* **`iot_tools`**: `ha_toggle`, `ha_call_service`, `ha_list_entities`, `notify_telegram`, `notify_pushover`, `notify_adb`, `notify_mobile`, `toggle_iot`, `get_iot_status`.

---

## Installation

### Prerequisites
* Python 3.10 or higher
* Git

### Step-by-Step

```bash
# Clone the repository
git clone https://github.com/leandrolopes/aegis-hyperion.git
cd aegis-hyperion

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install production dependencies
pip install -r requirements.txt

# Run initial setup wizard
python3 main.py --setup
```

---

## Usage Modes

### 1. Interactive Terminal REPL
```bash
python3 main.py
```

### 2. Direct Task Execution via CLI
```bash
python3 main.py --task "Create a modular FastAPI JWT authentication service with unit tests"
```

### 3. Web Dashboard & REST API (Port 8000)
```bash
python3 main.py --web
```
Access the dashboard at `http://localhost:8000`.

### 4. Desktop Graphical Interface (Arc Reactor)
```bash
python3 main.py --ui
```

---

## Configuration

Copy `.env.example` to `.env` or configure via `configs/default.json`:

```json
{
  "version": "5.0-hyperion",
  "system_name": "A.E.G.I.S. Hyperion",
  "llm_provider": "deepseek",
  "api_key": "",
  "custom_base_url": "",
  "custom_model": "",
  "hitl_enabled": true,
  "max_context_turns": 40,
  "use_voice": true,
  "web_port": 8000,
  "web_host": "0.0.0.0"
}
```

---

## Testing

Execute the automated test suite with Python's built-in `unittest`:

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

---

## Security Notes

Security mechanisms implemented in the current version:
* **AST Validation**: Code snippets undergo Python AST parsing to block unsafe dynamic execution.
* **Path Safety**: Path resolution verifies targets remain within allowed project workspaces.
* **Read-Only Forensics**: SQLite inspection explicitly attaches URI parameter `mode=ro`.
* **Sanitized Outputs**: Command execution automatically masks credentials and API tokens.
* **Configurable HITL**: Critical actions require explicit human confirmation when enabled.

---

## Contributing

Please review [CONTRIBUTING.md](CONTRIBUTING.md) for coding standards, PEP 8 guidelines, and pull request procedures.

---

## License

This project is licensed under the [MIT License](LICENSE).
