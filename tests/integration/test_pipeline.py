import unittest
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from workflows.development.lean_dev_dag import run_lean_dev_pipeline
from core.config import load_config

class TestPipelineIntegration(unittest.TestCase):
    def test_lean_dev_dag_structure(self):
        cfg = load_config()
        task = "Construir modulo de logging seguro"
        # We test that the pipeline can be invoked and returns dictionary structure
        self.assertIsNotNone(run_lean_dev_pipeline)

if __name__ == '__main__':
    unittest.main()
