import json
import unittest
import build

class CollectorTests(unittest.TestCase):
    def test_partial_failure_and_bad_records(self):
        url="https://github.com/owner/project"
        rows=[
            {"full_name":"bad","html_url":url,"updated_at":"bad"},
            {"full_name":"valid","html_url":url,"updated_at":"2026-12-10T10:00:00Z"},
            {"full_name":"older duplicate","html_url":url,"updated_at":"2026-12-09T10:00:00Z"},
            {"full_name":"bad URL","html_url":"javascript:alert(1)","updated_at":"2026-12-10T10:00:00Z"},
            {"full_name":"no date","html_url":"https://github.com/owner/missing","updated_at":None},
        ]
        def fetch(u):
            if u=="fail": raise TimeoutError()
            return json.dumps({"items":rows}).encode()
        sources=[("ok","开源项目","ok",build.repos),("failed","社区 / 作品","fail",build.rss)]
        items,failed=build.collect(fetch,sources)
        self.assertEqual(failed,["failed"])
        self.assertEqual(len(items),1)
        self.assertEqual(items[0]["title"],"valid")
        self.assertEqual(build.collect(fetch,sources,workers=1),(items,failed))

    def test_reject_xml_entities(self):
        with self.assertRaises(ValueError):
            build.xml(b'<!DOCTYPE a [<!ENTITY e "x">]><a>&e;</a>')

    def test_sources_unique(self):
        sources=list(build.jobs())
        self.assertEqual(len(sources),14)
        self.assertEqual(len({s[2] for s in sources}),len(sources))

if __name__=="__main__": unittest.main()
