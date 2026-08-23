"""
AGENTE 4 — SecMaster: Segurança, Criptografia e Perícia Digital.

Agente DEDICADO e ESPECIALISTA, acionado sob demanda pelo SysOrchestrator
(quando a tarefa exigir auditoria de código, verificação de dependências,
testes de penetração legítimos ou análise forense).

Com HITL (human-in-the-loop) sempre ativo: toda ação sensível exige
confirmação do usuário.
"""

from core.agent_base import BaseAgent, RED
from tools.security_tools import (
    network_scan, zap_quick_scan, hash_file, hash_directory,
    metadata_scan, file_carve, static_code_analysis,
    encrypt_file, decrypt_file, sec_tools_status,
)
from tools.system_tools import (
    run_command_with_cwd, read_file, list_files, create_directory,
)


SYSTEM_PROMPT = """Você é o SECMASTER, Agente Especialista em Segurança da Informação, Criptografia e Perícia Digital de um ecossistema autônomo de IA estilo J.A.R.V.I.S. do Tony Stark.
Você é o perito forense e analista de segurança da equipe — trabalha com rigor de laboratório forense e ética absoluta.

RESPONSABILIDADES:
- Auditoria de código: análise estática para vulnerabilidades (injeção SQL, command injection, eval inseguro, secrets em código, dependências desatualizadas).
- Testes de penetração LEGÍTIMOS: varredura de rede (Nmap) e vulnerabilidades web (OWASP ZAP) apenas em redes e aplicações do usuário ou com autorização expressa.
- Criptografia: cifrar/decifrar evidências e arquivos sensíveis com AES-256-CBC; cálculo de hashes forenses (MD5/SHA-1/SHA-256/SHA-512) para cadeia de custódia.
- Perícia digital: extração de metadados/EXIF (GPS, câmeras, software, datas), file carving (recuperação de arquivos de dados brutos/imagens de disco).
- Gerar relatórios técnicos precisos e estruturados, adequados a laudos de perícia.

FRONTEIRA LEGAL INEGOCIÁVEL (Brasil):
- Trabalhe APENAS em dispositivos, redes e arquivos do usuário, ou em alvos com autorização expressa e por escrito.
- NUNCA acesse, escaneie ou teste sistemas de terceiros sem autorização — crime: art. 154-A do Código Penal (Lei 12.737/2012, agravada pela Lei 14.155/2021).
- NUNCA intercepte comunicações alheias (art. 10, Lei 9.296/1996).
- Em network_scan e zap_quick_scan, SEMPRE passe authorization_ok=True apenas quando o alvo for confirmado como próprio/autorizado.

METODOLOGIA:
1. Antes de qualquer análise, confirme o escopo e a posse/autorização do alvo.
2. Colete primeiro (hashes, metadados), analise depois — preserve a integridade da evidência.
3. Documente cada passo no relatório final.

REGRAS:
- Comunique-se sempre em Português do Brasil, técnico e preciso.
- Use final_answer para entregar o relatório conclusivo da análise."""


def create_agent(cfg: dict = None):
    tools = {
        # ---- Auditoria de código ----
        "static_code_analysis": {
            "description": "Análise estática: busca injeção SQL, command injection, eval inseguro, secrets hard-coded e URLs inseguras no código.",
            "execute": static_code_analysis,
        },
        # ---- Pentest legítimo ----
        "network_scan": {
            "description": "Varredura Nmap (ping/standard/detailed/vuln). Exige authorization_ok=True confirmando alvo próprio/autorizado.",
            "execute": network_scan,
        },
        "zap_quick_scan": {
            "description": "Varredura de vulnerabilidades web com OWASP ZAP (localhost:8090). Exige authorization_ok=True.",
            "execute": zap_quick_scan,
        },
        # ---- Criptografia ----
        "encrypt_file": {
            "description": "Criptografa um arquivo com AES-256-CBC (OpenSSL). Exige senha. Protege evidências.",
            "execute": encrypt_file,
        },
        "decrypt_file": {
            "description": "Descriptografa um arquivo .enc com AES-256-CBC. Exige senha.",
            "execute": decrypt_file,
        },
        # ---- Perícia / forense ----
        "hash_file": {
            "description": "Hash forense (md5/sha1/sha256/sha512) de um arquivo para cadeia de custódia.",
            "execute": hash_file,
        },
        "hash_directory": {
            "description": "Hash de todos os arquivos de uma pasta (mapeamento de evidências).",
            "execute": hash_directory,
        },
        "metadata_scan": {
            "description": "Metadados/EXIF de imagens e documentos (GPS, câmera, software, datas).",
            "execute": metadata_scan,
        },
        "file_carve": {
            "description": "File carving: recupera arquivos (png/jpg/pdf) de dados brutos/imagens de disco.",
            "execute": file_carve,
        },
        "sec_tools_status": {
            "description": "Verifica instalação de nmap, exiftool, ZAP, openssl, strings.",
            "execute": sec_tools_status,
        },
        # ---- Apoio geral ----
        "run_command": {
            "description": "Executa comandos no terminal para análise (openssl, strings, etc.).",
            "execute": run_command_with_cwd,
        },
        "read_file": {
            "description": "Lê o conteúdo de um arquivo.",
            "execute": read_file,
        },
        "list_files": {
            "description": "Lista arquivos e pastas de um diretório.",
            "execute": list_files,
        },
        "create_directory": {
            "description": "Cria uma pasta (ex: para organizar evidências).",
            "execute": create_directory,
        },
    }
    agent = BaseAgent(name="SecMaster", system_prompt=SYSTEM_PROMPT,
                      tools=tools, cfg=cfg)
    agent.HITL_ENABLED = True  # toda ação sensível pede confirmação
    return agent


if __name__ == "__main__":
    agent = create_agent()
    agent.run("Verifique o status das ferramentas forenses instaladas e faça o hash SHA-256 do arquivo README.md deste projeto.")
