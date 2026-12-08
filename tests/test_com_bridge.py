import unittest,importlib.util
from tinykk.com_bridge import verify,encode
@unittest.skipUnless(importlib.util.find_spec("com") is not None,"optional pinned Cơm SDK not installed")
class ComBridge(unittest.TestCase):
    def test_shared(self):
        c=verify();self.assertEqual(c["formal_surface_count"],23361)
        x=encode("Hòa AI 👋\ne\u0301");self.assertEqual("".join(s["text"] for s in x["spans"]),x["raw"])
        self.assertEqual(x["spans"][0]["ids"],[int(i) for i in x["spans"][0]["ids"]])
