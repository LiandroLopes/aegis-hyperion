"""
Exemplo de Acionamento de Agente Isolado (SecuritySentinel)
"""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.config import load_config
from agents.security_master import SecuritySentinel

def main():
    cfg = load_config()
    sec = SecuritySentinel(cfg)
    res = sec.run("Audite a segurança da pasta tools/")
    print("Resultado da Auditoria:")
    print(res)

if __name__ == "__main__":
    main()
