import unittest
from build import render, url_ok, NoRedirect
class SecurityTests(unittest.TestCase):
    def test_allowlist(self):
        for url in ["javascript:alert(1)","https://github.com.evil.test/x","https://evil.test@github.com/x","http://github.com/x","https://github.com@evil.test/","https://github.com:444/a","https://github.com/a b","https://github.com/"+chr(92)+"x"]:
            self.assertFalse(url_ok(url),url)
        self.assertTrue(url_ok("https://github.com/mrdoob/three.js"))
    def test_no_redirect(self):
        self.assertIsNone(NoRedirect().redirect_request(None,None,302,"",{},"https://evil.test/"))
    def test_escape(self):
        s=render([dict(title='<script>alert(1)</script>',url='https://github.com/a/b?x=%22',source='<img>',category='test',date='2026-01-01')],["<svg>"])
        self.assertNotIn("<script>",s);self.assertNotIn("<img>",s);self.assertNotIn("<svg>",s)
        self.assertIn("&lt;script&gt;",s);self.assertIn("Content-Security-Policy",s)
        self.assertIn("广告位预留",s)
if __name__=="__main__": unittest.main()
