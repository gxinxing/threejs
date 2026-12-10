"""AIHOT-inspired static reading shell and source-attributed visual cases."""
from html import escape as e
from pathlib import Path
from collections import defaultdict
import datetime as dt
import seo
import social

CASES = [
 ("webgl_shaders_ocean","海洋着色器","WebGL · 水面 / 反射","利用着色器与环境反射表现动态海面。适合研究产品级水体视觉。"),
 ("webgpu_compute_particles","GPU 粒子模拟","WebGPU · Compute","通过 GPU 计算更新粒子，适合探索大规模粒子效果。"),
 ("webgpu_compute_water","GPU 水体模拟","WebGPU · Compute","观察实时水面计算与动态波纹。"),
 ("webgl_postprocessing_unreal_bloom","辉光后期处理","WebGL · Postprocessing","展示高亮区域的辉光处理，适合研究光效与合成。"),
 ("webgl_geometry_terrain","程序化地形","WebGL · Geometry","利用地形几何构建三维环境。"),
 ("webgpu_particles","实时粒子系统","WebGPU · Particles","浏览 GPU 粒子渲染的官方示例。"),
]
def shell(title,desc,path,body,active="精选"):
    base=seo.BASE
    groups=[("内容",[("精选",""),("全部动态","all/"),("视觉案例","showcase/"),("社交与设计","social/"),("专题","topics/")]),("开发方向",[("引擎版本","threejs-releases/"),("开源项目","threejs-open-source/"),("WebGPU / TSL","webgpu-tsl/"),("Shader / 创意编程","threejs-creative-coding/")]),("站点",[("关于与信源","about/")])]
    icons=["◈","≡","▣","◎","⌘","↗","◇","△","✳","ⓘ"]
    i=0; nav=""
    for group,entries in groups:
        nav+='<div class="navgroup"><span>'+e(group)+'</span>'
        for label,url in entries:
            nav+=f'<a class="{"selected" if active==label else ""}" href="{base+url}" {"aria-current=page" if active==label else ""}><i aria-hidden="true">{icons[i]}</i>{e(label)}</a>'
            i+=1
        nav+="</div>"
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self'; media-src 'self'; script-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'"><meta name="referrer" content="no-referrer">{seo.head(title,desc,path)}<link rel="icon" href="{base}logo.svg"><link rel="stylesheet" href="{base}style.css"></head><body><div class="layout"><aside class="sidebar"><a class="brand" href="{base}"><img src="{base}logo.svg" width="36" height="36" alt=""><div><b>Three.js</b><small>独立社区精选</small></div></a><nav aria-label="站点导航">{nav}</nav><div class="sidefoot">基于 AIHOT 的阅读结构<br>非 Three.js 官方网站</div></aside><main class="content">{body}<footer>独立资讯站 · 原始项目与图像归各作者 · <a href="{base}about/">信源与编辑原则</a> · <a href="https://github.com/KKKKhazix/AIHOT">AIHOT 开源项目</a></footer></main></div><script src="{base}search.js" defer></script></body></html>"""
def galleries(full=False):
    base=seo.BASE
    html='<section class="showcase"><div class="sectionhead"><div><h2>视觉案例</h2><p>官方示例 · 实际项目预览 · 非 AI 合成图</p></div><a href="'+base+'showcase/">全部案例 →</a></div><div class="gallery">'
    for idx,(slug,title,tag,desc) in enumerate(CASES if full else CASES[:3]):
        demo="https://threejs.org/examples/"+slug+".html"
        src="https://github.com/mrdoob/three.js/blob/dev/examples/"+slug+".html"
        pic=base+"media/"+slug+".jpg"
        video=Path("media/ocean-preview.mp4").is_file() and slug=="webgl_shaders_ocean"
        if video:
            preview=f'<video controls playsinline preload="none" poster="{pic}" width="640" height="400" aria-label="海洋着色器实际运行录屏"><source src="{base}media/ocean-preview.mp4" type="video/mp4"></video>'
        else:
            preview=f'<a class="picture" href="{demo}" rel="noopener noreferrer"><img src="{pic}" width="400" height="250" loading="lazy" alt="{e(title)} 官方示例截图"><span class="play">▷ 运行 Demo</span></a>'
        html+=f'<article class="case">{preview}<div class="casebody"><div class="meta">{e(tag)} · Three.js 官方示例</div><h3>{e(title)}</h3><p>{e(desc)}</p><div class="actions"><a href="{demo}" rel="noopener noreferrer">打开交互案例 ↗</a><a href="{src}" rel="noopener noreferrer">源码 ↗</a></div></div></article>'
    return html+"</div></section>"
def rows(items):
    days=defaultdict(list)
    for r in items: days[r["date"][:10]].append(r)
    out=""
    for day,records in days.items():
        out+=f'<section class="day"><div class="dayhead"><h2>{e(day)}</h2><span>{len(records)} 条动态</span></div>'
        for r in records:
            desc={"引擎 / 工具":"官方版本发布 · 查看更新日志与兼容性信息。","开源项目":"GitHub 仓库近期更新 · 检查 README、许可证与运行说明。","社区 / 作品":"社区来源 · 查看原文及作者展示。"} .get(r["category"],"查看原始资料。")
            out+=f'<article class="feedcard"><div class="meta"><span>{e(r["source"])}</span><time datetime="{e(r["date"],quote=True)}">{e(r["date"][11:16])} UTC</time><span class="category">{e(r["category"])}</span></div><h3><a href="{e(r["url"],quote=True)}" rel="noopener noreferrer">{e(r["title"])}</a></h3><p>{e(desc)}</p><a class="source" href="{e(r["url"],quote=True)}" rel="noopener noreferrer">原始出处 ↗</a></article>'
        out+="</section>"
    return out
def home(items,failed,url_ok,all_items=False):
    clean=[r for r in items if url_ok(r["url"])]
    releases=[r for r in clean if r["category"]=="引擎 / 工具"][:5]
    top='<section class="attention"><div class="sectionhead"><h2>近期关注</h2><a href="'+seo.BASE+'threejs-releases/">官方版本 →</a></div><ol>'+''.join(f'<li><span class="rank">{i+1:02}</span><a href="{e(r["url"],quote=True)}" rel="noopener noreferrer">{e(r["source"])} · {e(r["title"])}</a><time>{e(r["date"][:10])}</time></li>' for i,r in enumerate(releases))+'</ol><small>按发布时间选取官方发布，不代表热度排名。</small></section>'
    nav='<div class="tabs"><a class="active" href="'+seo.BASE+'">精选</a><a href="'+seo.BASE+'all/">全部</a><a href="'+seo.BASE+'showcase/">视觉案例</a><a href="'+seo.BASE+'topics/">主题</a></div>'
    now=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    header='<div class="heading"><div><h1>'+('全部 Three.js 动态' if all_items else '精选')+'</h1><p>Three.js 热点、开源项目与 WebGPU 创意案例</p></div><small>更新 '+e(now)+' · '+str(len(clean))+' 条信号</small></div>'+nav
    ad='<section class="sponsor" aria-label="赞助预留位"><span>赞助 / 01 · 广告位预留</span><b>为实时图形创作者留一个位置</b><small>未接入追踪脚本或付款流程</small></section>'
    search='<div class="searchbar"><label for="filter">搜索当前动态</label><input id="filter" type="search" placeholder="搜索 Three.js、WebGPU、项目名称…" maxlength="100"><span id="resultcount" aria-live="polite"></span></div>'
    content=header+(top+galleries()+social.section(clean).replace('href="social/"','href="'+seo.BASE+'social/"')+ad if not all_items else "")+search+rows(clean[:80])
    content+='<p class="notice">采集失败：'+e("、".join(failed) or "无")+' · 按来源时间排序，未做 AI 评分。</p>'
    return shell(seo.TITLE if not all_items else "全部 Three.js 动态 | Three.js",seo.DESCRIPTION,"all/" if all_items else "",content,"全部动态" if all_items else "精选")
def write(dest,items,failed,url_ok):
    for path,title,body,active in [
      ("all/","全部 Three.js 动态",None,"全部动态"),
      ("showcase/","Three.js 视觉案例与交互 Demo",'<div class="heading"><h1>视觉案例</h1></div>'+galleries(True),"视觉案例"),
      ("social/","Three.js 社交与设计发现",'<div class="heading"><h1>社交与设计发现</h1></div>'+social.section(items,True).replace('href="social/"','href="'+seo.BASE+'social/"'),"社交与设计"),
      ("topics/","Three.js 热点专题",'<div class="heading"><h1>主题</h1></div><div class="topicgrid">'+''.join(f'<a href="{seo.BASE+slug}/"><h2>{e(g["title"])}</h2><p>{e(g["intro"])}</p></a>' for slug,g in seo.GUIDES.items())+'</div>',"专题")]:
        folder=dest/path;folder.mkdir(exist_ok=True)
        (folder/"index.html").write_text(home(items,failed,url_ok,True) if body is None else shell(title,seo.DESCRIPTION,path,body,active),encoding="utf-8")
    import shutil
    shutil.copytree("media",dest/"media",dirs_exist_ok=True)
    shutil.copyfile("search.js",dest/"search.js")
