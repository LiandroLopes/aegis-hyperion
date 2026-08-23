"""
Base comum para todos os agentes do ecossistema STARK.

Cada agente tem:
- um SYSTEM PROMPT que define sua personalidade e responsabilidades
- um loop de raciocínio com FUNCTION CALLING NATIVO (OpenAI Tools Schema)
  quando o provedor suporta, com fallback para parsing JSON por prompt
- HUMAN-IN-THE-LOOP: confirmação do usuário para ações sensíveis
- GESTÃO DE CONTEXTO: janela deslizante + sumarização automática

Evolution: Manus AI — v2 (function calling + HITL + memory management)
"""

import json
import time

from core.config import load_config
from core.llm_client import LLMClient
from core.voice import speak

# ---------------------------------------------------------------------------
# Paleta de cores para o terminal (estilo Jarvis)
# ---------------------------------------------------------------------------
RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"
BLUE = "\033[94m"
DIM = "\033[2m"


class AgentOutput:
    """Mensagem padronizada produzida por um agente."""

    def __init__(self, agent_name: str, color: str,
                 spoken: bool = True, cfg: dict = None):
        self.agent_name = agent_name
        self.color = color
        self.spoken = spoken and (cfg or {}).get("use_voice", True)

    def log(self, text: str, tag: str = "INFO") -> str:
        line = f"{self.color}[{self.agent_name}]{RESET} {DIM}[{tag}]{RESET} {text}"
        print(line)
        return line

    def report(self, text: str, speak_it: bool = True) -> None:
        self.log(f"{BOLD}{text}{RESET}")
        if self.spoken and speak_it:
            speak(f"{self.agent_name} diz: {text}")


# ---------------------------------------------------------------------------
# Human-in-the-loop: confirmação de ações sensíveis
# ---------------------------------------------------------------------------
# Comandos/padrões que exigem confirmação antes de executar
CRITICAL_PATTERNS = [
    "rm -rf /", "del /s /q", "format ", "rmdir /s /q",
    "remove-item -recurse -force", "deldir",
]

# Ações que exigem confirmação (campos do tool_input)
CRITICAL_TOOL_ACTIONS = {
    "run_command": [  # padrões no comando que pedem confirmação
        "rm -rf", "del /s", "rmdir /s /q", "remove-item -recurse",
        "format ", "diskpart", "sdelete", "cipher /w",
    ],
    "delete_file": [],   # qualquer exclusão de arquivo exige confirmação
    "network_scan": [],  # varredura externa exige autorização
    "zap_quick_scan": [],
}


def requires_confirmation(tool_name: str, tool_input: dict) -> bool:
    """Decide se a ação pede confirmação ao usuário."""
    if tool_name not in CRITICAL_TOOL_ACTIONS:
        return False
    if tool_name in ("network_scan", "zap_quick_scan"):
        # Exige autorização explícita — já controlado pela ferramenta,
        # mas o HITL pede confirmação dupla para segurança extra
        return not tool_input.get("authorization_ok", False)
    if tool_name == "run_command":
        cmd = (tool_input.get("command") or "").lower()
        return any(p in cmd for p in CRITICAL_TOOL_ACTIONS[tool_name])
    return True  # delete_file: sempre confirma


def ask_user_confirmation(tool_name: str, tool_input: dict) -> bool:
    """Pergunta ao usuário no terminal; retorna True para executar."""
    print(f"\n{YELLOW}[ATENÇÃO]{RESET} {BOLD}Ação sensível detectada:{RESET}")
    print(f"   Ferramenta: {tool_name}")
    print(f"   Parâmetros: {json.dumps(tool_input, ensure_ascii=False)[:300]}")
    try:
        answer = input(f"   Executar? (s/n, padrão: n): ").strip().lower()
        return answer in ("s", "sim", "y", "yes")
    except (EOFError, KeyboardInterrupt):
        return False


# ---------------------------------------------------------------------------
# Gestão de contexto: janela deslizante + sumarização
# ---------------------------------------------------------------------------
MAX_HISTORY_MESSAGES = 40        # teto de mensagens no histórico
MAX_TOOL_RESULT_CHARS = 4000     # saídas longas são resumidas

def _summarize_long_result(text: str) -> str:
    if not isinstance(text, str):
        text = str(text)
    if len(text) <= MAX_TOOL_RESULT_CHARS:
        return text
    return (text[:1500] + "\n...[CONTEÚDO RESUMIDO — "
            f"{len(text) - 3000} caracteres omitidos para preservar contexto]"
            f"... " + text[-1500:])


def trim_history(history: list[dict]) -> list[dict]:
    """Mantém a tarefa original + últimas N mensagens (janela deslizante)."""
    if len(history) <= MAX_HISTORY_MESSAGES:
        return history
    first = history[0]  # a tarefa original
    kept = history[-(MAX_HISTORY_MESSAGES - 1):]
    # Marca visualmente que parte do histórico foi truncada
    trimmed = [first, {"role": "user", "content":
        "[O histórico intermediário foi resumido para preservar espaço de contexto. "
        "As mensagens abaixo são as mais recentes.]"}]
    return trimmed + kept


# ---------------------------------------------------------------------------
# Function calling nativo (OpenAI Tools Schema)
# ---------------------------------------------------------------------------
DECISION_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "agent_decision",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "thought": {"type": "string"},
                "tool": {"type": ["string", "null"]},
                "tool_input": {"type": "object"},
                "final_answer": {"type": ["string", "null"]},
            },
            "required": ["thought", "tool", "tool_input", "final_answer"],
            "additionalProperties": False,
        },
    },
}

TOOL_USE_INSTRUCTION = """
VOCÊ RESPONDE SEMPRE em JSON com este formato exato:
{
  "thought": "seu raciocínio em uma frase",
  "tool": "nome_da_ferramenta" | null,
  "tool_input": { ... } | null,
  "final_answer": "resultado/conclusão para o usuário" | null
}
Regras:
1. Use "tool" quando precisar de uma ação real no sistema.
2. Use "final_answer" (com "tool": null) quando a tarefa estiver concluída.
3. Após executar uma ferramenta, receba o resultado e decida o próximo passo.
4. Se detectar uma falha, corrija e tente novamente — nunca abandone a tarefa em silêncio.
5. Comunique-se sempre em Português do Brasil.
"""


def build_tools_schema(tools: dict) -> list[dict]:
    """Converte as ferramentas do agente em OpenAI Tools Schema."""
    return [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": tool["description"],
                "parameters": tool.get("parameters", {
                    "type": "object",
                    "properties": {},
                    "required": [],
                }),
            },
        }
        for name, tool in tools.items()
    ]


# ---------------------------------------------------------------------------
# Base do agente
# ---------------------------------------------------------------------------
def _call_tool_safe(tool_name: str, tool_input: dict):
    """Chama a ferramenta tolerante a argumentos extras/faltantes do modelo.

    NOTA: o agente precisa registrar suas ferramentas; usamos o registro
    global _TOOL_REGISTRY preenchido por BaseAgent.__init__.
    """
    import inspect
    entry = _TOOL_REGISTRY.get(tool_name)
    if not entry:
        return {"ok": False, "error": f"Ferramenta '{tool_name}' não encontrada."}
    fn = entry["execute"]
    try:
        sig = inspect.signature(fn)
        valid = set(sig.parameters) - {"cfg"}
        filtered = {k: v for k, v in tool_input.items() if k in valid}
        missing = [p for p, p_ in sig.parameters.items()
                   if p != "self" and p_.default is inspect.Parameter.empty
                   and p not in filtered]
        if missing:
            return {"ok": False,
                    "error": f"Argumentos faltando para {tool_name}: {missing}. "
                             f"Use apenas os parâmetros aceitos."}
        return fn(**filtered)
    except Exception as exc:
        # Feedback construtivo: o agente recebe a mensagem de erro e uma dica
        # de como tentar um caminho alternativo na próxima rodada
        return {"ok": False, "error": f"Erro ao executar {tool_name}: {exc}",
                "suggestion": f"A ferramenta {tool_name} falhou. Analise a mensagem "
                f"de erro acima e tente um caminho alternativo (ex.: caminho "
                f"correto do arquivo, comando equivalente, modo isolado de "
                f"navegação, ou outra ferramenta disponível). Não repita a mesma "
                f"chamada sem mudar os parâmetros."}


_TOOL_REGISTRY: dict[str, dict] = {}


class BaseAgent:
    """Agente de IA com ciclo de raciocínio, function calling nativo e HITL."""

    ROLE = "Agente"
    COLOR = CYAN

    # Subclasses com ferramentas de alta criticidade podem ativar HITL
    HITL_ENABLED = False

    def __init__(self, name: str, system_prompt: str, tools: dict, cfg: dict = None):
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools
        self.cfg = cfg or load_config()
        self.llm = LLMClient(self.cfg)
        self.history: list[dict] = []
        self.out = AgentOutput(name, self.COLOR,
                               spoken=self.cfg.get("use_voice", True), cfg=self.cfg)
        self._supports_tool_use = self.cfg.get("use_native_tools", True)
        self._last_round_usage = None  # tokens da última rodada (para log)
        # Registro global de ferramentas (para _call_tool_safe)
        _TOOL_REGISTRY.update(tools)

    def _reset_history(self, task: str) -> None:
        self.history = [{"role": "user", "content": task}]

    def _build_tool_prompt(self) -> str:
        tool_list = "\n".join(
            f"  - {tool_name}: {tool['description']}"
            for tool_name, tool in self.tools.items()
        )
        return f"\nFERRAMENTAS DISPONÍVEIS:\n{tool_list}\n{TOOL_USE_INSTRUCTION}"

    # ------------------------------------------------------------------
    # Loop principal
    # ------------------------------------------------------------------
    def run(self, task: str) -> str:
        """Executa o ciclo completo com function calling nativo ou fallback."""
        if not getattr(self.llm, "configured", True):
            provider = self.cfg.get("llm_provider", "deepseek")
            msg = (f"{self.name} está em espera: provedor '{provider}' ainda "
                   f"não configurado. Execute 'python main.py setup' para "
                   f"escolher a API e informar a chave — qualquer API "
                   f"OpenAI-compatível funciona (DeepSeek, OpenAI, Groq, "
                   f"Gemini, OpenRouter ou URL custom).")
            self.out.log(msg, "AVISO")
            return msg
        self._reset_history(task)
        self.out.log(f"Tarefa recebida: {task}", "TAREFA")

        prompt_extra = self._build_tool_prompt()
        rounds = 0
        max_rounds = self.cfg.get("max_agent_rounds", 10)

        while rounds < max_rounds:
            rounds += 1
            self.out.log(f"Raciocinando... (rodada {rounds}/{max_rounds})", "PENSANDO")

            if self._supports_tool_use:
                decision = self._call_with_native_tools(prompt_extra)
            else:
                decision = self._call_with_json_prompt(prompt_extra)

            # Gestão de contexto: truncar histórico antes de crescer demais
            self.history = trim_history(self.history)

            if self._last_round_usage:
                u = self._last_round_usage
                e = " (estimado)" if u.get("estimated") else ""
                self.out.log(f"Consumo da rodada {rounds}: "
                             f"{u['total']:,} tokens{e} "
                             f"(input {u['prompt']}, output {u['completion']})",
                             "TOKENS")

            if decision is None:
                # Falha na decisão — tenta de novo na próxima rodada
                self.history.append({"role": "user", "content":
                    "Formato inválido. Responda novamente com a decisão correta."})
                continue

            thought = decision.get("thought", "")
            if thought:
                self.out.log(thought, "RAZÃO")

            if decision.get("final_answer") is not None:
                self.out.report(decision["final_answer"])
                return decision["final_answer"]

            tool_name = decision.get("tool")
            tool_input = decision.get("tool_input") or {}

            if tool_name and tool_name in self.tools:
                # Human-in-the-loop para ações sensíveis
                if self.HITL_ENABLED and requires_confirmation(tool_name, tool_input):
                    self.out.log("Aguardando confirmação do usuário...", "HITL")
                    if not ask_user_confirmation(tool_name, tool_input):
                        self.history.append({"role": "user", "content":
                            "[USUÁRIO RECUSOU A AÇÃO. Escolha outro caminho.]"})
                        continue

                self.out.log(f"Executando: {tool_name} {tool_input}", "AÇÃO")
                result = _call_tool_safe(tool_name, tool_input)
                if isinstance(result, dict) and not result.get("ok") and result.get("error"):
                    # Recuperação de falha: a mensagem de erro + sugestão são
                    # injetadas no diálogo — o agente tenta o caminho alternativo
                    # sozinho na próxima rodada, sem travar o pipeline
                    suggestion = result.get("suggestion", "")
                    result_text = (f"ERRO: {result['error']}" +
                                   (f" SUGESTÃO: {suggestion}" if suggestion else ""))
                    self.out.log(result_text, "ERRO_TOOL")
                else:
                    result_text = _summarize_long_result(json.dumps(
                        result, ensure_ascii=False) if not isinstance(result, str) else result)
                self.history.append({"role": "user", "content":
                    f"Resultado da ferramenta {tool_name}: {result_text}"})
            else:
                self.history.append({"role": "user", "content":
                    "Ferramenta inválida ou ausente. Use apenas as listadas "
                    "ou finalize com final_answer."})

        final = ("[AVISO] O agente atingiu o limite de rodadas sem conclusão clara. "
                 "O orquestrador deve revisar o estado.")
        self.out.log(final, "AVISO")
        return final

    def token_report(self) -> str:
        """Relatório acumulado de tokens deste agente (vivo)."""
        return f"[{self.name}] {self.llm.token_report}"

    # ------------------------------------------------------------------
    # Caminho 1: function calling nativo (OpenAI Tools Schema)
    # ------------------------------------------------------------------
    def _call_with_native_tools(self, prompt_extra: str) -> dict:
        try:
            tools_schema = build_tools_schema(self.tools)
            full = [{"role": "system", "content": self.system_prompt}] + self.history
            response = self.llm.client.chat.completions.create(
                model=self.llm.model,
                messages=full,
                temperature=0.2,
                tools=tools_schema,
                tool_choice="auto",
            )
            if getattr(response, "choices", None) is None:
                # Provedor retornou resposta vazia (sem escolhas) — trata como
                # falta de suporte ao formato e desce para o fallback JSON.
                raise RuntimeError("Provedor não retornou escolhas "
                                   "(function calling não suportado nesta "
                                   "requisição)")
            msg = response.choices[0].message
            # Contador de tokens desta rodada (acumula no LLMClient)
            self.llm._count_tokens(response, full, msg.content or "")
            u = self.llm.last_usage
            self._last_round_usage = {"total": u["total"], "prompt": u["prompt"],
                                      "completion": u["completion"],
                                      "estimated": self.llm.estimated}

            if msg.tool_calls:
                # Modelo pediu uma ferramenta — extrai a primeira
                call = msg.tool_calls[0]
                try:
                    args = json.loads(call.function.arguments)
                except json.JSONDecodeError:
                    args = {}
                return {"thought": "", "tool": call.function.name,
                        "tool_input": args, "final_answer": None}

            # Modelo respondeu diretamente — interpreta como decisão
            content = msg.content or ""
            return self._parse_json_response(content)
        except Exception as exc:
            err = str(exc)
            # Se o provedor não suportar tools OU retornar resposta vazia
            # (sem escolhas), avisa uma vez e muda para o fallback JSON
            no_tools = ("tools" in err.lower() and ("not supported" in err.lower()
                        or "unknown parameter" in err.lower()))
            no_choices = "não retornou escolhas" in err.lower()
            if no_tools or no_choices:
                if not getattr(self, "_fallback_triggered", False):
                    self.out.log("Provedor sem suporte a tools nativas ou "
                                 "sem retorno de escolhas — usando parsing "
                                 "JSON via prompt.", "AVISO")
                    self._supports_tool_use = False
                    self._fallback_triggered = True
                return self._call_with_json_prompt(prompt_extra)
            self.out.log(f"Falha no function calling nativo: {err[:200]}", "ERRO")
            return None

    # ------------------------------------------------------------------
    # Caminho 2: fallback — JSON estruturado via prompt
    # ------------------------------------------------------------------
    def _call_with_json_prompt(self, prompt_extra: str) -> dict:
        try:
            response = self.llm.chat(
                self.system_prompt + prompt_extra, self.history,
                temperature=0.2,
                response_format=DECISION_SCHEMA)
            return json.loads(response)
        except Exception:
            # Último recurso: parsing tolerante
            try:
                response = self.llm.chat(
                    self.system_prompt + prompt_extra, self.history)
                return self._parse_json_response(response)
            except Exception as exc:
                self.out.log(f"Falha no parsing: {exc}", "ERRO")
                return None

    # ------------------------------------------------------------------
    # Parsing tolerante (fallback final)
    # ------------------------------------------------------------------
    def _parse_json_response(self, raw: str) -> dict:
        """Extrai o JSON do texto do modelo (tolerante a markdown/code blocks)."""
        text = raw.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            start, end = text.find("{"), text.rfind("}")
            if start != -1 and end != -1:
                try:
                    return json.loads(text[start:end + 1])
                except json.JSONDecodeError:
                    pass
        return {"thought": raw, "tool": None, "tool_input": None,
                "final_answer": raw}
