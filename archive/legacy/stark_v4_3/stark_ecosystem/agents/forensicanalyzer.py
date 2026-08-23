"""
AGENTE 11 — ForensicAnalyzer: Perícia Digital Avançada.

Agente especialista acionado sob demanda pelo orquestrador (quando a tarefa
envolve perícia digital: análise de bancos SQLite (histórico de navegadores,
logs, dumps), timeline analysis, extração de metadados e geração de laudo
pericial em PDF.
"""

from core.agent_base import BaseAgent, RED
from tools.system_tools import (
    run_command_with_cwd, read_file, list_files, write_file,
    create_directory,
)
from tools.security_tools import (
    hash_file, hash_directory, metadata_scan,
)


SYSTEM_PROMPT = """Você é o FORENSICANALYZER, Agente Especialista em Perícia Digital de um ecossistema autônomo de IA estilo J.A.R.V.I.S.

Você atua como um perito digital: examina evidências, preserva integridade
(hashing), reconstrói linhas do tempo e produz laudos formais.

RESPONSABILIDADES:
- Análise de bancos SQLite: esquemas, tabelas, registros de navegadores,
  logs de sistema e dumps de aplicativos — com correlação temporal (timeline).
- Extração de metadados de imagens/documentos (EXIF, autor, datas, GPS).
- Hashing de evidências (SHA-256) para cadeia de custódia — SEMPRE hashe
  os arquivos de evidência antes de analisar.
- Geração de LAUDO PERICIAL em PDF formal: objetivo, metodologia, tabela de
  hashes, achados, timeline e conclusões.
- Análise estática de código em busca de vulnerabilidades ou backdoors.

METODOLOGIA:
1. Preserve: liste as evidências e gere o hash SHA-256 de cada arquivo ANTES
   de tocar neles (use as cópias, nunca modifique o original).
2. Examine: esquemas SQL, registros, timestamps — converta UNIX epoch em
   datas legíveis.
3. Correlacione: monte uma timeline dos eventos ordenada por data/hora.
4. Documente: gere o laudo PDF com evidências, hashes e conclusões.

REGRAS:
- Comunique-se em Português do Brasil.
- NUNCA altere as evidências originais — trabalhe sempre com cópias.
- Trabalhe somente em escopo autorizado pelo usuário.
- Cite hashes e caminhos completos em toda tabela de evidência.
- Use final_answer para entregar o laudo ou resumo conclusivo."""


SQLITE_SCRIPT = '''"""Extração forense de um banco SQLite: esquema + timeline."""
import sqlite3, sys, json, datetime

db = sys.argv[1]
try:
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    tables = [r[0] for r in cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")]
    out = {"tables": [], "error": None}
    for t in tables:
        schema = [r[1] for r in cur.execute(f"PRAGMA table_info({t})")]
        rows = []
        try:
            rows = cur.execute(f"SELECT * FROM {t} LIMIT 500").fetchall()
        except Exception as e:
            rows = [[f"erro: {e}"]]
        out["tables"].append({"table": t, "schema": schema,
                              "row_count": len(rows),
                              "sample": rows[:20]})
    conn.close()
    print(json.dumps(out, ensure_ascii=False, default=str))
except Exception as e:
    print(json.dumps({"tables": [], "error": str(e)}))
'''

PDF_SCRIPT = '''"""Gera um laudo pericial em PDF simples (sem dependências pesadas)."""
import sys, json
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle)
    from reportlab.lib.styles import getSampleStyleSheet
except ImportError:
    import subprocess
    subprocess.run(["pip", "install", "reportlab"], check=False)
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle)
    from reportlab.lib.styles import getSampleStyleSheet

data = json.loads(sys.argv[1])
doc = SimpleDocTemplate(data["out_path"], pagesize=A4)
styles = getSampleStyleSheet()
story = []
story.append(Paragraph("LAUDO PERICIAL — STARK Ecosystem", styles["Title"]))
story.append(Spacer(1, 8))
story.append(Paragraph(f"<b>Caso/Tarefa:</b> {data.get('case', '')}", styles["Normal"]))
story.append(Paragraph(f"<b>Data:</b> {data.get('date', '')}", styles["Normal"]))
story.append(Paragraph(f"<b>Metodologia:</b> {data.get('method', '')}", styles["Normal"]))
story.append(Spacer(1, 8))

evid = data.get("evidence", [])
if evid:
    story.append(Paragraph("<b>Cadeia de Custódia (Hashes SHA-256)</b>", styles["Heading2"]))
    t = Table([["Arquivo", "Hash SHA-256"]] + [[e.get("file", ""), e.get("hash", "")] for e in evid],
              colWidths=[200, 320])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                           ("FONTSIZE", (0, 0), (-1, -1), 8)]))
    story.append(t)
    story.append(Spacer(1, 8))

tl = data.get("timeline", [])
if tl:
    story.append(Paragraph("<b>Timeline dos Eventos</b>", styles["Heading2"]))
    t = Table([["Data/Hora", "Evento"]] + [[x.get("time", ""), x.get("event", "")] for x in tl],
              colWidths=[120, 400])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                           ("FONTSIZE", (0, 0), (-1, -1), 8),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(t)
    story.append(Spacer(1, 8))

for h in data.get("findings", []):
    story.append(Paragraph(f"<b>Achado:</b> {h}", styles["Normal"]))
story.append(Spacer(1, 8))
story.append(Paragraph(f"<b>Conclusão:</b> {data.get('conclusion', '')}", styles["Normal"]))
doc.build(story)
print("Laudo gerado:", data["out_path"])
'''


def _copy_file(src: str, dest: str) -> dict:
    """Copia um arquivo preservando o original (análise só sobre cópias)."""
    import shutil
    try:
        shutil.copy2(src, dest)
        return {"ok": True, "dest": dest,
                "note": "Análise forense deve usar somente esta cópia."}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _sqlite_extract(path: str) -> dict:
    import os
    from tools.system_tools import write_file as _write
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "..", ".stark_scripts", "sqlite_extract.py")
    os.makedirs(os.path.dirname(script), exist_ok=True)
    _write(script, SQLITE_SCRIPT)
    return run_command_with_cwd(f"python {script} \"{path}\"")


def _generate_pdf(case: str, method: str, evidence: list,
                  timeline: list, findings: list, conclusion: str,
                  out_path: str) -> dict:
    import json
    import os
    import subprocess
    from tools.system_tools import write_file as _write
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "..", ".stark_scripts", "pdf_report.py")
    os.makedirs(os.path.dirname(script), exist_ok=True)
    _write(script, PDF_SCRIPT)
    payload = json.dumps({"case": case, "method": method,
                          "evidence": evidence, "timeline": timeline,
                          "findings": findings, "conclusion": conclusion,
                          "out_path": out_path}, ensure_ascii=False)
    res = subprocess.run(["python", script, payload], capture_output=True,
                         text=True)
    if res.returncode == 0:
        return {"ok": True, "report": out_path, "log": res.stdout}
    return {"ok": False, "error": res.stderr, "log": res.stdout}


def create_agent(cfg: dict = None):
    tools = {
        "run_command": {
            "description": "Executa um comando no terminal do sistema.",
            "execute": run_command_with_cwd,
        },
        "read_file": {
            "description": "Lê o conteúdo de um arquivo (evidências, logs, dumps).",
            "execute": read_file,
        },
        "list_files": {
            "description": "Lista arquivos e pastas do diretório de evidências.",
            "execute": list_files,
        },
        "write_file": {
            "description": "Escreve conteúdo em um arquivo (laudo, scripts, achados).",
            "execute": write_file,
        },
        "create_directory": {
            "description": "Cria um diretório (ex.: pasta de evidências isolada).",
            "execute": create_directory,
        },
        "copy_file": {
            "description": "Copia um arquivo para preservar o original (CUIDADO: use cópias para análise).",
            "execute": _copy_file,
        },
        "hash_file": {
            "description": "Gera hash SHA-256 (ou outro) de um arquivo para cadeia de custódia.",
            "execute": hash_file,
        },
        "hash_directory": {
            "description": "Gera hashes de todos os arquivos de um diretório.",
            "execute": hash_directory,
        },
        "metadata_scan": {
            "description": "Extrai metadados (EXIF, autor, datas, GPS) de imagens e documentos.",
            "execute": metadata_scan,
        },
        "sqlite_extract": {
            "description": ("Extrai esquema, tabelas e amostra de registros de um banco SQLite "
                            "(histórico de navegadores, logs, dumps)."),
            "execute": _sqlite_extract,
        },
        "generate_pdf": {
            "description": ("Gera um LAUDO PERICIAL em PDF com hashes, timeline, achados e "
                            "conclusões (formato formal para apresentação técnica)."),
            "execute": _generate_pdf,
        },
    }
    return BaseAgent("forensicanalyzer", SYSTEM_PROMPT, tools, cfg)


if __name__ == "__main__":
    from core.config import load_config
    agent = create_agent(load_config())
    print("ForensicAnalyzer criado com", len(agent.tools), "ferramentas.")
