import unittest
from jarvis import respond

class AssistantTests(unittest.TestCase):
    def test_help(self):
        self.assertIn("system", respond(" HELP "))
    def test_unknown(self):
        self.assertIn("Unknown", respond("echo hello"))
    def test_system(self):
        self.assertTrue(respond("system"))
