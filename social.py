"""Public-source discovery with strict URL validation. Never download social media."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit
import re,json,datetime
from xml.etree import ElementTree as ET

HOSTS={"X":{"x.com","twitter.com"},"小红书":{"www.xiaohongshu.com","xiaohongshu.com"},"Behance":{"www.behance.net","behance.net"},"Pinterest":{"www.pinterest.com","pinterest.com"},"YouTube":{"www.youtube.com","youtube.com"}}
SEARCHES=[("X","https://x.com/search?q=three.js%20OR%20webgpu&f=live"),("小红书","https://www.xiaohongshu.com/search_result?keyword=Three.js"),("Behance","https://www.behance.net/search/projects?search=three.js"),("Pinterest","https://www.pinterest.com/search/pins/?q=three.js"),("YouTube","https://www.youtube.com/results?search_query=three.js+webgpu")]
def valid_link(platform,url):
    if not isinstance(url,str) or len(url)>2048 or any(ord(c)<=32 or ord(c)==127 or c==chr(92) for c in url): return False
    try: p=urlsplit(url)
    except ValueError: return False
    if p.scheme!="https" or p.netloc not in HOSTS.get(platform,set()): return False
    patterns={"X":r"/[A-Za-z0-9_]+/status/[0-9]+/?","小红书":r"/(?:explore|discovery/item)/[a-fA-F0-9]{24}/?","Behance":r"/gallery/[0-9]+(?:/[^/]+)?/?","Pinterest":r"/pin/[0-9]+/?","YouTube":r"/(?:watch|shorts/[A-Za-z0-9_-]{11})/?"}
    if not re.fullmatch(patterns[platform],p.path): return False
    if platform=="YouTube" and p.path=="/watch": return bool(re.fullmatch(r"v=[A-Za-z0-9_-]{11}",p.query))
    return not p.query and not p.fragment
def is_day(x):
    try: return isinstance(x,str) and len(x)==10 and datetime.date.fromisoformat(x).isoformat()==x
    except ValueError: return False
def curated():
    raw=json.loads(Path(__file__).with_name("social.json").read_text())
    good=[];seen=set()
    for r in raw[:200]:
        if not isinstance(r,dict): continue
        p=r.get("platform");u=r.get("url")
        if not isinstance(p,str) or not valid_link(p,u) or u in seen or not is_day(r.get("discovered")):continue
        if not all(isinstance(r.get(k),str) and 0<len(r[k])<=400 for k in ("title","description")):continue
        if "published" in r and not is_day(r["published"]):continue
        seen.add(u);good.append(r)
    return sorted(good,key=lambda r:r["discovered"],reverse=True)
def collect(get,add,failed):
    # Public HN index: source links go to HN discussions, not arbitrary external URLs.
    try:
        hits=json.loads(get("https://hn.algolia.com/api/v1/search_by_date?query=three.js&tags=story&hitsPerPage=20"))["hits"]
        for r in hits:
            oid=r.get("objectID","")
            if isinstance(oid,str) and oid.isdigit() and r.get("title"):
                add(r["title"],"https://news.ycombinator.com/item?id="+oid,"Hacker News","社区 / 作品",r["created_at"])
    except Exception: failed.append("Hacker News")
    # YouTube creator's published Atom feed; no video rehosting or automatic downloads.
    try:
        raw=get("https://www.youtube.com/feeds/videos.xml?channel_id=UCtZLDY60Xy1dQAcF6q-NiRQ").decode("utf-8-sig")
        if "<!DOCTYPE" in raw.upper() or "<!ENTITY" in raw.upper(): raise ValueError("DTD")
        root=ET.fromstring(raw)
        ns={"a":"http://www.w3.org/2005/Atom","yt":"http://www.youtube.com/xml/schemas/2015"}
        for r in root.findall("a:entry",ns):
            vid=r.findtext("yt:videoId","",ns)
            if re.fullmatch(r"[A-Za-z0-9_-]{11}",vid):
                add(r.findtext("a:title","",ns),"https://www.youtube.com/watch?v="+vid,"YouTube · Bruno Simon","视频",r.findtext("a:published","",ns))
    except Exception: failed.append("YouTube · Bruno Simon")
def section(items,full=False):
    entries=curated()
    n=12 if full else 4
    rows=[]
    for r in entries[:n if not full else 100]:
        day=("发布 "+r["published"]+" · " if "published" in r else "原始发布时间未核实 · ")+"发现 "+r["discovered"]
        rows.append(f'<article class="feedcard socialcard"><div class="meta"><b>{escape(r["platform"])}</b><span>{escape(day)}</span></div><h3><a href="{escape(r["url"],quote=True)}" rel="noopener noreferrer">{escape(r["title"])}</a></h3><p>{escape(r["description"])}</p><a class="source" href="{escape(r["url"],quote=True)}" rel="noopener noreferrer">查看原帖 / 原作 ↗</a></article>')
    videos=[r for r in items if r["category"]=="视频" and valid_link("YouTube",r["url"])]
    for r in videos[:6 if full else 2]:
        rows.append(f'<article class="feedcard"><div class="meta">YouTube · {escape(r["date"][:10])}</div><h3><a href="{escape(r["url"],quote=True)}" rel="noopener noreferrer">▷ {escape(r["title"])}</a></h3><a class="source" href="{escape(r["url"],quote=True)}" rel="noopener noreferrer">播放原视频 ↗</a></article>')
    sources=''.join(f'<a href="{escape(url,quote=True)}" rel="noopener noreferrer">{escape(name)} ↗</a>' for name,url in SEARCHES)
    return '<section class="social"><div class="sectionhead"><h2>社交与设计发现</h2><a href="social/">全部发现 →</a></div><p class="notice">公开来源与编辑发现分开标注；未获媒体转载授权的内容仅提供原作链接。</p><div class="sourcechips">'+sources+'</div><div class="socialgrid">'+''.join(rows)+'</div></section>'
