# Multi-Agent Workflow: Lean Dev DAG

## 1. Overview
The **Lean Dev DAG** is the default autonomous software engineering pipeline in A.E.G.I.S. Hyperion, designed to optimize LLM token consumption by executing specialized agents in a deterministic sequence.

## 2. Pipeline Sequence
```
[User Request]
       |
       v
[PrimeOrchestrator] ---> (Compiles "Perfect Prompt" & Records to Memory)
       |
       v
[SystemArchitect]   ---> (Designs SOLID Architecture & ARCHITECTURE.md)
       |
       v
[HyperDev]          ---> (Implements Typed & Modular Code)
       |
       v
[QASentry] <----+   ---> (Generates & Executes Unit Tests via pytest)
       |        |
       | (On test failure: automated fix loop with HyperDev)
       |        |
       +--------+
       |
       v (100% Tests Pass)
[CodeReviewer]      ---> (Audits Quality, Complexity & REVIEW.md)
       |
       v
[SecuritySentinel]  ---> (SAST Scan, Secret Detection & SHA-256 Hashes)
       |
       v
[DocEngine]         ---> (Generates User Manuals & API Schemas)
       |
       v
[PrimeOrchestrator] ---> (Consolidates Final Deliverable & Executive Summary)
```

## 3. Event Bus Integration
- `agent_start`: Fired upon stage activation.
- `agent_thought`: Broadcasts reasoning tokens to WebSocket and CLI.
- `agent_tool_call`: Dispatches tool invocation events.
- `agent_complete`: Signals stage completion and advances the DAG.
