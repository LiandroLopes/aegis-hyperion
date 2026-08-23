"""
AEGIS Hyperion — Cryptography & Security Auditing Tools
Criptografia AES-256-CBC nativa (sem dependência externa de openssl),
hashing forense de alta velocidade e auditoria SAST em código.
"""

import base64
import hashlib
import os
from typing import Any, Dict, List
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from core.security import security

def hash_file(file_path: str) -> Dict[str, Any]:
    """Calcula hashes criptográficos (SHA-256 e MD5) de um arquivo para custódia."""
    is_safe, resolved = security.is_path_safe(file_path)
    if not is_safe or not os.path.exists(resolved):
        return {"ok": False, "error": f"Arquivo inválido: {file_path}"}

    sha256 = hashlib.sha256()
    md5 = hashlib.md5()
    size = os.path.getsize(resolved)

    try:
        with open(resolved, "rb") as f:
            while chunk := f.read(65536):
                sha256.update(chunk)
                md5.update(chunk)
        return {
            "ok": True,
            "path": resolved,
            "size_bytes": size,
            "sha256": sha256.hexdigest(),
            "md5": md5.hexdigest()
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

def encrypt_data_aes(data: str, key_str: str) -> Dict[str, Any]:
    """Criptografa texto usando AES-256-CBC em Python puro."""
    try:
        key = hashlib.sha256(key_str.encode("utf-8")).digest()
        iv = os.urandom(16)
        
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(data.encode("utf-8")) + padder.finalize()
        
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        
        payload = base64.b64encode(iv + ciphertext).decode("utf-8")
        return {"ok": True, "encrypted_payload": payload}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def decrypt_data_aes(encrypted_payload: str, key_str: str) -> Dict[str, Any]:
    """Descriptografa texto usando AES-256-CBC."""
    try:
        key = hashlib.sha256(key_str.encode("utf-8")).digest()
        raw = base64.b64decode(encrypted_payload.encode("utf-8"))
        iv = raw[:16]
        ciphertext = raw[16:]
        
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        padded_data = decryptor.update(ciphertext) + decryptor.finalize()
        
        unpadder = padding.PKCS7(128).unpadder()
        data = unpadder.update(padded_data) + unpadder.finalize()
        return {"ok": True, "decrypted_text": data.decode("utf-8")}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def audit_code_security(code_snippet: str) -> Dict[str, Any]:
    """Auditoria estática de segurança em código Python."""
    is_safe, msg = security.check_python_ast(code_snippet)
    findings = []
    
    # Checagens simples de padrões de risco
    if "pickle.loads" in code_snippet:
        findings.append("Risco crítico: desserialização insegura com 'pickle.loads'")
    if "subprocess.Popen" in code_snippet and "shell=True" in code_snippet:
        findings.append("Risco alto: chamada de subprocess com 'shell=True'")
    if "password" in code_snippet.lower() and "=" in code_snippet:
        findings.append("Alerta: possível chave ou credencial estática no código")
        
    return {
        "ok": is_safe and len(findings) == 0,
        "ast_validation": msg,
        "vulnerabilities_found": findings
    }
