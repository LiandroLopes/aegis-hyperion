"""
Memória de longo prazo do STARK — leve e local.

Grava o resultado final de cada tarefa (agente + texto + timestamp) em um
banco SQLite simples (.stark_memory.db, na pasta do projeto). Os agentes
podem consultar o histórico com ``recall_memory`` para reaproveitar
decisões de arquitetura passadas, preferências do usuário e soluções
anteriores — sem depender apenas da janela deslizante.

RAG pesado (embeddings + banco vetorial) pode ser adicionado depois;
esta camada cobre o essencial com busca por palavras-chave e recência.
"""

import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, ".stark_memory.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS memories ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "agent TEXT, "
        "task TEXT, "
        "content TEXT, "
        "created_at TEXT DEFAULT (datetime('now'))"
        ")")
    conn.commit()
    return conn


def save_memory(agent: str, task: str, content: str) -> dict:
    """Grava uma memória (resultado de tarefa) no banco."""
    try:
        with _connect() as conn:
            conn.execute("INSERT INTO memories (agent, task, content) "
                         "VALUES (?, ?, ?)", (agent, task, content))
        return {"ok": True, "message": "Memória gravada.",
                "agent": agent, "chars": len(content)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def recall_memory(query: str, limit: int = 5) -> dict:
    """Busca memórias passadas por palavras-chave (mais recentes primeiro)."""
    try:
        with _connect() as conn:
            rows = conn.execute(
                "SELECT agent, task, content, created_at FROM memories "
                "WHERE content LIKE ? ORDER BY id DESC LIMIT ?",
                (f"%{query}%", limit),
            ).fetchall()
        results = [{"agent": r[0], "task": r[1], "content": r[2][:800],
                    "created_at": r[3]} for r in rows]
        return {"ok": True, "query": query, "found": len(results),
                "memories": results}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def clear_memory() -> dict:
    """Apaga todo o histórico de memórias."""
    try:
        with _connect() as conn:
            conn.execute("DELETE FROM memories")
        return {"ok": True, "message": "Memória apagada."}
    except Exception as e:
        return {"ok": False, "error": str(e)}


MEMORY_TOOLS = {
    "save_memory": {
        "description": "Grava um resultado/decisão importante para uso futuro (aprendizado).",
        "parameters": {
            "type": "object",
            "properties": {
                "agent": {"type": "string", "description": "Nome do agente que grava"},
                "task": {"type": "string", "description": "Resumo curto da tarefa"},
                "content": {"type": "string", "description": "Conteúdo a memorizar (decisão, solução, preferência)"},
            },
            "required": ["agent", "task", "content"],
        },
        "execute": save_memory,
    },
    "recall_memory": {
        "description": "Busca memórias passadas por palavras-chave (projetos, decisões, preferências anteriores).",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Palavra-chave da busca (ex.: 'barbearia', 'docker')"},
                "limit": {"type": "integer", "description": "Máximo de resultados", "default": 5},
            },
            "required": ["query"],
        },
        "execute": recall_memory,
    },
}


if __name__ == "__main__":
    save_memory("test", "teste", "Memória de teste 123")
    print(recall_memory("123"))
    clear_memory()
    print("memória limpa")
