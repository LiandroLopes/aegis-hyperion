"""
AEGIS Hyperion — Advanced Web Intelligence & Navigation Engine
Navegação autônoma avançada via Playwright (isolada e perfil real do Chrome) + requests.
"""

import os
import platform
import re
from typing import Any, Dict, Optional
import requests
from bs4 import BeautifulSoup

def fetch_web_page(url: str, timeout: int = 15) -> Dict[str, Any]:
    """Extração rápida de texto limpo via HTTP."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        resp = requests.get(url, headers=headers, timeout=timeout)
        if resp.status_code != 200:
            return {"ok": False, "status_code": resp.status_code, "error": f"HTTP {resp.status_code}"}

        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "iframe"]):
            tag.decompose()

        text = soup.get_text(separator="\n")
        cleaned_lines = [line.strip() for line in text.splitlines() if line.strip()]
        content = "\n".join(cleaned_lines[:300])

        return {
            "ok": True,
            "url": url,
            "title": soup.title.string.strip() if soup.title else "",
            "content_preview": content[:6000]
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

def navigate_browser(url: str, headless: bool = True, wait_seconds: int = 3) -> Dict[str, Any]:
    """Navega em uma página usando Playwright com renderização JavaScript completa."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            args = ["--no-sandbox", "--disable-dev-shm-usage"] if platform.system() != "Windows" else []
            browser = p.chromium.launch(headless=headless, args=args)
            page = browser.new_page()
            page.goto(url, timeout=30000)
            page.wait_for_timeout(wait_seconds * 1000)
            
            title = page.title()
            text_content = page.inner_text("body")
            browser.close()

            lines = [l.strip() for l in text_content.splitlines() if l.strip()]
            return {
                "ok": True,
                "url": url,
                "title": title,
                "content_preview": "\n".join(lines[:300])[:6000]
            }
    except Exception as e:
        return {"ok": False, "error": f"Falha na navegação Playwright: {e}"}
