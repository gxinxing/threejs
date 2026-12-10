import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree
from build import render,url_ok
import seo
class SeoTests(unittest.TestCase):
    def test_home(self):
        s=render([],[])
        self.assertIn(seo.TITLE,s)
        self.assertIn('rel="canonical" href="'+seo.BASE+'"',s)
        for slug in seo.GUIDES: self.assertIn(seo.BASE+slug+'/',s)
    def test_pages(self):
        with tempfile.TemporaryDirectory() as t:
            dest=Path(t)
            seo.write_pages(dest,[dict(title="<script>alert(1)</script>",url="https://github.com/mrdoob/three.js",source="Three.js",category="引擎 / 工具",date="2026-12-10T00:00:00+00:00")],["<script>"],url_ok)
            root=ElementTree.parse(dest/"sitemap.xml")
            locs=[n.text for n in root.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
            self.assertEqual(len(locs),10)
            for slug in [*seo.GUIDES,"about"]:
                p=(dest/slug/"index.html").read_text()
                self.assertIn('rel="canonical" href="'+seo.BASE+slug+'/"',p)
                self.assertIn("Content-Security-Policy",p)
                self.assertNotIn("<script>",p)
                self.assertIn(seo.BASE+slug+'/',locs)
if __name__=="__main__": unittest.main()
