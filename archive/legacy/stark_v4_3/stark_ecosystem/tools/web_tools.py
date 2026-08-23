"""
Ferramentas de navegação web completa do STARK Ecosystem.

Permite aos agentes navegar como um humano: abrir sites, clicar em botões,
preencher formulários, fazer login, extrair textos/links/imagens, tirar
screenshots e executar JavaScript — tudo via Playwright (navegador real).

Uso legítimo: sites próprios, portais autorizados, pesquisa e automação.
Nunca usar credenciais de terceiros sem autorização.

Dependência: pip install playwright && python -m playwright install chromium
"""

import json
import time
import platform
from urllib.parse import urlparse

BROWSERS = {}  # cache de instâncias por perfil ("isolated" / "user")

# Modo de navegação: "isolated" = navegador limpo (padrão), "user" = perfil real do usuário
_nav_mode = {"mode": "isolated"}


def set_nav_mode(mode: str) -> dict:
    """Alterna entre navegador isolado e o navegador real do usuário."""
    if mode.lower() in ("user", "real", "meu"):
        _nav_mode["mode"] = "user"
        # Fecha o navegador atual para recriar no novo modo
        web_close()
        return {"ok": True, "mode": "user",
                "message": "Modo real: os agentes usarão o perfil do seu Chrome com seus logins salvos. "
                           "Use apenas em sites próprios — suas sessões estarão acessíveis."}
    _nav_mode["mode"] = "isolated"
    web_close()
    return {"ok": True, "mode": "isolated",
            "message": "Modo isolado: navegador limpo e independente, sem seus dados."}


def chrome_is_running() -> bool:
    """Verifica se o Chrome do usuário já está aberto (singleton lock)."""
    try:
        import psutil
        for proc in psutil.process_iter(["name"]):
            try:
                if proc.info["name"] and proc.info["name"].lower() in (
                        "chrome.exe", "chromium.exe", "google chrome.exe"):
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
    except ImportError:
        pass  # sem psutil, ignora a checagem
    return False


def _get_browser():
    """Retorna (browser, pagina) — cria se necessário, respeitando o modo de navegação."""
    from playwright.sync_api import sync_playwright
    import os

    mode = _nav_mode.get("mode", "isolated")
    if mode == "user" and chrome_is_running():
        return None, None  # sinaliza: usuário precisa fechar o Chrome primeiro

    cache = BROWSERS.get(mode)
    if cache:
        try:
            if cache.get("page"):
                return cache["browser"], cache["page"]
        except Exception:
            pass

    pw = sync_playwright().start()
    headless = os.environ.get("STARK_HEADLESS", "1") == "1"
    args = ["--no-sandbox", "--disable-dev-shm-usage"] if platform.system() != "Windows" else []

    if mode == "user":
        # Perfil real do Chrome do usuário — logins, cookies e histórico preservados
        if platform.system() == "Windows":
            profile = os.path.join(os.environ.get("LOCALAPPDATA", ""),
                                   "Google", "Chrome", "User Data")
            args += [f"--user-data-dir={profile}", "--profile-directory=Default"]
        else:
            profile = os.path.expanduser("~/.config/google-chrome")
            args += [f"--user-data-dir={profile}", "--profile-directory=Default"]
        headless = False  # modo real exige janela visível

    browser = pw.chromium.launch(headless=headless, args=args)
    context = browser.new_context(
        viewport={"width": 1366, "height": 768},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    )
    page = context.new_page()
    page.set_default_timeout(30000)
    BROWSERS[mode] = {"browser": browser, "pw": pw, "page": page}
    return browser, page


def _url_ok(url: str) -> bool:
    """Bloqueia esquemas que não sejam http(s)."""
    return urlparse(url).scheme.lower() in ("http", "https")


def web_goto(url: str, wait_seconds: int = 3) -> dict:
    """Abre uma URL e retorna o título + texto inicial da página."""
    if not _url_ok(url):
        return {"ok": False, "error": "URL inválida (use http:// ou https://)"}
    if _nav_mode.get("mode") == "user":
        _, _ = _get_browser()
        if chrome_is_running():
            return {"ok": False, "error": "Seu Chrome está aberto e trava o perfil "
                                          "(SingletonLock). Feche o Chrome antes "
                                          "de usar o modo 'navegar com meu navegador' "
                                          "— ou digite 'navegar isolado' para usar o "
                                          "modo limpo sem fechar nada."}
    try:
        browser, page = _get_browser()
        if page is None:
            return {"ok": False, "error": "Perfil do Chrome bloqueado. Feche o "
                                          "navegador do Windows antes do modo real."}
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(wait_seconds)
        return {
            "ok": True,
            "url": page.url,
            "title": page.title(),
            "text_preview": web_extract_text(url=None)["text"][:1500],
        }
    except Exception as exc:
        return {"ok": False, "error": f"Erro ao abrir {url}: {exc}"}


def web_extract_text(url: str = None, selector: str = None, max_chars: int = 4000) -> dict:
    """Extrai texto visível da página atual (ou de uma URL)."""
    if url and _url_ok(url):
        res = web_goto(url)
        if not res.get("ok"):
            return res
    try:
        _, page = _get_browser()
        if selector:
            raw = page.text_content(selector) or ""
        else:
            raw = page.inner_text("body") or ""
        text = " ".join(raw.split())
        return {"ok": True, "text": text[:max_chars],
                "truncated": len(text) > max_chars}
    except Exception as exc:
        return {"ok": False, "error": f"Erro ao extrair texto: {exc}"}


def web_extract_links(url: str = None, max_links: int = 50) -> dict:
    """Extrai links da página atual (ou de uma URL) com textos."""
    if url and _url_ok(url):
        res = web_goto(url)
        if not res.get("ok"):
            return res
    try:
        _, page = _get_browser()
        links = page.eval_on_selector_all(
            "a[href]",
            """els => els.map(e => ({text: (e.innerText||'').trim(), href: e.href}))
                       .filter(l => l.href.startsWith('http'))"""
        )
        seen, out = set(), []
        for l in links:
            if l["href"] not in seen:
                seen.add(l["href"])
                out.append(l)
            if len(out) >= max_links:
                break
        return {"ok": True, "links": out}
    except Exception as exc:
        return {"ok": False, "error": f"Erro ao extrair links: {exc}"}


def web_click(selector: str, url: str = None, wait_seconds: int = 2) -> dict:
    """Clica em um elemento (botão, link, checkbox...)."""
    if url and _url_ok(url):
        res = web_goto(url)
        if not res.get("ok"):
            return res
    try:
        _, page = _get_browser()
        page.click(selector)
        time.sleep(wait_seconds)
        return {"ok": True, "clicked": selector,
                "new_url": page.url, "new_title": page.title()}
    except Exception as exc:
        return {"ok": False, "error": f"Erro ao clicar em '{selector}': {exc}"}


def web_fill(selector: str, value: str, url: str = None, wait_seconds: int = 2) -> dict:
    """Preenche um campo de texto."""
    if url and _url_ok(url):
        res = web_goto(url)
        if not res.get("ok"):
            return res
    try:
        _, page = _get_browser()
        page.fill(selector, value)
        time.sleep(wait_seconds)
        return {"ok": True, "filled": selector, "value": value}
    except Exception as exc:
        return {"ok": False, "error": f"Erro ao preencher '{selector}': {exc}"}


def web_press_enter(selector: str, wait_seconds: int = 2) -> dict:
    """Pressiona Enter em um campo (ex.: enviar formulário de busca)."""
    try:
        _, page = _get_browser()
        if selector:
            page.focus(selector)
        page.keyboard.press("Enter")
        time.sleep(wait_seconds)
        return {"ok": True, "new_url": page.url}
    except Exception as exc:
        return {"ok": False, "error": f"Erro ao pressionar Enter: {exc}"}


def web_screenshot(path: str = "screenshot.png", url: str = None,
                   selector: str = None) -> dict:
    """Tira screenshot da página (ou de um elemento) e salva."""
    if url and _url_ok(url):
        res = web_goto(url)
        if not res.get("ok"):
            return res
    try:
        _, page = _get_browser()
        target = page.locator(selector) if selector else page
        target.screenshot(path=path)
        return {"ok": True, "saved": path}
    except Exception as exc:
        return {"ok": False, "error": f"Erro no screenshot: {exc}"}


def web_js(code: str, url: str = None) -> dict:
    """Executa JavaScript na página e retorna o resultado."""
    if url and _url_ok(url):
        res = web_goto(url)
        if not res.get("ok"):
            return res
    try:
        _, page = _get_browser()
        result = page.evaluate(code)
        return {"ok": True, "result": result}
    except Exception as exc:
        return {"ok": False, "error": f"Erro no JavaScript: {exc}"}


def web_scroll(direction: str = "down") -> dict:
    """Rola a página (up/down) um viewport."""
    try:
        _, page = _get_browser()
        code = "window.scrollBy(0, window.innerHeight" + (")" if direction.lower() == "down" else "*-1)")
        page.evaluate(code)
        time.sleep(1)
        return {"ok": True, "scrolled": direction, "url": page.url}
    except Exception as exc:
        return {"ok": False, "error": f"Erro ao rolar: {exc}"}


def web_new_tab(url: str) -> dict:
    """Abre nova aba (contexto) em uma URL."""
    if not _url_ok(url):
        return {"ok": False, "error": "URL inválida"}
    try:
        pw, browser = _BROWSERS["pw"], _BROWSERS["browser"]
        context = browser.new_context()
        page = context.new_page()
        page.set_default_timeout(30000)
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(2)
        _BROWSERS["page"] = page
        _BROWSERS["tab"] = page
        return {"ok": True, "url": page.url, "title": page.title()}
    except Exception as exc:
        return {"ok": False, "error": f"Erro ao abrir nova aba: {exc}"}


def web_close() -> dict:
    """Fecha o navegador e libera recursos."""
    try:
        closed = 0
        for mode, cache in list(BROWSERS.items()):
            if cache.get("browser"):
                try:
                    cache["browser"].close()
                except Exception:
                    pass
            if cache.get("pw"):
                try:
                    cache["pw"].stop()
                except Exception:
                    pass
            closed += 1
        BROWSERS.clear()
        return {"ok": True, "message": f"Navegadores fechados ({closed} sessão(ões))."}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def web_status() -> dict:
    """Estado atual da sessão web."""
    try:
        mode = _nav_mode.get("mode", "isolated")
        cache = BROWSERS.get(mode)
        if cache and cache.get("page"):
            page = cache["page"]
            return {"ok": True, "available": True, "mode": mode,
                    "url": page.url, "title": page.title()}
        return {"ok": True, "available": False, "mode": mode,
                "message": "Navegador não está aberto. Use web_goto para iniciar."}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


TOOLS = {
    "web_goto": {
        "description": "Abre uma URL no navegador e retorna título + preview do texto.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL completa com http:// ou https://"},
                "wait_seconds": {"type": "integer", "description": "Segundos de espera após carregar", "default": 3},
            },
            "required": ["url"],
        },
        "execute": web_goto,
    },
    "web_extract_text": {
        "description": "Extrai o texto visível da página atual ou de uma URL.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL opcional para navegar antes"},
                "selector": {"type": "string", "description": "Seletor CSS opcional (ex.: article, .conteudo)"},
                "max_chars": {"type": "integer", "description": "Máximo de caracteres", "default": 4000},
            },
            "required": [],
        },
        "execute": web_extract_text,
    },
    "web_extract_links": {
        "description": "Extrai todos os links da página com seus textos.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL opcional para navegar antes"},
                "max_links": {"type": "integer", "description": "Máximo de links", "default": 50},
            },
            "required": [],
        },
        "execute": web_extract_links,
    },
    "web_click": {
        "description": "Clica em um elemento da página (botão, link, menu).",
        "parameters": {
            "type": "object",
            "properties": {
                "selector": {"type": "string", "description": "Seletor CSS ou texto (ex.: 'button:has-text(\"Entrar\")', '#btn-salvar')"},
                "url": {"type": "string", "description": "URL opcional para navegar antes"},
                "wait_seconds": {"type": "integer", "description": "Espera após o clique", "default": 2},
            },
            "required": ["selector"],
        },
        "execute": web_click,
    },
    "web_fill": {
        "description": "Preenche um campo de texto (login, busca, formulário).",
        "parameters": {
            "type": "object",
            "properties": {
                "selector": {"type": "string", "description": "Seletor CSS do campo (ex.: 'input[name=\"email\"]', '#senha')"},
                "value": {"type": "string", "description": "Texto a preencher"},
                "url": {"type": "string", "description": "URL opcional para navegar antes"},
                "wait_seconds": {"type": "integer", "description": "Espera após preencher", "default": 2},
            },
            "required": ["selector", "value"],
        },
        "execute": web_fill,
    },
    "web_press_enter": {
        "description": "Pressiona Enter no campo em foco (enviar busca/formulário).",
        "parameters": {
            "type": "object",
            "properties": {
                "selector": {"type": "string", "description": "Seletor do campo (opcional — foca antes de pressionar)"},
            },
            "required": [],
        },
        "execute": web_press_enter,
    },
    "web_screenshot": {
        "description": "Tira screenshot da página (ou de um elemento) e salva em arquivo.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Caminho do arquivo para salvar (ex.: tela.png)", "default": "screenshot.png"},
                "url": {"type": "string", "description": "URL opcional para navegar antes"},
                "selector": {"type": "string", "description": "Seletor do elemento para screenshot parcial (opcional)"},
            },
            "required": [],
        },
        "execute": web_screenshot,
    },
    "web_js": {
        "description": "Executa JavaScript na página e retorna o resultado.",
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Código JavaScript (ex.: document.title)"},
                "url": {"type": "string", "description": "URL opcional para navegar antes"},
            },
            "required": ["code"],
        },
        "execute": web_js,
    },
    "web_scroll": {
        "description": "Rola a página para cima ou para baixo.",
        "parameters": {
            "type": "object",
            "properties": {
                "direction": {"type": "string", "description": "'up' ou 'down'", "default": "down"},
            },
            "required": [],
        },
        "execute": web_scroll,
    },
    "web_new_tab": {
        "description": "Abre nova aba em uma URL (navegação paralela).",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL completa"},
            },
            "required": ["url"],
        },
        "execute": web_new_tab,
    },
    "web_close": {
        "description": "Fecha o navegador e libera a memória.",
        "parameters": {"type": "object", "properties": {}, "required": []},
        "execute": web_close,
    },
    "web_set_mode": {
        "description": "Troca o modo de navegação: 'user' usa o navegador real do usuário (logins salvos) e 'isolated' usa navegador limpo.",
        "parameters": {
            "type": "object",
            "properties": {
                "mode": {"type": "string", "description": "'user' (navegador real com logins) ou 'isolated' (navegador limpo)"},
            },
            "required": ["mode"],
        },
        "execute": set_nav_mode,
    },
    "web_status": {
        "description": "Mostra a URL e título atuais da página aberta.",
        "parameters": {"type": "object", "properties": {}, "required": []},
        "execute": web_status,
    },
}
