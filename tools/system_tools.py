"""
AEGIS Hyperion — Enterprise System & OS Tools
Operações seguras de sistema de arquivos e execução de processos.
"""

import os
import platform
import shutil
import subprocess
import time
from typing import Any, Dict, List, Optional
from core.security import security

def run_command(command: str, timeout: int = 60, cwd: Optional[str] = None) -> Dict[str, Any]:
    is_safe, reason = security.validate_command(command)
    if not is_safe:
        return {"ok": False, "error": reason, "stdout": "", "stderr": "", "exit_code": -1}

    is_win = platform.system() == "Windows"
    shell_args = ["cmd.exe", "/c", command] if is_win else ["sh", "-c", command]

    try:
        proc = subprocess.run(
            shell_args,
            cwd=cwd or os.getcwd(),
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace"
        )
        return {
            "ok": proc.returncode == 0,
            "stdout": security.sanitize_output(proc.stdout.strip()),
            "stderr": security.sanitize_output(proc.stderr.strip()),
            "exit_code": proc.returncode
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"Comando expirou o tempo limite de {timeout}s", "stdout": "", "stderr": "", "exit_code": 124}
    except Exception as e:
        return {"ok": False, "error": str(e), "stdout": "", "stderr": "", "exit_code": -1}

def write_file(file_path: str, content: str, create_backup: bool = True) -> Dict[str, Any]:
    is_safe, resolved = security.is_path_safe(file_path)
    if not is_safe:
        return {"ok": False, "error": resolved}

    try:
        os.makedirs(os.path.dirname(os.path.abspath(resolved)), exist_ok=True)
        if os.path.exists(resolved) and create_backup:
            backup_path = f"{resolved}.bak_{int(time.time())}"
            shutil.copy2(resolved, backup_path)

        with open(resolved, "w", encoding="utf-8") as f:
            f.write(content)

        return {"ok": True, "path": resolved, "bytes_written": len(content.encode("utf-8"))}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def read_file(file_path: str, max_lines: int = 1000) -> Dict[str, Any]:
    is_safe, resolved = security.is_path_safe(file_path)
    if not is_safe:
        return {"ok": False, "error": resolved}

    if not os.path.exists(resolved):
        return {"ok": False, "error": f"Arquivo não encontrado: {resolved}"}

    try:
        with open(resolved, "r", encoding="utf-8", errors="replace") as f:
            lines = [f.readline() for _ in range(max_lines)]
            content = "".join(lines)
        return {"ok": True, "path": resolved, "content": content, "lines_read": len(lines)}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def list_files(directory: str = ".", recursive: bool = False) -> Dict[str, Any]:
    is_safe, resolved = security.is_path_safe(directory)
    if not is_safe:
        return {"ok": False, "error": resolved}

    items = []
    try:
        if recursive:
            for root, dirs, files in os.walk(resolved):
                for d in dirs:
                    items.append({"name": d, "type": "directory", "path": os.path.join(root, d)})
                for f in files:
                    items.append({"name": f, "type": "file", "path": os.path.join(root, f)})
        else:
            for entry in os.scandir(resolved):
                items.append({
                    "name": entry.name,
                    "type": "directory" if entry.is_dir() else "file",
                    "path": entry.path,
                    "size_bytes": entry.stat().st_size if entry.is_file() else 0
                })
        return {"ok": True, "directory": resolved, "items": items, "count": len(items)}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def get_system_telemetry() -> Dict[str, Any]:
    res = {
        "platform": platform.system(),
        "platform_release": platform.release(),
        "cpu_percent": 0.0,
        "ram_total_gb": 8.0,
        "ram_used_percent": 25.0
    }
    try:
        import psutil
        mem = psutil.virtual_memory()
        res["cpu_percent"] = psutil.cpu_percent(interval=0.05)
        res["ram_total_gb"] = round(mem.total / (1024**3), 2)
        res["ram_used_percent"] = mem.percent
    except ImportError:
        pass
    return res
