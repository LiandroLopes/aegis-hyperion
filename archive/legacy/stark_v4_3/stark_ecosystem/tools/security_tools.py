"""
Ferramentas de SEGURANÇA E PERÍCIA DIGITAL — uso LEGÍTIMO apenas.

ALCANCE PERMITIDO (por lei e por política do sistema):
- Dispositivos, redes e contas DE PROPRIEDADE DO USUÁRIO.
- Alvos com AUTORIZAÇÃO EXPRESSA E POR ESCRITO do proprietário.
- Análise de evidências e arquivos que o usuário possuir legalmente.
- Testes de vulnerabilidade contra sistemas próprios ou contratados.

PROIBIDO:
- Acessar, escanear agressivamente ou testar sistemas de terceiros
  sem autorização (crime no Brasil: art. 154-A do Código Penal,
  Lei Carolina Dieckmann / Lei 12.737/2012, e Lei 14.155/2021).
- Interceptar comunicações alheias (art. 10 da Lei 9.296/1996).

Antes de qualquer varredura externa, o SysOrchestrator exige confirmação
de autorização do alvo (autorization_ok=True).
"""

import hashlib
import os
import subprocess

from tools.system_tools import run_command_with_cwd


# ============================================================================
# VARREDURA DE REDE (Nmap) — apenas redes próprias/autorizadas
# ============================================================================

def network_scan(target: str, authorization_ok: bool = False,
                 profile: str = "standard") -> dict:
    """
    Varre um alvo com Nmap.
    profiles: "ping" (descoberta), "standard" (portas comuns),
              "detailed" (serviços e versões), "vuln" (scripts de CVE comuns)
    authorization_ok DEVE ser True — confirma que o alvo é seu ou autorizado.
    """
    if not authorization_ok:
        return {"ok": False, "error": "AUTORIZAÇÃO OBRIGATÓRIA: confirme que o alvo "
                                      "é seu ou que você tem autorização expressa do proprietário "
                                      "(authorization_ok=True). Sem isso, varreduras são bloqueadas."}

    profiles_map = {
        "ping": f"-sn {target}",
        "standard": f"-sV -T4 {target}",
        "detailed": f"-sV -sC -T4 {target}",
        "vuln": f"--script vuln,cve -T4 {target}",
    }
    args = profiles_map.get(profile, profiles_map["standard"])
    r = subprocess.run(
        ["nmap", *args.split()], capture_output=True, text=True, timeout=600,
    )
    return {
        "ok": r.returncode == 0,
        "target": target,
        "profile": profile,
        "output": r.stdout[-5000:],
        "error": r.stderr[:500] if r.returncode != 0 else None,
    }


# ============================================================================
# ANÁLISE DE VULNERABILIDADES WEB (OWASP ZAP)
# ============================================================================

def zap_quick_scan(url: str, authorization_ok: bool = False) -> dict:
    """
    Varredura rápida de vulnerabilidades web com OWASP ZAP.
    Só funciona contra aplicações do próprio usuário ou autorizadas.
    Requer OWASP ZAP instalado e rodando em localhost:8090 (zap.sh -daemon).
    """
    if not authorization_ok:
        return {"ok": False, "error": "Autorização do alvo é obrigatória (authorization_ok=True)."}
    try:
        import requests as http
        base = "http://localhost:8090/JSON"
        # Inicia varredura passiva + ativa
        spider = http.get(f"{base}/spider/action/scan/",
                          params={"url": url}, timeout=30).json()
        http.get(f"{base}/ascan/action/scan/",
                 params={"url": url}, timeout=30).json()
        import time
        time.sleep(15)  # aguarda início
        alerts = http.get(f"{base}/core/view/alerts/",
                          params={"baseurl": url}, timeout=30).json()
        return {"ok": True, "url": url, "alerts": alerts.get("alerts", [])[:50]}
    except Exception as e:
        return {"ok": False, "error": f"OWASP ZAP não acessível em localhost:8090: {e}. "
                                      "Instale e rode: zap.sh -daemon"}


# ============================================================================
# ANÁLISE DE INTEGRIDADE DE ARQUIVOS (evidências forenses)
# ============================================================================

def hash_file(path: str, algorithm: str = "sha256") -> dict:
    """Calcula o hash de um arquivo (evidência forense / verificação de integridade)."""
    if not os.path.exists(path):
        return {"ok": False, "error": "Arquivo não encontrado."}
    try:
        h = hashlib.new(algorithm)
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return {"ok": True, "path": path, "algorithm": algorithm, "hash": h.hexdigest()}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def hash_directory(path: str) -> dict:
    """Gera hash de todos os arquivos de uma pasta (mapeamento de evidências)."""
    results = []
    for root, _, files in os.walk(path):
        for f in files:
            fp = os.path.join(root, f)
            hr = hash_file(fp)
            if hr["ok"]:
                results.append({"file": fp, "hash": hr["hash"]})
    return {"ok": True, "count": len(results), "files": results[:500]}


# ============================================================================
# ANÁLISE DE METADADOS DE ARQUIVOS (EXIF)
# ============================================================================


# ============================================================================
# RECUPERAÇÃO / CARVING BÁSICO DE ARQUIVOS
# ============================================================================

def file_carve(source_path: str, dest_dir: str, signature: str = "png") -> dict:
    """
    File carving básico: procura assinaturas de arquivos em dados brutos
    (ex: recuperação de imagens de uma imagem de disco ou arquivo apagado).
    signatures suportadas: png, jpg, pdf
    """
    signatures = {
        "png": (b"\x89PNG\r\n\x1a\n", b"IEND\xaeB`\x82"),
        "jpg": (b"\xff\xd8\xff", b"\xff\xd9"),
        "pdf": (b"%PDF", b"%%EOF"),
    }
    if signature not in signatures:
        return {"ok": False, "error": "Assinatura não suportada. Use: png, jpg, pdf."}
    start_sig, end_sig = signatures[signature]

    try:
        os.makedirs(dest_dir, exist_ok=True)
        with open(source_path, "rb") as f:
            data = f.read()
        found = 0
        idx = 0
        while True:
            s = data.find(start_sig, idx)
            if s == -1:
                break
            e = data.find(end_sig, s + len(start_sig))
            if e == -1:
                e = min(s + 10 * 1024 * 1024, len(data))  # máx 10 MB
            out = os.path.join(dest_dir, f"carved_{signature}_{found}.{signature}")
            with open(out, "wb") as out_f:
                out_f.write(data[s:e])
            found += 1
            idx = e
        return {"ok": True, "found": found, "dest_dir": dest_dir}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ============================================================================
# STATUS DAS FERRAMENTAS DE SEGURANÇA
# ============================================================================

def static_code_analysis(path: str, language: str = "python") -> dict:
    """
    Análise estática de código: busca padrões de risco em arquivos de código.
    Detecta (em fonte própria/autenticada): injeção SQL, comandos de shell,
    eval/exec não seguros, hard-coded secrets, URLs de credenciais, etc.
    """
    import re
    if not os.path.exists(path):
        return {"ok": False, "error": "Arquivo não encontrado."}
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    except Exception as e:
        return {"ok": False, "error": str(e)}

    patterns = {
        "possible_sql_injection": r"execute\s*\(\s*[\"\'].*%(\w)|\+\s*[\"\']",
        "shell_command_injection": r"(os\.system|subprocess\.(call|Popen)|shell=True|\bexec\b\s*\()",
        "unsafe_eval": r"\beval\s*\(",
        "hardcoded_secret": r"(api[_-]?key|password|secret|token)\s*=\s*[\"\'][^\"\']{8,}[\"\']",
        "insecure_url": r"http://(?!localhost|127\.0\.0\.1)[\w.-]+",
    }
    findings = []
    for i, line in enumerate(lines, 1):
        for name, pattern in patterns.items():
            if re.search(pattern, line, re.IGNORECASE):
                findings.append({"line": i, "category": name,
                                 "snippet": line.strip()[:120]})
    return {"ok": True, "path": path, "language": language,
            "total_lines": len(lines), "findings": findings[:100]}


def _native_encrypt_file(path: str, password: str, out_path: str) -> dict:
    """Criptografia nativa AES-256-CBC com a biblioteca `cryptography` (PBKDF2).

    Formato do arquivo: 'stark1' (8 bytes) + salt (16) + iv (16) + ciphertext.
    Compatível com decrypt só pelas funções nativas deste módulo."""
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes

    salt = os.urandom(16)
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt,
                     iterations=600_000)
    key = kdf.derive(password.encode("utf-8"))
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    enc = cipher.encryptor()

    with open(path, "rb") as f:
        plaintext = f.read()
    # Padding PKCS7 manual (bloco de 16 bytes)
    pad_len = 16 - (len(plaintext) % 16)
    plaintext += bytes([pad_len] * pad_len)
    ct = enc.update(plaintext) + enc.finalize()

    with open(out_path, "wb") as f:
        f.write(b"stark1" + salt + iv + ct)
    return {"ok": True, "path": out_path, "engine": "native_cryptography",
            "format": "stark_enc_v1"}


def encrypt_file(path: str, algorithm: str = "aes-256-cbc",
                 password: str = "") -> dict:
    """
    Criptografia simétrica de arquivo (AES-256-CBC).
    Tenta OpenSSL primeiro; se não estiver no PATH, usa fallback nativo em
    Python com a biblioteca `cryptography` (PBKDF2 + AES-256-CBC).
    Retorna o caminho do arquivo .enc. Uso forense: proteger evidências.
    """
    if not os.path.exists(path):
        return {"ok": False, "error": "Arquivo não encontrado."}
    if not password:
        return {"ok": False, "error": "Senha obrigatória."}

    out = path + ".enc"

    # 1) Tentativa com OpenSSL (formato padrão openssl enc, interoperável)
    try:
        r = subprocess.run([
            "openssl", "enc", "-" + algorithm, "-salt", "-pbkdf2",
            "-in", path, "-out", out, "-pass", f"pass:{password}",
        ], capture_output=True, text=True, timeout=300)
        if r.returncode == 0:
            return {"ok": True, "path": out, "algorithm": algorithm,
                    "engine": "openssl"}
    except FileNotFoundError:
        pass  # OpenSSL não está no PATH — cai no nativo
    except Exception as e:
        return {"ok": False, "error": str(e)}

    # 2) Fallback nativo: biblioteca `cryptography` (Pillow/cryptography no pip)
    try:
        return _native_encrypt_file(path, password, out)
    except ImportError:
        return {"ok": False, "error": "Nem OpenSSL nem a biblioteca `cryptography` "
                                      "estão disponíveis. Instale: pip install "
                                      "cryptography (ou OpenSSL via Git Bash)"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _native_decrypt_file(enc_path: str, password: str, out_path: str) -> dict:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    from cryptography.exceptions import InvalidTag

    with open(enc_path, "rb") as f:
        data = f.read()
    if not data.startswith(b"stark1") or len(data) < 40:
        return {"ok": False, "error": "Arquivo não está no formato stark_enc_v1 "
                                      "(não foi gerado pelo fallback nativo). "
                                      "Para arquivos do OpenSSL, instale o OpenSSL."}
    salt, iv, ct = data[8:24], data[24:40], data[40:]
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt,
                     iterations=600_000)
    key = kdf.derive(password.encode("utf-8"))
    try:
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
        dec = cipher.decryptor()
        pt = dec.update(ct) + dec.finalize()
    except (ValueError, InvalidTag):
        return {"ok": False, "error": "Senha incorreta ou arquivo corrompido."}
    pad_len = pt[-1]
    if not (0 < pad_len <= 16) or pt[-pad_len:] != bytes([pad_len] * pad_len):
        return {"ok": False, "error": "Senha incorreta ou arquivo corrompido."}
    with open(out_path, "wb") as f:
        f.write(pt[:-pad_len])
    return {"ok": True, "path": out_path, "engine": "native_cryptography"}


def decrypt_file(enc_path: str, password: str = "",
                 algorithm: str = "aes-256-cbc") -> dict:
    """Descriptografa um arquivo .enc (OpenSSL ou formato nativo stark_enc_v1)."""
    if not os.path.exists(enc_path):
        return {"ok": False, "error": "Arquivo não encontrado."}
    if not password:
        return {"ok": False, "error": "Senha obrigatória."}

    out = enc_path[:-4] if enc_path.endswith(".enc") else enc_path + ".dec"

    # 1) Detecta formato nativo
    try:
        with open(enc_path, "rb") as f:
            head = f.read(8)
        if head == b"stark1":
            try:
                return _native_decrypt_file(enc_path, password, out)
            except ImportError:
                return {"ok": False, "error": "Formato nativo exige a biblioteca "
                                              "`cryptography` (pip install cryptography)."}
    except Exception:
        pass

    # 2) Formato OpenSSL
    try:
        r = subprocess.run([
            "openssl", "enc", "-d", "-" + algorithm, "-pbkdf2",
            "-in", enc_path, "-out", out, "-pass", f"pass:{password}",
        ], capture_output=True, text=True, timeout=300)
        if r.returncode == 0:
            return {"ok": True, "path": out, "algorithm": algorithm,
                    "engine": "openssl"}
        return {"ok": False, "error": "Senha incorreta ou arquivo corrompido: "
                                      + r.stderr[:300]}
    except FileNotFoundError:
        return {"ok": False, "error": "OpenSSL não está no PATH e o arquivo não "
                                      "está no formato nativo. Instale OpenSSL "
                                      "(Git Bash traz openssl.exe) ou use um "
                                      "arquivo .enc gerado por este STARK."}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def metadata_scan(path: str) -> dict:
    """Extrai metadados de imagens/documentos — exiftool com fallback Pillow."""
    # 1) exiftool (mais completo)
    try:
        import subprocess as sp
        r = sp.run(["exiftool", "-j", path], capture_output=True, text=True,
                   timeout=60)
        if r.returncode == 0 and r.stdout.strip():
            return {"ok": True, "path": path, "engine": "exiftool",
                    "metadata": r.stdout[:4000]}
    except FileNotFoundError:
        pass  # exiftool não está no PATH
    except Exception as e:
        return {"ok": False, "error": str(e)}

    # 2) Fallback nativo: Pillow para imagens
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS
        img = Image.open(path)
        exif_data = {TAGS.get(k, k): str(v) for k, v
                     in (img._getexif() or {}).items()}
        return {"ok": True, "path": path, "engine": "pillow",
                "metadata": str(exif_data)[:4000]}
    except ImportError:
        return {"ok": False, "error": "Nem exiftool nem Pillow disponíveis. "
                                      "Instale: exiftool.org ou pip install Pillow"}
    except Exception as e:
        return {"ok": False, "error": f"Arquivo sem metadados EXIF ou formato "
                                      f"não suportado: {e}"}


def sec_tools_status() -> dict:
    """Verifica quais ferramentas forenses estão instaladas."""
    tools = {}
    for tool, cmd in [
        ("nmap", ["nmap", "--version"]),
        ("exiftool", ["exiftool", "-ver"]),
        ("zap", ["zap.sh", "-version"]),
        ("strings", ["strings", "--version"]),
        ("autopsy", ["autopsy", "--version"]),
    ]:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            tools[tool] = {"installed": r.returncode == 0,
                           "version": r.stdout.splitlines()[0][:60] if r.stdout else ""}
        except FileNotFoundError:
            tools[tool] = {"installed": False, "version": ""}
    return {"ok": True, "tools": tools}
