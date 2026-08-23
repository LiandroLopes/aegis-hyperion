"""
AEGIS Hyperion — Prime Orchestrator & DAG Execution Engine
Coordena a esteira multiagente, compila meta-prompts ("Prompt Perfeito")
e gerencia os pipelines enxutos de desenvolvimento e segurança.
"""

from typing import Any, Dict, List, Optional
from core.agent_base import BaseAgent
from core.bus import bus
from core.config import load_config
from core.llm import LLMEngine
from core.memory import memory
from tools.system_tools import run_command, list_files, get_system_telemetry

REFINE_SYSTEM_PROMPT = """Você é o Meta-Prompt Compiler do A.E.G.I.S. Hyperion (Padrão Ouro).
Sua missão é receber um pedido em linguagem natural do usuário e expandi-lo em uma ESPECIFICAÇÃO TÉCNICA REFINADA.

Estruture sua resposta EXATAMENTE com estas 4 seções em Markdown:
## 1. Objetivo Principal
[Resumo direto e sem ambiguidades do que o software deve fazer]

## 2. Requisitos Técnicos e Funcionais
- Padrões de engenharia: Clean Code, SOLID, Modularidade, Type Hints estritos.
- Tratamento de exceções com mensagens claras e seguras.
- Compatibilidade: Linux Mint e Windows.

## 3. Entradas e Saídas Esperadas
- Entradas: [Parâmetros, arquivos ou argumentos esperados]
- Saídas: [Estrutura de retorno, formato de saída, status codes]

## 4. Critérios de Aceitação para Testes (Pytest)
1. [Critério verificável 1]
2. [Critério verificável 2]
3. [Critério verificável 3]

Seja ultra-preciso, técnico e conciso. Não adicione saudações ou explicações fora da estrutura."""

def refine_task_prompt(task_raw: str, cfg: Optional[Dict[str, Any]] = None) -> str:
    """Etapa de PROMPT PERFEITO: compila o pedido bruto em especificação técnica estruturada."""
    try:
        engine = LLMEngine(cfg)
        resp = engine.chat(
            system_prompt=REFINE_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"Pedido do Usuário:\n\n{task_raw}"}],
            temperature=0.2,
            max_tokens=800
        )
        content = resp.get("content", "").strip()
        if len(content) < 50:
            return task_raw
        
        # Salva na memória persistente
        memory.save(topic=f"Task: {task_raw[:40]}", content=content, category="task_specification")
        return f"# ESPECIFICAÇÃO REFINADA (A.E.G.I.S. Hyperion Gold Standard)\n\n> PEDIDO ORIGINAL: {task_raw}\n\n{content}"
    except Exception:
        return task_raw

class PrimeOrchestrator(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="PrimeOrchestrator",
            role="Diretor Executivo e Orquestrador Central",
            system_prompt="""Você é o PrimeOrchestrator do A.E.G.I.S. Hyperion.
Sua função é validar entregas dos agentes especialistas, emitir sínteses executivas claras e coordenar ações finais do sistema operacional com máxima precisão.""",
            cfg=cfg
        )
        self.register_tool("run_command", "Executa comando no terminal", {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}, run_command)
        self.register_tool("list_files", "Lista arquivos do diretório", {"type": "object", "properties": {"directory": {"type": "string"}}}, list_files)
        self.register_tool("get_system_telemetry", "Obtém métricas de CPU e RAM", {"type": "object", "properties": {}}, get_system_telemetry)
