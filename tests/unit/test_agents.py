import unittest
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.agent_base import BaseAgent
from agents import (
    PrimeOrchestrator, refine_task_prompt,
    SystemArchitect, HyperDev, QASentry,
    CodeReviewer, SecuritySentinel, ResearchAnalyst,
    CloudOpsEngineer, DocEngine, DataScientist,
    ForensicInvestigator, SystemWatchdog, EdgeBridge
)

class TestAgentsHierarchy(unittest.TestCase):
    def test_base_agent_initialization(self):
        agent = BaseAgent(name="UnitAgent", role="Tester", system_prompt="Test Prompt")
        self.assertEqual(agent.name, "UnitAgent")
        self.assertEqual(len(agent.tools), 0)

    def test_prime_orchestrator_initialization(self):
        orch = PrimeOrchestrator()
        self.assertEqual(orch.name, "PrimeOrchestrator")
        self.assertIn("run_command", orch.tools)
        self.assertIn("list_files", orch.tools)

    def test_all_13_agents_instantiation(self):
        agents_list = [
            PrimeOrchestrator(), SystemArchitect(), HyperDev(), QASentry(),
            CodeReviewer(), SecuritySentinel(), ResearchAnalyst(),
            CloudOpsEngineer(), DocEngine(), DataScientist(),
            ForensicInvestigator(), SystemWatchdog(), EdgeBridge()
        ]
        self.assertEqual(len(agents_list), 13)
        names = [a.name for a in agents_list]
        self.assertIn("PrimeOrchestrator", names)
        self.assertIn("SystemArchitect", names)
        self.assertIn("HyperDev", names)
        self.assertIn("QASentry", names)
        self.assertIn("SecuritySentinel", names)

    def test_prompt_refiner_contract(self):
        raw = "Criar endpoint REST para autenticacao"
        refined = refine_task_prompt(raw)
        self.assertIsInstance(refined, str)
        self.assertTrue(len(refined) >= len(raw))

if __name__ == '__main__':
    unittest.main()
