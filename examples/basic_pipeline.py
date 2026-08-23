"""
Exemplo Básico de Execução de Pipeline com A.E.G.I.S. Hyperion
"""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.config import load_config
from agents.orchestrator import PrimeOrchestrator, refine_task_prompt

def main():
    cfg = load_config()
    task = "Criar uma função em Python para calcular números primos com crivo de Eratóstenes"
    print(f"Tarefa: {task}")
    spec = refine_task_prompt(task, cfg)
    print("
--- Especificação Gerada ---")
    print(spec)

if __name__ == "__main__":
    main()
