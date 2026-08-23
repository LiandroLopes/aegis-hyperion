import unittest
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.security_tools import audit_code_security
from core.security import SecurityController

class TestSecurityAuditing(unittest.TestCase):
    def test_clean_python_ast(self):
        code = """
def safe_addition(a: int, b: int) -> int:
    return a + b
"""
        res = audit_code_security(code)
        self.assertTrue(res["ok"])
        self.assertEqual(len(res["vulnerabilities_found"]), 0)

    def test_vulnerable_python_patterns(self):
        code_pickle = """
import pickle
def load_payload(p):
    return pickle.loads(p)
"""
        res = audit_code_security(code_pickle)
        self.assertFalse(res["ok"])
        self.assertTrue(any("pickle" in v.lower() for v in res["vulnerabilities_found"]))

if __name__ == '__main__':
    unittest.main()
