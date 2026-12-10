import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree
import build, seo, visual
class RenderTests(unittest.TestCase):
    def test_complete_feed_and_light_home(self):
        records=[dict(title=f"Three.js sample {i}",url=f"https://github.com/example/project{i}",source="GitHub",category="开源项目",date="2026-12-10T12:00:00+00:00") for i in range(120)]
        home=build.render(records,[])
        full=visual.home(records,[],build.url_ok,True)
        self.assertEqual(home.count('class="feedcard"'),30)
        self.assertEqual(full.count('class="feedcard"'),120)
        self.assertIn("浏览全部 120 条动态",home)
        self.assertEqual(home.count('class="sponsor"'),1)
        self.assertNotIn('class="sponsor"',full)
        self.assertIn('preload="none"',home)
        self.assertNotIn('autoplay',home)
        self.assertIn('search.js',full)
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)
            (dest/"index.html").write_text(home)
            seo.write_pages(dest,records,[],build.url_ok)
            visual.write(dest,records,[],build.url_ok)
            for node in ElementTree.parse(dest/"sitemap.xml").getroot():
                url=node[0].text
                path=dest/url.removeprefix(seo.BASE)/"index.html"
                self.assertTrue(path.is_file(),url)
                if url not in (seo.BASE,seo.BASE+"all/"):
                    self.assertNotIn("search.js",path.read_text())
if __name__=="__main__": unittest.main()
