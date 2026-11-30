import unittest
from audit import audit

class AuditTests(unittest.TestCase):
    def test_cases(self):
        for answers, expected in [
            (["10.2.0.4"], []),
            ([], [("spoke", "app.example.test", "missing_answer")]),
            (["192.0.2.1"], [("spoke", "app.example.test", "unexpected_answer")]),
            (["10.2.0.4", "192.0.2.1"], [("spoke", "app.example.test", "unexpected_answer")]),
            (["invalid"], [("spoke", "app.example.test", "invalid_answer")]),
        ]:
            with self.subTest(answers=answers):
                self.assertEqual(audit({"endpoints":[{"fqdn":"app.example.test","ip":"10.2.0.4","clients":["spoke"]}],"observations":{"spoke":{"app.example.test":answers}}}), expected)

if __name__ == "__main__":
    unittest.main()
