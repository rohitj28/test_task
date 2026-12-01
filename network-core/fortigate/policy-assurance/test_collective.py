import unittest
from collective import audit

def rule(i,src,action="accept",**kw):
    return dict(id=i,src=src,dst="198.51.100.0/24",action=action,enabled=True,ingress="users",egress="apps",service="HTTPS") | kw

class Coverage(unittest.TestCase):
    def test_union(self):
        self.assertEqual(audit([rule(1,"192.0.2.0/25"),rule(2,"192.0.2.128/25"),rule(3,"192.0.2.0/24","deny")])[-1]["kind"],"shadowed-action")
    def test_gap(self):
        self.assertEqual(audit([rule(1,"192.0.2.0/25"),rule(2,"192.0.2.0/24")])[-1]["kind"],"partial")
    def test_mixed(self):
        self.assertEqual(audit([rule(1,"192.0.2.0/25"),rule(2,"192.0.2.128/25","deny"),rule(3,"192.0.2.0/24")])[-1]["kind"],"mixed-action-shadow")
    def test_disabled(self):
        self.assertEqual(audit([rule(1,"192.0.2.0/24",enabled=False),rule(2,"192.0.2.0/24")]),[])
    def test_scope(self):
        self.assertEqual(audit([rule(1,"192.0.2.0/24"),rule(2,"192.0.2.0/24",service="SSH")]),[])
    def test_first_match(self):
        self.assertEqual(audit([rule(1,"192.0.2.0/24"),rule(2,"192.0.2.0/24","deny"),rule(3,"192.0.2.0/24")])[-1]["contributors"],[1])
