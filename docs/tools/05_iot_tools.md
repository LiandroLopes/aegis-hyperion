# Tool Specification: IoT Tools (Home Assistant and Mobile Notifications)

- **Python Module:** `tools.iot_tools`

## Available Tools

### `ha_toggle(entity_id: str) -> Dict[str, Any]`
- **Purpose:** Toggles device states in Home Assistant.
- **Parameters:**
- `entity_id`: Entity identifier (e.g. `light.office`, `switch.plug`).
- **Return Value:** Dictionary with `ok` (bool), `status_code` (int), `entity` (str).
- **Security Mechanisms:** Authenticated via Long-Lived Access Bearer tokens configured in `.env`.
- **Required Permissions:** Access to local/remote Home Assistant API.
- **Risks and Mitigations:** Changes state of physical IoT hardware.

---
### `notify_telegram(message: str) -> Dict[str, Any]`
- **Purpose:** Sends notification alerts to mobile devices via Telegram Bot API.
- **Parameters:**
- `message`: Text message string.
- **Return Value:** Dictionary with `ok` (bool), `status_code` (int).
- **Security Mechanisms:** HTTPS communication with Telegram API using token authentication.
- **Required Permissions:** Outbound network access.
- **Risks and Mitigations:** None.

---
### `notify_adb(message: str) -> Dict[str, Any]`
- **Purpose:** Displays toast notification on local Android device via USB/ADB debugging.
- **Parameters:**
- `message`: Notification text string.
- **Return Value:** Dictionary with `ok` (bool), `stdout` (str), `stderr` (str).
- **Security Mechanisms:** Input escaping on subprocess invocation.
- **Required Permissions:** Local ADB binary and authorized Android device.
- **Risks and Mitigations:** None.

---

