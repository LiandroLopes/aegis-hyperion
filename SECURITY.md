# Security Policy — A.E.G.I.S. Hyperion

## Security Model Overview
A.E.G.I.S. Hyperion implements a capability-based security model designed to control autonomous agent execution across Linux, Windows, and macOS platforms.

### Implemented Security Controls:
1. **Abstract Syntax Tree (AST) Inspection**:
   - Python code generated or processed by agents is statically parsed via the `ast` module to detect unsafe patterns (e.g., `pickle.loads`, unescaped subprocess executions).
2. **Command Validation & Shell Sanitization**:
   - High-risk shell commands (e.g., recursive deletion of root paths, drive formatting) are blocked by `SecurityController.validate_command`.
   - Command outputs are sanitized to mask detected API keys, passwords, and tokens.
3. **Human-in-the-Loop (HITL) Controls**:
   - Critical operations (such as infrastructure modifications or destructive file writes) require explicit user approval when `hitl_enabled: true`.
4. **Path Traversal Protection**:
   - File path resolution (`is_path_safe`) validates that file operations remain within the designated workspace boundary.
   - Automatic deterministic backups (`.bak_<timestamp>`) are created before overwriting existing files via `write_file`.
5. **Symmetric Cryptography & Chain of Custody**:
   - Native AES-256-CBC encryption using PKCS7 padding and cryptographically secure initialization vectors (`os.urandom`).
   - Deterministic SHA-256 and MD5 hashing in 64 KB streaming blocks.
6. **Read-Only Digital Forensics**:
   - SQLite database connections in `forensic_tools` are opened strictly with the `mode=ro` URI parameter to prevent evidentiary modification.

## Reporting Vulnerabilities
To report a security vulnerability, please open a private Security Advisory on GitHub or contact the maintainers.
