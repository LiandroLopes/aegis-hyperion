# System Architecture — A.E.G.I.S. Hyperion v5.0

## 1. Architectural Blueprint

A.E.G.I.S. Hyperion adopts an **Event-Driven Micro-Agent Architecture** coupled with a **Directed Acyclic Graph (DAG)** workflow engine.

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

## 2. Core Engine Components

### 2.1 PrimeOrchestrator & Meta-Prompt Compiler
* **Meta-Prompt Compiler**: Parses informal user prompts and generates a 4-section structured technical specification (*Objective*, *Technical Requirements*, *I/O Contracts*, *Pytest Acceptance Criteria*).
* **DAG Engine**: Governs agent sequencing, passing structured context across pipeline stages.

### 2.2 Asynchronous Event Bus (`EventBus`)
* Implemented in `core/bus.py` as a thread-safe Singleton supporting synchronous and asynchronous event dispatch.
* Core event types: `agent_start`, `agent_thought`, `agent_tool_call`, `agent_tool_result`, `agent_complete`.

### 2.3 Episodic & Semantic Memory (`MemoryEngine`)
* Managed via SQLite (`.aegis_memory.db`) with tagged queries for storing specifications, decisions, and task history.

### 2.4 Security Engine (`SecurityController`)
* AST validation, shell command filtering, path boundary validation, and configurable Human-in-the-Loop gating.

## 3. Execution Lifecycle

1. **Intake**: The user submits a task via CLI, Web, or Desktop.
2. **Refinement**: `PrimeOrchestrator` compiles the technical specification and persists it to memory.
3. **Design**: `SystemArchitect` creates the modular layout and `ARCHITECTURE.md`.
4. **Development**: `HyperDev` writes typed code modules via `write_file`.
5. **Quality Assurance**: `QASentry` generates test suites and executes `pytest`. Failures loop back to `HyperDev`.
6. **Review & Security**: `CodeReviewer` generates `REVIEW.md`, and `SecuritySentinel` performs SAST and cryptographic hashing.
7. **Synthesis**: `PrimeOrchestrator` summarizes all deliverables for user handoff.
