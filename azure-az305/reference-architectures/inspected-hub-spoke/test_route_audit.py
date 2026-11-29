import unittest
from route_audit import audit


def model():
    return {'spaces':[{'name':'hub','cidr':'10.0.0.0/16'},{'name':'spoke','cidr':'10.1.0.0/16'}], 'spokes':[{'name':'app','inspect':['172.16.0.0/16'],'routes':[{'prefix':'0.0.0.0/0','next_hop':'firewall'}]}]}

class RouteAuditTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(audit(model()), [])
    def test_overlap(self):
        m=model(); m['spaces'][1]['cidr']='10.0.1.0/24'
        self.assertTrue(audit(m)[0].startswith('OVERLAP'))
    def test_missing(self):
        m=model(); m['spokes'][0]['routes']=[]
        self.assertTrue(audit(m)[0].startswith('MISSING'))
    def test_specific_bypass(self):
        m=model(); m['spokes'][0]['routes'].append({'prefix':'172.16.0.0/16','next_hop':'gateway'})
        self.assertTrue(audit(m)[0].startswith('BYPASS'))
    def test_partial_bypass(self):
        m=model(); m['spokes'][0]['routes'].append({'prefix':'172.16.2.0/24','next_hop':'gateway'})
        self.assertTrue(audit(m)[0].startswith('REVIEW'))
    def test_equal_prefix_conflict(self):
        m=model(); m['spokes'][0]['routes'].append({'prefix':'0.0.0.0/0','next_hop':'internet'})
        self.assertTrue(audit(m)[0].startswith('BYPASS'))

if __name__ == '__main__': unittest.main()
