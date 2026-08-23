import unittest
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.system_tools import write_file, read_file, list_files, get_system_telemetry
from tools.security_tools import encrypt_data_aes, decrypt_data_aes, hash_file, audit_code_security
from tools.forensic_tools import build_file_timeline

class TestToolOperations(unittest.TestCase):
    def test_file_io_operations(self):
        target = "/tmp/aegis_unit_test_io.txt"
        w_res = write_file(target, "Hyperion Unit Test Payload")
        self.assertTrue(w_res["ok"])
        
        r_res = read_file(target)
        self.assertTrue(r_res["ok"])
        self.assertEqual(r_res["content"], "Hyperion Unit Test Payload")
        
        if os.path.exists(target):
            os.remove(target)

    def test_crypto_aes_operations(self):
        secret = "Classified Aegis Configuration"
        passphrase = "SecretPassphrase2026!"
        enc = encrypt_data_aes(secret, passphrase)
        self.assertTrue(enc["ok"])
        self.assertIn("encrypted_payload", enc)
        
        dec = decrypt_data_aes(enc["encrypted_payload"], passphrase)
        self.assertTrue(dec["ok"])
        self.assertEqual(dec["decrypted_text"], secret)

    def test_telemetry(self):
        telem = get_system_telemetry()
        self.assertIn("platform", telem)
        self.assertIn("cpu_percent", telem)

if __name__ == '__main__':
    unittest.main()
