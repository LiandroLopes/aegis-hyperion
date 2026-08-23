"""
AEGIS Hyperion — Digital Forensics & Database Inspection Tools
Leitura e análise forense de bancos SQLite, extração de tabelas,
reconstrução de linha do tempo e laudos periciais estruturados.
"""

import os
import sqlite3
import time
from typing import Any, Dict, List
from core.security import security

def inspect_sqlite(db_path: str, query: str = "") -> Dict[str, Any]:
    """Inspeciona esquemas, tabelas e registros de um banco SQLite sem alterá-lo."""
    is_safe, resolved = security.is_path_safe(db_path)
    if not is_safe or not os.path.exists(resolved):
        return {"ok": False, "error": f"Banco de dados SQLite não encontrado: {db_path}"}

    try:
        # Abre em modo Read-Only URI para garantir a integridade da evidência
        uri = f"file:{os.path.abspath(resolved)}?mode=ro"
        with sqlite3.connect(uri, uri=True) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Obtém lista de tabelas
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            tables = [row["name"] for row in cursor.fetchall()]

            data = {}
            if query:
                cursor.execute(query)
                data["query_results"] = [dict(r) for r in cursor.fetchmany(100)]
            else:
                for t in tables[:10]:
                    cursor.execute(f"SELECT * FROM `{t}` LIMIT 10")
                    data[t] = [dict(r) for r in cursor.fetchall()]

            return {
                "ok": True,
                "db_path": resolved,
                "tables": tables,
                "preview_data": data
            }
    except Exception as e:
        return {"ok": False, "error": str(e)}

def build_file_timeline(directory: str) -> Dict[str, Any]:
    """Gera linha do tempo (timeline) de criação e modificação de arquivos para auditoria."""
    is_safe, resolved = security.is_path_safe(directory)
    if not is_safe or not os.path.exists(resolved):
        return {"ok": False, "error": f"Diretório inválido: {directory}"}

    timeline = []
    try:
        for root, _, files in os.walk(resolved):
            for f in files:
                full = os.path.join(root, f)
                st = os.stat(full)
                timeline.append({
                    "file": f,
                    "path": full,
                    "size_bytes": st.st_size,
                    "modified_time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)),
                    "created_time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_ctime))
                })
        timeline.sort(key=lambda x: x["modified_time"], reverse=True)
        return {"ok": True, "directory": resolved, "total_artifacts": len(timeline), "timeline": timeline[:50]}
    except Exception as e:
        return {"ok": False, "error": str(e)}
