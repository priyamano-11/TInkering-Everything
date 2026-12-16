import sys,pathlib,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from refresh_sec import normalize
from scan_signals import scan
class TestData(unittest.TestCase):
 def test_normalize(self):
  d=normalize(b'crd,name,state,aum_billion,clients,advisors\n123,Example,NY,10,250,20\n124,Small,CA,0.01,1000,5\n','2026-12-16','https://example.com',100);self.assertEqual(len(d['firms']),1);self.assertEqual(d['firms'][0]['aum'],10)
 def test_scan(self):
  d={'firms':[{'id':'example','name':'Example Wealth','signals':[]}]};xml=b'<rss><channel><item><title>Example Wealth acquires another firm</title><link>https://example.com/1</link><pubDate>Wed, 16 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>';self.assertEqual(scan(d,{},xml),1);self.assertFalse(d['firms'][0]['signals'][0]['verified']);self.assertEqual(scan(d,{},xml),0)
if __name__=='__main__':unittest.main()
