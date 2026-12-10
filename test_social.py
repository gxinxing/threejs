import unittest
import social
class SocialTests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(social.valid_link("X","https://x.com/a/status/123"))
        self.assertTrue(social.valid_link("Behance","https://www.behance.net/gallery/12/Example"))
        self.assertFalse(social.valid_link("X","https://x.com.evil.test/a/status/123"))
        self.assertFalse(social.valid_link("Pinterest","javascript:alert(1)"))
        self.assertFalse(social.valid_link("Behance","https://www.behance.net/gallery/12?redirect=evil"))
    def test_render(self):
        s=social.section([])
        self.assertIn("原始发布时间未核实",s)
        self.assertIn("Behance",s)
        self.assertIn("小红书",s)
        self.assertNotIn("<iframe",s)
if __name__=="__main__":unittest.main()
