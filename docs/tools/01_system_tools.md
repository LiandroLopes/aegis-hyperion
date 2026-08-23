# Tool Specification: System Tools (OS and File Operations)

- **Python Module:** `tools.system_tools`

## Available Tools

### `run_command(command: str, timeout: int = 60, cwd: Optional[str] = None) -> Dict[str, Any]`
- **Purpose:** Executes shell commands with configurable timeout, command validation, and output sanitization.
- **Parameters:**
- `command`: Shell command string.
- `timeout`: Maximum execution time in seconds (default: 60).
- `cwd`: Optional working directory.
- **Return Value:** Dictionary with `ok` (bool), `stdout` (str), `stderr` (str), `exit_code` (int).
- **Security Mechanisms:** Pre-execution command validation via `SecurityController.validate_command` blocking destructive commands. Automatic token/credential masking on output.
- **Required Permissions:** Standard OS user permissions.
- **Risks and Mitigations:** Subprocess execution side effects. Mitigated by command filtering and HITL controls.

---
### `write_file(file_path: str, content: str, create_backup: bool = True) -> Dict[str, Any]`
- **Purpose:** Writes file content to disk atomically, creating an automatic backup (`.bak_<timestamp>`) if the file exists.
- **Parameters:**
- `file_path`: Target file path.
- `content`: String content to write.
- `create_backup`: Creates timestamped backup prior to overwrite.
- **Return Value:** Dictionary with `ok` (bool), `path` (str), `bytes_written` (int).
- **Security Mechanisms:** Path safety validation via `is_path_safe` restricting operations to the workspace boundary.
- **Required Permissions:** Write permission in target directory.
- **Risks and Mitigations:** File overwrite. Mitigated by automatic deterministic backups.

---
### `read_file(file_path: str, max_lines: int = 1000) -> Dict[str, Any]`
- **Purpose:** Reads text file content with line limit protection to preserve LLM context.
- **Parameters:**
- `file_path`: Target file path.
- `max_lines`: Maximum lines to read.
- **Return Value:** Dictionary with `ok` (bool), `path` (str), `content` (str), `lines_read` (int).
- **Security Mechanisms:** Path traversal check via `is_path_safe`.
- **Required Permissions:** Read permission on target file.
- **Risks and Mitigations:** Reading unauthorized files. Mitigated by workspace scope enforcement.

---
### `list_files(directory: str = '.', recursive: bool = False) -> Dict[str, Any]`
- **Purpose:** Lists directory entries with file size and type metadata.
- **Parameters:**
- `directory`: Directory path.
- `recursive`: Whether to scan subdirectories.
- **Return Value:** Dictionary with `ok` (bool), `directory` (str), `items` (list), `count` (int).
- **Security Mechanisms:** Path validation via `is_path_safe`.
- **Required Permissions:** Directory listing permission.
- **Risks and Mitigations:** Low risk read-only directory scan.

---
### `get_system_telemetry() -> Dict[str, Any]`
- **Purpose:** Collects real-time CPU, RAM, and platform metrics.
- **Parameters:**
None.
- **Return Value:** Dictionary with `platform`, `platform_release`, `cpu_percent`, `ram_total_gb`, `ram_used_percent`.
- **Security Mechanisms:** Uses `psutil` or platform standard libraries without elevated privileges.
- **Required Permissions:** Standard OS telemetry access.
- **Risks and Mitigations:** None. Read-only diagnostic telemetry.

---

