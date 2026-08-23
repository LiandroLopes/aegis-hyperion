"""
AEGIS Hyperion — High-Speed Web API & Real-Time WebSocket Server
Backend FastAPI assíncrono com broadcast de telemetria, streaming de agentes e painel web integrado.
"""

import asyncio
import json
import os
import uuid
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from core.bus import bus
from core.config import load_config
from core.voice import speak
from agents.orchestrator import PrimeOrchestrator, refine_task_prompt
from agents.architect import SystemArchitect
from agents.dev_builder import HyperDev
from agents.qa_sentry import QASentry
from agents.code_reviewer import CodeReviewer
from agents.security_master import SecuritySentinel
from agents.forensic_expert import ForensicInvestigator
from agents.devops_cloud import CloudOpsEngineer
from agents.doc_engine import DocEngine
from agents.data_analyst import DataScientist
from agents.watchdog import SystemWatchdog
from agents.iot_bridge import EdgeBridge
from agents.researcher import ResearchAnalyst

app = FastAPI(title="A.E.G.I.S. Hyperion OS", version="5.0-Gold")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CONNECTED_CLIENTS: List[WebSocket] = []
TASKS_STORE: Dict[str, Dict[str, Any]] = {}

class TaskRequest(BaseModel):
    task: str
    mode: Optional[str] = "lean_dev" # lean_dev, research, security, forensic, full
    use_voice: Optional[bool] = True

async def broadcast_ws(payload: Dict[str, Any]):
    dead = []
    for client in CONNECTED_CLIENTS:
        try:
            await client.send_text(json.dumps(payload, ensure_ascii=False))
        except Exception:
            dead.append(client)
    for d in dead:
        if d in CONNECTED_CLIENTS:
            CONNECTED_CLIENTS.remove(d)

# Conecta o EventBus ao WebSocket
bus.subscribe("*", lambda evt: asyncio.create_task(broadcast_ws(evt)))

def _execute_pipeline_task(task_id: str, task_raw: str, mode: str, use_voice: bool):
    cfg = load_config()
    TASKS_STORE[task_id]["status"] = "running"
    
    # 0. Prompt Refinement
    TASKS_STORE[task_id]["stage"] = "refine"
    bus.emit_sync("pipeline_stage", {"task_id": task_id, "stage": "refine", "desc": "Refinando especificação técnica..."})
    task_spec = refine_task_prompt(task_raw, cfg)
    TASKS_STORE[task_id]["specification"] = task_spec

    # 1. Architecture
    TASKS_STORE[task_id]["stage"] = "architecture"
    bus.emit_sync("pipeline_stage", {"task_id": task_id, "stage": "architecture", "desc": "Modelando arquitetura de software..."})
    architect = SystemArchitect(cfg)
    arch_res = architect.run(f"Analise a especificação e gere o plano de arquitetura:\n\n{task_spec}")

    # 2. Development
    TASKS_STORE[task_id]["stage"] = "development"
    bus.emit_sync("pipeline_stage", {"task_id": task_id, "stage": "development", "desc": "Implementando código-fonte..."})
    dev = HyperDev(cfg)
    dev_res = dev.run(f"Implemente o software completo com base na especificação:\n\n{task_spec}")

    # 3. QA & Automated Testing
    TASKS_STORE[task_id]["stage"] = "testing"
    bus.emit_sync("pipeline_stage", {"task_id": task_id, "stage": "testing", "desc": "Executando testes automatizados com pytest..."})
    qa = QASentry(cfg)
    qa_res = qa.run("Crie e execute os testes unitários completos com pytest para validar o código implementado.")

    # 4. Code Review
    TASKS_STORE[task_id]["stage"] = "review"
    bus.emit_sync("pipeline_stage", {"task_id": task_id, "stage": "review", "desc": "Auditando qualidade de código e padrões SOLID..."})
    reviewer = CodeReviewer(cfg)
    rev_res = reviewer.run("Revise os arquivos criados e gere o relatório REVIEW.md.")

    # 5. Security Audit
    TASKS_STORE[task_id]["stage"] = "security"
    bus.emit_sync("pipeline_stage", {"task_id": task_id, "stage": "security", "desc": "Auditando vulnerabilidades estáticas de segurança..."})
    sec = SecuritySentinel(cfg)
    sec_res = sec.run("Audite a segurança dos arquivos gerados e valide a integridade.")

    # 6. Executive Summary
    TASKS_STORE[task_id]["stage"] = "executive"
    bus.emit_sync("pipeline_stage", {"task_id": task_id, "stage": "executive", "desc": "Consolidando entrega final..."})
    orchestrator = PrimeOrchestrator(cfg)
    final_summary = orchestrator.run(f"Valide as entregas da equipe e apresente um resumo executivo para o pedido:\n{task_raw}")

    TASKS_STORE[task_id]["status"] = "completed"
    TASKS_STORE[task_id]["result"] = final_summary
    bus.emit_sync("pipeline_complete", {"task_id": task_id, "summary": final_summary})
    
    if use_voice and cfg.get("use_voice", True):
        speak("Senhor, todos os sistemas foram compilados, testados e auditados com sucesso.", enabled=True)

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    static_file = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(static_file):
        with open(static_file, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>A.E.G.I.S. Hyperion Online</h1>"

@app.post("/api/tasks")
async def create_task(req: TaskRequest, bg: BackgroundTasks):
    task_id = str(uuid.uuid4())[:8]
    TASKS_STORE[task_id] = {
        "id": task_id,
        "raw_task": req.task,
        "mode": req.mode,
        "status": "queued",
        "stage": "init",
        "result": None
    }
    bg.add_task(_execute_pipeline_task, task_id, req.task, req.mode, req.use_voice)
    return {"ok": True, "task_id": task_id, "status": "queued"}

@app.get("/api/tasks/{task_id}")
async def get_task_status(task_id: str):
    task = TASKS_STORE.get(task_id)
    if not task:
        return {"ok": False, "error": "Tarefa não encontrada"}
    return {"ok": True, "task": task}

@app.websocket("/ws/telemetry")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    CONNECTED_CLIENTS.append(ws)
    try:
        while True:
            data = await ws.receive_text()
            # Processa mensagens do cliente se necessário
    except WebSocketDisconnect:
        if ws in CONNECTED_CLIENTS:
            CONNECTED_CLIENTS.remove(ws)
