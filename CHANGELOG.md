# Changelog — A.E.G.I.S. Hyperion

All notable changes to this project are documented in this file.

## [5.0.0] — 2026-08-23
### Added
- **A.E.G.I.S. Hyperion (Gold Standard Architecture)**:
  - Meta-Prompt Compiler ("Perfect Prompt") for compiling user requests into structured 4-section specifications.
  - Lean Development DAG pipeline with integrated auto-correction test loop.
  - Asynchronous event bus (`core.bus.EventBus`) supporting Pub/Sub lifecycle events (`agent_start`, `agent_thought`, `agent_tool_call`, `agent_complete`).
  - Persistent episodic and semantic memory in SQLite (`.aegis_memory.db`) with tagged indexing.
  - FastAPI Web Server with WebSocket real-time event streaming and responsive HTML5 dashboard in `web/server.py`.
  - Tkinter Arc Reactor desktop user interface in `jarvis_ui.py`.
  - Multi-provider LLM support: DeepSeek, Groq, OpenAI, Google Gemini, Ollama (offline local models), and custom OpenAI-compatible endpoints.
  - 13 specialized autonomous agents with modular class-based inheritance from `BaseAgent`.
  - 22 native tool functions covering system file I/O, AES-256 encryption, AST security inspection, read-only SQLite digital forensics, Playwright web navigation, and Home Assistant / Telegram IoT automation.

## [4.3.0] — 2026-08-18 (STARK Ecosystem)
### Added
- 13 factory-function agents with terminal CLI and initial forensics/IoT modules.
- Edge-TTS neural voice synthesis (`pt-BR-AntonioNeural`) and Windows SAPI support.

## [0.2.0] — 2026-08-13 (STARK Core)
### Added
- Foundational 3-agent pipeline (`DevBuilder`, `OpsTester`, `SysOrchestrator`) and core runtime limit guardrails.
