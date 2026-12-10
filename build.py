import datetime as dt
import html
import json
import os
import pathlib
import shutil
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
import seo
import visual
import social

SOURCES = [
 ("Three.js", "mrdoob/three.js"), ("React Three Fiber", "pmndrs/react-three-fiber"),
 ("Drei", "pmndrs/drei"), ("Postprocessing", "pmndrs/postprocessing"),
 ("Rapier", "dimforge/rapier.js"), ("Spark", "sparkjsdev/spark"),
 ("glTF Transform", "donmccurdy/glTF-Transform"), ("Mesh BVH", "gkjohnson/three-mesh-bvh"),
 ("glTF", "KhronosGroup/glTF")]
FEEDS = [("Three.js Forum","https://discourse.threejs.org/latest.rss"),("Codrops","https://tympanus.net/codrops/feed/")]
UTC = dt.timezone.utc
def url_ok(u):
    try:
        p=urllib.parse.urlsplit(u)
        return p.scheme=="https" and p.netloc in {"github.com","discourse.threejs.org","tympanus.net","news.ycombinator.com","www.youtube.com"} and len(u)<=2048 and not any(ord(c)<=32 or ord(c)==127 or c==chr(92) for c in u)
    except (ValueError, TypeError): return False
def safe(s): return html.escape(str(s),quote=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

OPENER=urllib.request.build_opener(NoRedirect())
def get(url):
    h={"User-Agent":"ThreeJsCommunity/1.0 (public news metadata)","Accept":"application/json" if url.startswith("https://api.github.com/") else "application/rss+xml"}
    if url.startswith("https://api.github.com/") and os.getenv("GH_TOKEN"): h["Authorization"]="Bearer "+os.environ["GH_TOKEN"]
    with OPENER.open(urllib.request.Request(url,headers=h),timeout=12) as r:
        b=r.read(3000001)
        if len(b)>3000000: raise ValueError("response too large")
        return b
def date(s):
    try: d=dt.datetime.fromisoformat(s.replace("Z","+00:00"))
    except ValueError: d=parsedate_to_datetime(s)
    return d.astimezone(UTC)
def collect():
    out=[]; failed=[]
    def add(title,url,source,category,when):
        if isinstance(title,str) and title.strip() and url_ok(url):
            out.append(dict(title=title.strip()[:220],url=url,source=source,category=category,date=date(when).isoformat()))
    for name,repo in SOURCES:
        try:
            for r in json.loads(get("https://api.github.com/repos/"+repo+"/releases?per_page=5")):
                if not r["draft"] and not r["prerelease"]:
                    add(r["name"] or r["tag_name"],r["html_url"],name,"引擎 / 工具",r["published_at"])
        except Exception: failed.append(name)
    for name,url in FEEDS:
        try:
            raw=get(url).decode("utf-8-sig",errors="strict")
            if "<!DOCTYPE" in raw.upper() or "<!ENTITY" in raw.upper(): raise ValueError("DTD rejected")
            root=ET.fromstring(raw)
            for r in root.findall(".//item")[:25]:
                add(r.findtext("title",""),r.findtext("link",""),name,"社区 / 作品",r.findtext("pubDate",""))
        except Exception: failed.append(name)
    try:
        query=urllib.parse.urlencode({"q":"topic:threejs stars:>=10","sort":"updated","per_page":20})
        for r in json.loads(get("https://api.github.com/search/repositories?"+query))["items"]:
            add(r["full_name"]+" · "+(r["description"] or ""),r["html_url"],"GitHub · 更新","开源项目",r["updated_at"])
    except Exception: failed.append("GitHub topic search")
    social.collect(get,add,failed)
    items={r["url"]:r for r in out}
    return sorted(items.values(),key=lambda r:r["date"],reverse=True),failed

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
