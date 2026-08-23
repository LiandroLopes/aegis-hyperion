"""
Exemplo de Registro Dinâmico de Nova Ferramenta em Agente
"""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.agent_base import BaseAgent

def custom_calculator(a: float, b: float, operation: str) -> dict:
    if operation == 'add': return {'result': a + b}
    if operation == 'multiply': return {'result': a * b}
    return {'error': 'Operação inválida'}

def main():
    agent = BaseAgent(name="MathBot", role="Calculador", system_prompt="Você faz cálculos matemáticos.")
    agent.register_tool(
        "custom_calculator",
        "Realiza operações matemáticas básicas",
        {
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"},
                "operation": {"type": "string", "enum": ["add", "multiply"]}
            },
            "required": ["a", "b", "operation"]
        },
        custom_calculator
    )
    print(f"Agente {agent.name} registrado com {len(agent.tools)} ferramentas.")

if __name__ == "__main__":
    main()
