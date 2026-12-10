import datetime as dt
import json
import os
import pathlib
import shutil
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor
import seo
import visual
from social import valid_link

SOURCES = [
 ("Three.js", "mrdoob/three.js"), ("React Three Fiber", "pmndrs/react-three-fiber"),
 ("Drei", "pmndrs/drei"), ("Postprocessing", "pmndrs/postprocessing"),
 ("Rapier", "dimforge/rapier.js"), ("Spark", "sparkjsdev/spark"),
 ("glTF Transform", "donmccurdy/glTF-Transform"), ("Mesh BVH", "gkjohnson/three-mesh-bvh"),
 ("glTF", "KhronosGroup/glTF")]
FEEDS = [("Three.js Forum","https://discourse.threejs.org/latest.rss"),("Codrops","https://tympanus.net/codrops/feed/")]
UTC = dt.timezone.utc
def url_ok(u):
    if not isinstance(u,str): return False
    try:
        p=urllib.parse.urlsplit(u)
        return p.scheme=="https" and p.netloc in {"github.com","discourse.threejs.org","tympanus.net","news.ycombinator.com","www.youtube.com"} and len(u)<=2048 and not any(ord(c)<=32 or ord(c)==127 or c==chr(92) for c in u)
    except (ValueError, TypeError): return False
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def get(url):
    h={"User-Agent":"ThreeJsCommunity/1.0 (public news metadata)","Accept":"application/json" if urllib.parse.urlsplit(url).hostname in {"api.github.com","hn.algolia.com"} else "application/xml"}
    if url.startswith("https://api.github.com/") and os.getenv("GH_TOKEN"): h["Authorization"]="Bearer "+os.environ["GH_TOKEN"]
    with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url,headers=h),timeout=12) as r:
        b=r.read(3000001)
        if len(b)>3000000: raise ValueError("response too large")
        return b
def date(s):
    try: d=dt.datetime.fromisoformat(s.replace("Z","+00:00"))
    except ValueError: d=parsedate_to_datetime(s)
    if d.tzinfo is None: raise ValueError("missing timezone")
    return d.astimezone(UTC)

def xml(raw):
    raw=raw.decode("utf-8-sig")
    if "<!DOCTYPE" in raw.upper() or "<!ENTITY" in raw.upper():
        raise ValueError("DTD rejected")
    return ET.fromstring(raw)

def release(raw):
    for r in json.loads(raw):
        if isinstance(r,dict) and not r.get("draft") and not r.get("prerelease"):
            yield r.get("name") or r.get("tag_name"),r.get("html_url"),r.get("published_at")

def rss(raw):
    for r in xml(raw).findall(".//item")[:25]:
        yield r.findtext("title"),r.findtext("link"),r.findtext("pubDate")

def repos(raw):
    for r in json.loads(raw)["items"]:
        if isinstance(r,dict) and isinstance(r.get("full_name"),str):
            desc=r.get("description")
            title=r["full_name"]+(" · "+desc if isinstance(desc,str) and desc else "")
            yield title,r.get("html_url"),r.get("updated_at")

def hacker_news(raw):
    for r in json.loads(raw)["hits"]:
        if isinstance(r,dict) and isinstance(r.get("objectID"),str) and r["objectID"].isdigit():
            yield r.get("title"),"https://news.ycombinator.com/item?id="+r["objectID"],r.get("created_at")

def youtube(raw):
    ns={"a":"http://www.w3.org/2005/Atom","yt":"http://www.youtube.com/xml/schemas/2015"}
    for r in xml(raw).findall("a:entry",ns):
        vid=r.findtext("yt:videoId","",ns)
        url="https://www.youtube.com/watch?v="+vid
        if valid_link("YouTube",url):
            yield r.findtext("a:title","",ns),url,r.findtext("a:published","",ns)

def jobs():
    for name,repo in SOURCES:
        yield name,"引擎 / 工具","https://api.github.com/repos/"+repo+"/releases?per_page=5",release
    for name,url in FEEDS:
        yield name,"社区 / 作品",url,rss
    query=urllib.parse.urlencode({"q":"topic:threejs stars:>=10","sort":"updated","per_page":20})
    yield "GitHub · 更新","开源项目","https://api.github.com/search/repositories?"+query,repos
    yield "Hacker News","社区 / 作品","https://hn.algolia.com/api/v1/search_by_date?query=three.js&tags=story&hitsPerPage=20",hacker_news
    yield "YouTube · Bruno Simon","视频","https://www.youtube.com/feeds/videos.xml?channel_id=UCtZLDY60Xy1dQAcF6q-NiRQ",youtube

def collect(fetch=get, sources=None, workers=4):
    def read(job):
        name,category,url,parse=job
        records=[]
        try:
            for title,link,when in parse(fetch(url)):
                if not isinstance(title,str) or not title.strip() or not url_ok(link): continue
                try: timestamp=date(when).isoformat()
                except (ValueError,TypeError,AttributeError,OverflowError): continue
                records.append(dict(title=title.strip()[:220],url=link,source=name,category=category,date=timestamp))
        except Exception:
            return records,name
        return records,None
    items={}; failed=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for records,error in pool.map(read,jobs() if sources is None else sources):
            if error: failed.append(error)
            for r in records:
                if r["url"] not in items or r["date"]>items[r["url"]]["date"]:
                    items[r["url"]]=r
    return sorted(items.values(),key=lambda r:(r["date"],r["url"]),reverse=True),failed

def render(items,failed):
    return visual.home(items,failed,url_ok)

def main():
    items,failed=collect()
    if not items: raise SystemExit("All feeds empty; refuse publishing an empty update")
    dest=pathlib.Path("dist"); dest.mkdir(exist_ok=True)
    (dest/"index.html").write_text(render(items,failed),encoding="utf-8")
    for f in ["logo.svg","style.css"]: shutil.copyfile(f,dest/f)
    (dest/".nojekyll").touch()
    seo.write_pages(dest,items,failed,url_ok)
    visual.write(dest,items,failed,url_ok)
    print(f"Published {len(items)} metadata records; failed sources: {failed}")
if __name__=="__main__": main()
