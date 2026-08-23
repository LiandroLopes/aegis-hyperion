"""
AEGIS Hyperion — Autonomous Base Agent Framework
Classe base de agente com registro dinâmico de ferramentas (tools),
gestão de contexto, emissão de eventos assíncronos e loop de raciocínio ReAct.
"""

import json
from typing import Any, Callable, Dict, List, Optional
from core.bus import bus
from core.llm import LLMEngine
from core.security import security

class BaseAgent:
    def __init__(
        self,
        name: str,
        role: str,
        system_prompt: str,
        cfg: Optional[Dict[str, Any]] = None
    ):
        self.name = name
        self.role = role
        self.system_prompt = system_prompt
        self.cfg = cfg or {}
        self.llm = LLMEngine(self.cfg)
        self.tools: Dict[str, Callable] = {}
        self.tools_schema: List[Dict[str, Any]] = []
        self.history: List[Dict[str, Any]] = []
        self.max_turns = self.cfg.get("max_context_turns", 40)

    def register_tool(self, name: str, description: str, parameters: Dict[str, Any], func: Callable) -> None:
        self.tools[name] = func
        self.tools_schema.append({
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": parameters
            }
        })

    def run(self, task: str, max_iterations: int = 15) -> str:
        """Executa o ciclo de raciocínio e execução do agente."""
        bus.emit_sync("agent_start", {"agent": self.name, "task": task})
        self.history = [{"role": "user", "content": task}]
        final_answer = ""

        for iteration in range(max_iterations):
            # Limita tamanho do histórico
            if len(self.history) > self.max_turns:
                self.history = self.history[-self.max_turns:]

            resp = self.llm.chat(
                system_prompt=self.system_prompt,
                messages=self.history,
                tools=self.tools_schema if self.tools_schema else None
            )

            content = resp.get("content", "")
            tool_calls = resp.get("tool_calls", [])

            if content:
                bus.emit_sync("agent_thought", {"agent": self.name, "content": content})

            # Se não houver chamadas de ferramenta, conclui a resposta
            if not tool_calls:
                final_answer = content
                self.history.append({"role": "assistant", "content": content})
                break

            # Executa ferramentas
            self.history.append({
                "role": "assistant",
                "content": content,
                "tool_calls": tool_calls
            })

            for tc in tool_calls:
                func_name = tc["function"]["name"]
                args_str = tc["function"]["arguments"]
                try:
                    args = json.loads(args_str)
                except Exception:
                    args = {}

                bus.emit_sync("agent_tool_call", {
                    "agent": self.name,
                    "tool": func_name,
                    "args": args
                })

                # Executa a função
                result_str = ""
                if func_name in self.tools:
                    try:
                        res = self.tools[func_name](**args)
                        result_str = str(res)
                    except Exception as e:
                        result_str = f"Erro na execução da ferramenta '{func_name}': {e}"
                else:
                    result_str = f"Ferramenta desconhecida: '{func_name}'"

                # Trunca saída de ferramenta muito longa para poupar tokens
                if len(result_str) > 4000:
                    result_str = result_str[:4000] + "\n... [Saída truncada para otimização de contexto]"

                bus.emit_sync("agent_tool_result", {
                    "agent": self.name,
                    "tool": func_name,
                    "result": result_str[:200]
                })

                self.history.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": result_str
                })

        bus.emit_sync("agent_complete", {"agent": self.name, "output": final_answer})
        return final_answer
