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
        return p.scheme=="https" and p.netloc in {"github.com","discourse.threejs.org","tympanus.net"} and len(u)<=2048 and not any(ord(c)<=32 or ord(c)==127 or c==chr(92) for c in u)
    except (ValueError, TypeError): return False
def safe(s): return html.escape(str(s),quote=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

OPENER=urllib.request.build_opener(NoRedirect())
def get(url):
    h={"User-Agent":"ThreeRadar/1.0 (public news metadata)","Accept":"application/json" if url.startswith("https://api.github.com/") else "application/rss+xml"}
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
    items={r["url"]:r for r in out}
    return sorted(items.values(),key=lambda r:r["date"],reverse=True),failed

def render(items,failed):
    now=dt.datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    rows="".join(f'<article><div class="meta">{safe(r["category"])} / {safe(r["source"])} <time>{safe(r["date"][:10])}</time></div><a href="{safe(r["url"])}" rel="noopener noreferrer">{safe(r["title"])} <span aria-hidden="true">↗</span></a></article>' for r in items[:80] if url_ok(r["url"]))
    if not rows: rows='<p>暂未取得资讯。请稍后查看下一轮更新。</p>'
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'"><meta name="referrer" content="no-referrer">{seo.head(seo.TITLE,seo.DESCRIPTION,"")}<link rel="icon" href="logo.svg"><link rel="stylesheet" href="style.css"></head><body><main><header><img src="logo.svg" alt="" width="52" height="52"><div><b>THREE RADAR · 三维雷达</b><small>INDEPENDENT WEB GRAPHICS INTELLIGENCE</small></div><span class="edition">VOL. 01 / BETA</span></header>{seo.nav()}<section class="hero"><p class="kicker">SIGNAL / 001</p><h1>Three.js 热点<br>与开源项目<span>.</span></h1><p>独立三维图形资讯雷达：版本更新、WebGPU、创意编程与 GitHub 案例。</p><div class="stamp">更新 {safe(now)} · {len(items)} 条信号 · {len(failed)} 个采集失败</div></section><aside aria-label="赞助预留位"><div><small>SPONSOR / 01 · 广告位预留</small><strong>为实时图形创作者留一个位置。</strong><p>此处仅为赞助展示预留，未接入广告网络、追踪脚本或付款流程。</p></div><span class="outline">COMING SOON</span></aside><section><h2>Three.js 最新资讯 <span>LIVE FEED</span></h2>{rows}</section><footer>独立社区资讯预览 · 非 Three.js 官方站点 · 标题与来源链接，不转载全文。<br>按来源发布时间或项目更新时间排序（非 AI 热度评分）。<br>采集失败：{safe("、".join(failed) or "无")}<br><a href="https://github.com/gxinxing/three-radar">源代码 / GitHub</a></footer></main></body></html>'''
def main():
    items,failed=collect()
    if not items: raise SystemExit("All feeds empty; refuse publishing an empty update")
    dest=pathlib.Path("dist"); dest.mkdir(exist_ok=True)
    (dest/"index.html").write_text(render(items,failed),encoding="utf-8")
    for f in ["logo.svg","style.css"]: shutil.copyfile(f,dest/f)
    (dest/".nojekyll").touch()
    seo.write_pages(dest,items,failed,url_ok)
    print(f"Published {len(items)} metadata records; failed sources: {failed}")
if __name__=="__main__": main()
