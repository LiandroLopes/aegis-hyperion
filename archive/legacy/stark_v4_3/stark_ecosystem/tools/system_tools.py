"""
Ferramentas de sistema: terminal, arquivos, git e monitoramento de hardware.
Usadas pelo DevBuilder, OpsTester e SysOrchestrator.
"""

import os
import shutil
import subprocess
import time

from core.config import load_config

# ============================================================================
# TERMINAL
# ============================================================================

def run_command(command: str, timeout: int = 300) -> dict:
    """
    Executa um comando no terminal do sistema.
    Entradas: {"command": "dir", "cwd": "C:\\Users\\..."} (cwd é opcional)
    """
    cfg = load_config()
    cwd = command_cwd(command) or os.getcwd()
    args = _shell_args(cfg, command)

    start = time.time()
    try:
        proc = subprocess.run(
            args,
            capture_output=True, text=True, timeout=timeout, cwd=cwd,
            encoding="utf-8", errors="replace",
        )
        elapsed = time.time() - start
        return {
            "ok": proc.returncode == 0,
            "stdout": proc.stdout[-3000:],   # trunca para não poluir o contexto
            "stderr": proc.stderr[-1500:],
            "exit_code": proc.returncode,
            "elapsed_seconds": round(elapsed, 2),
            "command": command,
            "warning": "O resultado foi truncado a 3000 caracteres." if len(proc.stdout) > 3000 else None,
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"Comando excedeu {timeout}s e foi encerrado.",
                "command": command}
    except FileNotFoundError:
        return {"ok": False,
                "error": "Shell não encontrado. Instale/ajuste o shell configurado.",
                "command": command}


def command_cwd(command: str) -> str:
    """Extrai diretório de trabalho se especificado via cd inicial (util)."""
    return ""  # cwd é passado como parâmetro separado pelo agente


def _shell_args(cfg: dict, command: str) -> list:
    """Monta os argumentos do comando conforme o shell configurado (auto-detecção de plataforma)."""
    import platform as _pf
    shell = cfg.get("shell", "cmd")
    if _pf.system() != "Windows":
        # Em Linux/macOS sempre usa sh, independente da config de Windows
        return ["sh", "-c", command]
    if shell == "powershell":
        return ["powershell", "-Command", command]
    return ["cmd", "/c", command]


def run_command_with_cwd(command, cwd: str = "", timeout: int = 300) -> dict:
    """Variante com cwd explícito. Aceita string ou lista de argumentos."""
    cfg = load_config()
    workdir = cwd or os.getcwd()
    # Modelos às vezes respondem com lista de argumentos; converter para string
    if isinstance(command, list):
        command = " ".join('"' + str(c) + '"' if ' ' in str(c) else str(c)
                           for c in command)
    args = _shell_args(cfg, command)

    start = time.time()
    try:
        proc = subprocess.run(
            args, capture_output=True, text=True, timeout=timeout, cwd=workdir,
            encoding="utf-8", errors="replace",
        )
        return {
            "ok": proc.returncode == 0,
            "stdout": proc.stdout[-3000:],
            "stderr": proc.stderr[-1500:],
            "exit_code": proc.returncode,
            "elapsed_seconds": round(time.time() - start, 2),
            "command": command,
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"Comando excedeu {timeout}s.", "command": command}


# ============================================================================
# ARQUIVOS
# ============================================================================

def list_files(path: str = ".", max_items: int = 100) -> dict:
    """Lista arquivos e pastas de um diretório."""
    path = os.path.abspath(path)
    if not os.path.isdir(path):
        return {"ok": False, "error": f"Caminho não é um diretório: {path}"}
    try:
        entries = sorted(os.listdir(path))[:max_items]
        items = []
        for e in entries:
            full = os.path.join(path, e)
            items.append({
                "name": e,
                "type": "dir" if os.path.isdir(full) else "file",
                "size_bytes": os.path.getsize(full) if not os.path.isdir(full) else None,
            })
        return {"ok": True, "path": path, "items": items,
                "truncated": len(os.listdir(path)) > max_items}
    except PermissionError:
        return {"ok": False, "error": "Sem permissão para ler o diretório."}


def write_file(path: str, content: str) -> dict:
    """Cria ou sobrescreve um arquivo com o conteúdo informado."""
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"ok": True, "path": path, "bytes_written": len(content)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def read_file(path: str, max_chars: int = 6000) -> dict:
    """Lê o conteúdo de um arquivo (texto ou binário como texto)."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read(max_chars)
        return {"ok": True, "path": path, "content": content,
                "truncated": len(content) >= max_chars}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def delete_file(path: str, with_backup: bool = True) -> dict:
    """Remove arquivo com cópia de segurança automática (regra do ecossistema)."""
    cfg = load_config()
    if not os.path.exists(path):
        return {"ok": False, "error": "Arquivo não encontrado."}
    backup_dir = os.path.join(os.path.dirname(path), ".backup")
    if with_backup and cfg.get("create_backup", True):
        os.makedirs(backup_dir, exist_ok=True)
        dest = os.path.join(backup_dir, os.path.basename(path) + ".bak")
        # Evita sobrescrever backup existente
        counter = 1
        while os.path.exists(dest):
            dest = os.path.join(backup_dir, f"{os.path.basename(path)}.{counter}.bak")
            counter += 1
        shutil.copy2(path, dest)
    try:
        os.remove(path)
        return {"ok": True, "path": path, "backed_up": with_backup and cfg.get("create_backup", True)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def rename_path(path: str, new_name: str) -> dict:
    """Renomeia arquivo ou pasta (mantém o mesmo diretório pai)."""
    try:
        parent = os.path.dirname(path)
        dest = os.path.join(parent, new_name)
        os.rename(path, dest)
        return {"ok": True, "old": path, "new": dest}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def create_directory(path: str) -> dict:
    """Cria uma pasta (e as intermediárias necessárias)."""
    try:
        os.makedirs(path, exist_ok=True)
        return {"ok": True, "path": path}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ============================================================================
# GIT
# ============================================================================

def git_commit(message: str, path: str = ".") -> dict:
    """
    Faz commit com mensagem semântica (feat:, fix:, refactor:, docs:, test:, chore:).
    O agente deve escolher o prefixo correto.
    """
    steps = [
        "git add -A",
        f'git commit -m "{message}"',
    ]
    results = []
    for cmd in steps:
        r = run_command_with_cwd(cmd, cwd=path)
        results.append({"command": cmd, "result": r})
        if not r["ok"]:
            return {"ok": False, "error": r.get("stderr") or r.get("error"),
                    "steps": results}
    return {"ok": True, "steps": results}


def git_status(path: str = ".") -> dict:
    r = run_command_with_cwd("git status", cwd=path)
    r.update({"command": "git status"})
    return r


# ============================================================================
# MONITORAMENTO DE HARDWARE
# ============================================================================

def hardware_status() -> dict:
    """Relatório de CPU e RAM (multiplataforma)."""
    result = {"ok": True}

    # RAM (todas as plataformas)
    try:
        import psutil
        vm = psutil.virtual_memory()
        result["ram"] = {
            "total_gb": round(vm.total / (1024 ** 3), 2),
            "used_percent": vm.percent,
        }
        result["cpu"] = {
            "cores": psutil.cpu_count(),
            "usage_percent": psutil.cpu_percent(interval=1),
        }
    except ImportError:
        # Fallback: comando do sistema
        r = run_command("wmic OS get FreePhysicalMemory,TotalVisibleMemorySize /Value")
        result["ram"] = {"raw": r["stdout"].strip()}
        result["cpu"] = {"note": "instale psutil para métricas precisas"}

    return result
