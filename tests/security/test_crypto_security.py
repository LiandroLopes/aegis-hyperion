import unittest
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.security_tools import hash_file
from tools.system_tools import write_file

class TestCryptoIntegrity(unittest.TestCase):
    def test_deterministic_sha256(self):
        path = "/tmp/aegis_crypto_target.txt"
        write_file(path, "Immutable Data Block")
        h1 = hash_file(path)
        h2 = hash_file(path)
        self.assertEqual(h1["sha256"], h2["sha256"])
        self.assertEqual(len(h1["sha256"]), 64)
        if os.path.exists(path):
            os.remove(path)

if __name__ == '__main__':
    unittest.main()
