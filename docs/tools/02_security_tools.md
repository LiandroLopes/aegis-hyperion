# Tool Specification: Security Tools (Cryptography, Hashing, and SAST)

- **Python Module:** `tools.security_tools`

## Available Tools

### `hash_file(file_path: str) -> Dict[str, Any]`
- **Purpose:** Calculates deterministic SHA-256 and MD5 cryptographic hashes for file integrity and chain of custody.
- **Parameters:**
- `file_path`: Path to target file.
- **Return Value:** Dictionary with `ok` (bool), `path` (str), `size_bytes` (int), `sha256` (str), `md5` (str).
- **Security Mechanisms:** Buffered 64 KB block streaming preventing memory exhaustion on large files.
- **Required Permissions:** Read permission.
- **Risks and Mitigations:** None. Cryptographic hashing operation.

---
### `encrypt_data_aes(data: str, key_str: str) -> Dict[str, Any]`
- **Purpose:** Encrypts plaintext using native AES-256-CBC with SHA-256 key derivation and random IV.
- **Parameters:**
- `data`: Plaintext string.
- `key_str`: Passphrase for key derivation.
- **Return Value:** Dictionary with `ok` (bool) and `encrypted_payload` (Base64 string with concatenated IV).
- **Security Mechanisms:** PKCS7 padding and cryptographically secure random IV (`os.urandom`).
- **Required Permissions:** None.
- **Risks and Mitigations:** Loss of passphrase prevents data recovery.

---
### `decrypt_data_aes(encrypted_payload: str, key_str: str) -> Dict[str, Any]`
- **Purpose:** Decrypts Base64 payload previously encrypted with AES-256-CBC.
- **Parameters:**
- `encrypted_payload`: Base64 ciphertext string.
- `key_str`: Passphrase used for encryption.
- **Return Value:** Dictionary with `ok` (bool) and `decrypted_text` (str).
- **Security Mechanisms:** Padding verification and exception handling for invalid keys.
- **Required Permissions:** None.
- **Risks and Mitigations:** None.

---
### `audit_code_security(code_snippet: str) -> Dict[str, Any]`
- **Purpose:** Performs static application security testing (SAST) on Python code via AST parsing.
- **Parameters:**
- `code_snippet`: Python code string.
- **Return Value:** Dictionary with `ok` (bool), `ast_validation` (str), `vulnerabilities_found` (list).
- **Security Mechanisms:** Identifies unsafe patterns including `pickle.loads`, subprocess with `shell=True`, and hardcoded credentials.
- **Required Permissions:** None.
- **Risks and Mitigations:** None. Static syntax tree analysis.

---

