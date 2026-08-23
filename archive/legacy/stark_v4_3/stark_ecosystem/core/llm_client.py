"""
Cliente LLM unificado — funciona com QUALQUER provedor compatível com OpenAI:

- DeepSeek      (online)   -> https://api.deepseek.com
- Ollama        (offline)  -> http://localhost:11434
- OpenAI        (online)   -> https://api.openai.com/v1
- Groq          (online)   -> https://api.groq.com/openai/v1
- OpenRouter    (online)   -> https://openrouter.ai/api/v1
- Gemini        (online)   -> https://generativelanguage.googleapis.com/v1beta/openai
- LM Studio     (local)    -> http://localhost:1234/v1
- AnyScale/Together/etc.   -> URL do seu provedor

Para usar um provedor não listado, basta definir no stark_config.json:
    "llm_provider": "custom"
    "custom_base_url": "https://URL_DO_PROVEDOR/v1"
    "custom_api_key": "SUA_CHAVE"
    "custom_model": "nome_do_modelo"
"""

import openai

from core.config import get_api_settings, load_config


class LLMClient:
    """Envia conversas para o modelo configurado e retorna a resposta."""

    def __init__(self, cfg: dict = None):
        self.cfg = cfg or load_config()
        settings = get_api_settings(self.cfg)
        self.model = settings["model"]
        # Contador de tokens (por instância)
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.token_total = 0
        self.estimated = False
        self.last_usage = None
        # Em instalação nova (sem chave configurada ainda), permitir criar o
        # cliente com um placeholder — o erro amigável aparece no chat, não na
        # inicialização (isso mantém o terminal e a Web API funcionais para
        # configuração via `python main.py setup`).
        api_key = settings["api_key"]
        self.configured = bool(api_key) or self.cfg.get("llm_provider") == "ollama"
        if not self.configured:
            api_key = "STARK_PENDENTE_SETUP"
        self.client = openai.OpenAI(
            base_url=settings["base_url"],
            api_key=api_key,
            timeout=120,
        )

    # ------------------------------------------------------------------
    # Retry automático + erros claros em português
    # ------------------------------------------------------------------
    _RETRYABLE = (openai.RateLimitError, openai.APIConnectionError,
                  openai.APITimeoutError, openai.InternalServerError)
    _MAX_RETRIES = 3

    def _with_retry(self, fn):
        """Executa fn() com retry exponencial (1s/2s/4s) para erros 429,\n        rede e indisponibilidade do provedor (Groq/DeepSeek/OpenAI)."""
        delay = 1
        for attempt in range(1, self._MAX_RETRIES + 1):
            try:
                return fn()
            except self._RETRYABLE as e:
                if attempt == self._MAX_RETRIES:
                    provider = self.cfg.get("llm_provider", "?")
                    if isinstance(e, openai.APIStatusError) and e.request:
                        e.__class__ = openai.APIError  # troca a classe mantendo os atributos
                    raise openai.APIError(
                        message=(f"O provedor '{provider}' está indisponível ou com "
                                 f"limite de requisições atingido (Rate Limit) após "
                                 f"{self._MAX_RETRIES} tentativas. Erro: {e}. "
                                 f"Aguarde alguns minutos e tente de novo — ou troque "
                                 f"de provedor (python main.py setup)."),
                        request=getattr(e, "request", None),
                        body=getattr(e, "body", None))
                import time as _time
                _time.sleep(delay)
                delay *= 2
        return fn()

    def _friendly_error(self, exc):
        """Converte exceções da API em mensagens claras em português."""
        if isinstance(exc, openai.AuthenticationError):
            return ("Chave de API inválida ou ausente. Verifique a chave "
                    "configurada em stark_config.json ou no arquivo .env "
                    "(ex.: deepseek_api_key).")
        if isinstance(exc, openai.BadRequestError):
            return ("O provedor recusou a requisição (erro 400). Possíveis "
                    "causas: contexto estourado (tarefa muito longa — a "
                    "janela de contexto foi automaticamente reduzida) ou "
                    f"modelo/model '{self.model}' indisponível no provedor.")
        if isinstance(exc, openai.NotFoundError):
            return (f"Modelo '{self.model}' não encontrado no provedor. "
                    "Verifique o nome do modelo em stark_config.json.")
        return str(exc)

    def chat(self, system_prompt: str, messages: list[dict],
             temperature: float = 0.2, max_tokens: int = 16000) -> str:
        """
        O contador de tokens é atualizado automaticamente a cada chamada:
        - Se o provedor retornar `usage` (prompt/completion/total_tokens), usa o valor real.
        - Se não retornar (alguns provedores não expõem), estima por tamanho da
          resposta (≈ 1 token a cada 4 caracteres, estimativa padrão da indústria).
        Consulte self.last_usage e self.token_total após cada chamada.
        max_tokens alto por padrão: modelos com raciocínio (GPT-5, Claude,
        Gemini) consomem tokens de raciocínio ANTES da resposta final.
        Um valor baixo causa resposta vazia (content=null, finish=length).
        Envia a conversa completa ao modelo.
        `messages` = lista de dicts {"role": "user"|"assistant", "content": "..."}
        """
        full = [{"role": "system", "content": system_prompt}] + messages
        if not self.configured:
            provider = self.cfg.get("llm_provider", "deepseek")
            raise RuntimeError(
                f"Provedor '{provider}' ainda não configurado. "
                f"Execute 'python main.py setup' para escolher o provedor e "
                f"informar a chave da API — depois o STARK estará pronto para "
                f"qualquer tarefa. Qualquer API OpenAI-compatível funciona: "
                f"DeepSeek, OpenAI, Groq, Gemini, OpenRouter ou uma URL custom.")
        try:
            response = self._with_retry(
                lambda: self.client.chat.completions.create(
                    model=self.model,
                    messages=full,
                    temperature=temperature,
                    max_tokens=max_tokens,
                ))
            # Alguns proxies/gateways (ex.: com créditos esgotados) retornam
            # HTTP 200 com {"error": "..."} no corpo em vez de choices.
            err_body = getattr(response, "error", None)
            if err_body is not None:
                detail = (err_body if isinstance(err_body, str) else
                          str(err_body)[:200])
                raise RuntimeError(
                    f"O provedor recusou a requisição: {detail}. "
                    f"Verifique a chave e o saldo/créditos da conta em "
                    f"'{get_api_settings(self.cfg)['base_url']}'.")
            if getattr(response, "choices", None) is None:
                # Provedor retornou resposta sem escolhas (content=null) —
                # erro amigável em vez de TypeError em cascata. Causas comuns:
                # provedor em manutenção, modelo não suportado ou requisição
                # malformada (ex.: temperatura/max_tokens fora do esperado).
                raise RuntimeError(
                    f"O provedor retornou uma resposta vazia (sem escolhas). "
                    f"Modelo '{self.model}' pode não ser suportado por este "
                    f"provedor ou ele está em manutenção. Verifique o "
                    f"stark_config.json ou troque o provedor "
                    f"(python main.py setup).")
            content = response.choices[0].message.content or ""
            self._count_tokens(response, full, content)
            return content
        except openai.APIConnectionError as e:
            provider = self.cfg.get("llm_provider")
            base = get_api_settings(self.cfg)["base_url"]
            raise ConnectionError(
                f"Falha ao conectar ao provedor '{provider}' em {base}. "
                f"Verifique a chave API, a URL e a conexão com a internet. "
                f"Modelo configurado: {self.model}. "
                "Dica: você pode trocar para qualquer API editando o stark_config.json "
                "(ex.: llm_provider=\"custom\", custom_base_url, custom_api_key, custom_model)."
            ) from e
        except openai.APIError as e:
            # Retry esgotado ou erro não-retryable — mensagem amigável em PT
            raise RuntimeError(self._friendly_error(e)) from e

    def chat_stream(self, system_prompt: str, messages: list[dict],
                    temperature: float = 0.2, max_tokens: int = 16000):
        """Gera a resposta em STREAMING — retorna um iterador de pedaços de texto.

        Uso: ``for chunk in llm.chat_stream(...): processar(chunk)``
        Ideal para a interface visual (texto aparece em tempo real) e para o
        WebSocket da API web. O contador de tokens continua funcionando ao final.
        """
        full = [{"role": "system", "content": system_prompt}] + messages
        accumulated = []
        usage = None
        try:
            stream = self._with_retry(
                lambda: self.client.chat.completions.create(
                    model=self.model,
                    messages=full,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=True,
                ))
            stream = iter(stream)
            first = next(stream)
            if isinstance(first, dict) and "error" in first:
                # Provedor não suporta streaming (ex.: erro literal "Streaming
                # is not supported") — volta ao chat normal como fallback
                content = self.chat(system_prompt, messages, temperature,
                                    max_tokens)
                if content:
                    yield content
                return
            if getattr(first, "choices", None) is None:
                raise RuntimeError("Stream inválido")
            delta = (first.choices[0].delta.content if first.choices else None)
            if delta:
                accumulated.append(delta)
                yield delta
            for chunk in stream:
                if getattr(chunk, "usage", None):
                    usage = chunk.usage
                delta = (chunk.choices[0].delta.content
                         if chunk.choices else None)
                if delta:
                    accumulated.append(delta)
                    yield delta
        except openai.APIConnectionError:
            raise ConnectionError(
                f"Falha ao conectar ao provedor '{self.cfg.get('llm_provider')}'. "
                f"Verifique a chave API, a URL e a conexão. Modelo: {self.model}.")
        except Exception:
            # Qualquer falha no stream -> fallback para o chat normal
            content = self.chat(system_prompt, messages, temperature, max_tokens)
            if content:
                yield content
            return
        self._count_tokens(
            type("Resp", (), {"usage": usage})(),
            full, "".join(accumulated),
        )

    def _count_tokens(self, response, full: list[dict], content: str):
        usage = getattr(response, "usage", None)
        if usage and getattr(usage, "total_tokens", None):
            self.prompt_tokens += getattr(usage, "prompt_tokens", 0)
            self.completion_tokens += getattr(usage, "completion_tokens", 0)
            self.token_total += usage.total_tokens
            self.estimated = False
            self.last_usage = {"prompt": getattr(usage, "prompt_tokens", 0),
                               "completion": getattr(usage, "completion_tokens", 0),
                               "total": usage.total_tokens}
        else:
            # Estimativa: input ≈ chars/4, output ≈ chars/4 (regra da indústria)
            inp = sum(len(m.get("content") or "") for m in full)
            out = len(content)
            pt, ct = inp // 4, out // 4
            self.prompt_tokens += pt
            self.completion_tokens += ct
            self.token_total += pt + ct
            self.estimated = True
            self.last_usage = {"prompt": pt, "completion": ct, "total": pt + ct,
                               "note": "estimado (provedor não retornou uso)"}

    @property
    def token_report(self) -> str:
        e = " (estimado)" if self.estimated else ""
        return (f"Input: {self.prompt_tokens:,} | Output: {self.completion_tokens:,} | "
                f"Total: {self.token_total:,} tokens{e}")

    def health_check(self) -> bool:
        """Testa se o provedor de IA está acessível."""
        try:
            models = self.client.models.list()
            return bool(list(models.data))
        except Exception:
            return False
