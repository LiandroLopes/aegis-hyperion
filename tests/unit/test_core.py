import unittest
import os
import sys

# Ensure root is in sys.path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.bus import EventBus
from core.config import DEFAULT_CONFIG, load_config
from core.security import SecurityController
from core.memory import MemoryEngine

class TestCoreComponents(unittest.TestCase):
    def test_event_bus_singleton(self):
        bus1 = EventBus()
        bus2 = EventBus()
        self.assertIs(bus1, bus2)

    def test_config_defaults(self):
        cfg = load_config()
        self.assertIn("system_name", cfg)
        self.assertIn("llm_provider", cfg)
        self.assertEqual(cfg["system_name"], "A.E.G.I.S. Hyperion")

    def test_security_command_validation(self):
        sec = SecurityController()
        safe, reason = sec.validate_command("echo Hello")
        self.assertTrue(safe)
        
        unsafe, reason = sec.validate_command("rm -rf /")
        self.assertFalse(unsafe)

    def test_memory_engine_lifecycle(self):
        mem = MemoryEngine(db_path="/tmp/test_aegis_memory.db")
        mem.save(topic="TestTopic", content="TestContent", category="unit_test")
        recs = mem.recall(query="TestTopic", limit=5)
        self.assertTrue(len(recs) > 0)
        self.assertEqual(recs[0]["topic"], "TestTopic")
        if os.path.exists("/tmp/test_aegis_memory.db"):
            os.remove("/tmp/test_aegis_memory.db")

if __name__ == '__main__':
    unittest.main()
