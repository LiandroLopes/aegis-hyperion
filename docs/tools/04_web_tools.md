# Tool Specification: Web Tools (HTTP Extraction and Browser Navigation)

- **Python Module:** `tools.web_tools`

## Available Tools

### `fetch_web_page(url: str, timeout: int = 15) -> Dict[str, Any]`
- **Purpose:** Extracts sanitized text from web pages via HTTP requests and BeautifulSoup.
- **Parameters:**
- `url`: HTTP/HTTPS URL.
- `timeout`: Request timeout in seconds.
- **Return Value:** Dictionary with `ok` (bool), `url` (str), `title` (str), `content_preview` (str).
- **Security Mechanisms:** Automatic stripping of `<script>`, `<style>`, `<iframe>`, and navigation tags.
- **Required Permissions:** Outbound HTTP network access.
- **Risks and Mitigations:** Network requests to external hosts. Scripts are not executed.

---
### `navigate_browser(url: str, headless: bool = True, wait_seconds: int = 3) -> Dict[str, Any]`
- **Purpose:** Renders full JavaScript web pages using Playwright Chromium headless in an isolated process.
- **Parameters:**
- `url`: Target web address.
- `headless`: Run without visual display.
- `wait_seconds`: Render wait time.
- **Return Value:** Dictionary with `ok` (bool), `title` (str), `content_preview` (str).
- **Security Mechanisms:** Launches with sandbox isolation and immediate process termination upon completion.
- **Required Permissions:** Network access and browser binary execution.
- **Risks and Mitigations:** Resource consumption. Mitigated by strict execution timeouts.

---

