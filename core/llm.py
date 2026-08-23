"""
AEGIS Hyperion — Unified LLM Engine
Cliente assíncrono e síncrono unificado com tolerância a falhas e backoff exponencial.
"""

import json
import time
from typing import Any, Dict, List, Optional
from core.config import get_llm_settings, load_config
from core.security import security

class LLMEngine:
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        self.cfg = cfg or load_config()
        self.settings = get_llm_settings(self.cfg)
        self.model = self.settings["model"]
        self.client = None
        try:
            import openai
            self.client = openai.OpenAI(
                base_url=self.settings["base_url"],
                api_key=self.settings["api_key"] or "dummy_key",
                timeout=120.0
            )
        except Exception:
            pass

        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.call_count = 0

    def chat(
        self,
        system_prompt: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int = 4096,
        tools: Optional[List[Dict[str, Any]]] = None,
        retries: int = 3
    ) -> Dict[str, Any]:
        if not self.client:
            return {
                "content": "[A.E.G.I.S. Core]: Pacote 'openai' não encontrado. Execute 'pip install -r requirements.txt'.",
                "tool_calls": [],
                "finish_reason": "error",
                "usage": {"prompt_tokens": 0, "completion_tokens": 0}
            }

        full_messages = [{"role": "system", "content": system_prompt}] + messages
        delay = 2.0
        last_error = None

        for attempt in range(retries):
            try:
                self.call_count += 1
                kwargs: Dict[str, Any] = {
                    "model": self.model,
                    "messages": full_messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
                if tools:
                    kwargs["tools"] = tools
                    kwargs["tool_choice"] = "auto"

                resp = self.client.chat.completions.create(**kwargs)
                if resp.usage:
                    self.total_prompt_tokens += resp.usage.prompt_tokens
                    self.total_completion_tokens += resp.usage.completion_tokens
                else:
                    self.total_prompt_tokens += 500
                    self.total_completion_tokens += 500

                choice = resp.choices[0]
                message = choice.message
                tool_calls_data = []
                if message.tool_calls:
                    for tc in message.tool_calls:
                        tool_calls_data.append({
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        })

                content = message.content or ""
                return {
                    "content": security.sanitize_output(content),
                    "tool_calls": tool_calls_data,
                    "finish_reason": choice.finish_reason,
                    "usage": {
                        "prompt_tokens": resp.usage.prompt_tokens if resp.usage else 0,
                        "completion_tokens": resp.usage.completion_tokens if resp.usage else 0
                    }
                }
            except Exception as e:
                last_error = e
                time.sleep(delay)
                delay *= 2

        return {
            "content": f"[A.E.G.I.S. Core Alert]: Falha na comunicação com o provedor ({last_error}).",
            "tool_calls": [],
            "finish_reason": "error",
            "usage": {"prompt_tokens": 0, "completion_tokens": 0}
        }
