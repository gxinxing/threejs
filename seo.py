"""Editorial search landing pages; no model-generated keyword pages."""
from html import escape
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

BASE = "https://gxinxing.github.io/three-radar/"
BRAND = "Three Radar 三维雷达"
TITLE = BRAND + " — Three.js 热点、开源项目与 WebGPU 案例"
DESCRIPTION = "独立 Three.js 资讯雷达：追踪官方版本、GitHub 开源项目、WebGPU 与 TSL、创意编程和实时三维案例。提供原始出处，每六小时尝试更新。"
GUIDES = {
    "threejs-releases": {
        "title": "Three.js 最新版本与更新日志",
        "intro": "想知道 Three.js 最近发布了什么？这里追踪官方 GitHub Release 的稳定版本，按发布时间排序，并提供原始更新日志。预发行版本不计入本列表。",
        "sections": [
            ("怎样确认 Three.js 最新稳定版？","以官方 Releases 页面标记的稳定版本为准。下方列表是本站最近一次采集到的记录，不等同于实时 npm dist-tag。"),
            ("升级 Three.js 前要检查什么？","先锁定项目依赖版本，核对 Migration Guide 中跨版本的破坏性改动，再用自己的场景检查材质、灯光、后期处理和性能。"),
            ("如何确认版本变化？","查看官方 Release 的变更记录、对应提交及迁移指南；不要仅根据版本号判断是否需要升级。")],
        "links": [("官方 Releases","https://github.com/mrdoob/three.js/releases"),("Migration Guide","https://github.com/mrdoob/three.js/wiki/Migration-Guide")],
        "match": lambda r: r["source"]=="Three.js",
    },
    "threejs-open-source": {
        "title": "Three.js 开源项目与 GitHub 源码",
        "intro": "寻找可以学习和复现的 Three.js 开源项目？本站从 GitHub 的 threejs 主题中发现近期更新、至少获得 10 星的仓库。星数门槛仅用于初筛，并不代表质量排名。",
        "sections": [
            ("怎样判断 Three.js 案例是否适合复现？","检查 README、许可证、依赖锁文件、运行命令和示例资源。先在隔离环境运行；不执行来历不明的安装脚本。"),
            ("GitHub 仓库公开就可以商用吗？","不能一概而论。公开可读不等于获得商业使用许可，具体以仓库许可证及素材授权为准。"),
            ("Three.js 与 React Three Fiber 有什么关系？","React Three Fiber 是 Three.js 的 React 渲染器。React 项目可采用声明式组件组织场景；不依赖 React 的项目可直接使用 Three.js。")],
        "links": [("GitHub threejs 主题","https://github.com/topics/threejs"),("React Three Fiber","https://github.com/pmndrs/react-three-fiber"),("官方示例","https://threejs.org/examples/")],
        "match": lambda r: r["category"]=="开源项目",
    },
    "webgpu-tsl": {
        "title": "Three.js WebGPU 与 TSL 开发案例",
        "intro": "WebGPU 是现代浏览器图形与计算 API；Three.js 提供 WebGPURenderer，TSL（Three.js Shading Language）用于以节点方式组织着色逻辑。是否能运行具体案例，取决于浏览器、设备和项目本身。",
        "sections": [
            ("WebGPU 和 WebGL 有什么区别？","WebGPU 提供现代 GPU 图形与计算接口；WebGL 是基于 OpenGL ES 的浏览器图形 API。两者的资源管理与编程模型不同，不能直接假设性能提升幅度。"),
            ("Three.js TSL 是什么？","TSL 将着色逻辑组织成节点表达式。学习时优先阅读官方文档和实际示例，核对当前使用的 Three.js 版本。"),
            ("WebGPU 项目如何测试？","检查浏览器及设备支持、HTTPS 安全上下文、GPU 适配器、着色器编译错误和实际帧时间；是否存在 WebGL 回退由项目实现决定。")],
        "links": [("Three.js 官方示例","https://threejs.org/examples/"),("TSL 文档","https://github.com/mrdoob/three.js/wiki/Three.js-Shading-Language"),("WebGPU 规范","https://www.w3.org/TR/webgpu/")],
        "match": lambda r: any(k in r["title"].lower() for k in ("webgpu","tsl","wgsl")),
    },
    "threejs-creative-coding": {
        "title": "Three.js 创意编程、Shader 与三维网页案例",
        "intro": "面向设计师与创意开发者，发现 Three.js 社区中的实时图形、交互网页、材质、粒子与动画作品。这里提供发现线索，不宣称每个作品均已运行或开源。",
        "sections": [
            ("在哪里找 Three.js 创意案例？","官方 Examples、Three.js Forum 的作品展示及 Codrops 都是适合探索的入口。可先关注视觉效果，再核查实现代码和素材授权。"),
            ("怎样从参考案例学习 Shader？","先拆解几何、坐标、光照和颜色变化，再尝试最小场景；记录设备和帧时间，避免把未经测试的效果当成生产可用组件。"),
            ("设计师如何评价一个三维网页？","观察构图、动效节奏、交互反馈、移动端可读性及性能；确认鼠标与触摸操作、加载状态及无障碍替代方式。")],
        "links": [("Three.js Forum","https://discourse.threejs.org/"),("Codrops","https://tympanus.net/codrops/"),("Three.js Examples","https://threejs.org/examples/")],
        "match": lambda r: r["category"]=="社区 / 作品",
    },
}
def nav():
    links = ['<a href="'+BASE+'">首页</a>']
    links.extend('<a href="'+BASE+k+'/">'+escape(v["title"])+'</a>' for k,v in GUIDES.items())
    links.append('<a href="'+BASE+'about/">关于与信源</a>')
    return '<nav aria-label="专题导航">'+''.join(links)+'</nav>'
def head(title, desc, path):
    canonical=BASE+path
    return f'<title>{escape(title)}</title><meta name="description" content="{escape(desc,quote=True)}"><link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(desc,quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="{BRAND}"><meta name="robots" content="index,follow,max-snippet:-1">'
def page(title,desc,path,body):
    return f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'self\'; img-src \'self\'; base-uri \'none\'; form-action \'none\'; object-src \'none\'"><meta name="referrer" content="no-referrer">{head(title+" | "+BRAND,desc,path)}<link rel="icon" href="{BASE}logo.svg"><link rel="stylesheet" href="{BASE}style.css"></head><body><main><header><a href="{BASE}"><img src="{BASE}logo.svg" alt="Three Radar" width="52" height="52"></a><div><b>{BRAND}</b><small>INDEPENDENT WEB GRAPHICS INTELLIGENCE</small></div></header>{nav()}<section class="hero"><p class="kicker">FIELD GUIDE / 专题</p><h1 class="guide-title">{escape(title)}</h1><p>{escape(desc)}</p></section>{body}<footer>独立资讯站 · 非 Three.js 官方网站 · <a href="{BASE}about/">编辑原则与信源</a></footer></main></body></html>'
def write_pages(dest,items,failed,url_ok):
    for slug,g in GUIDES.items():
        body=''.join('<section><h2>'+escape(q)+'</h2><p>'+escape(a)+'</p></section>' for q,a in g["sections"])
        body+='<section><h2>原始资料与官方入口</h2><ul>'+''.join('<li><a rel="noopener noreferrer" href="'+escape(u,quote=True)+'">'+escape(n)+'</a></li>' for n,u in g["links"])+'</ul></section>'
        rows=[r for r in items if g["match"](r) and url_ok(r["url"])]
        body+='<section><h2>近期资讯与项目</h2><p>按来源发布时间或仓库更新时间排序；不代表实时热度或已完成运行验证。</p>'
        body+=''.join(f'<article><div class="meta">{escape(r["source"])} <time datetime="{escape(r["date"],quote=True)}">{escape(r["date"][:10])}</time></div><a href="{escape(r["url"],quote=True)}" rel="noopener noreferrer">{escape(r["title"])}</a></article>' for r in rows[:30]) or '<p>本轮未取得匹配记录，请查看上方原始资料。</p>'
        body+='</section>'
        path=dest/slug
        path.mkdir(exist_ok=True)
        (path/"index.html").write_text(page(g["title"],g["intro"],slug+"/",body),encoding="utf-8")
    about='<section><h2>编辑与更新原则</h2><p>本站使用公开 API 与 RSS 采集标题、仓库描述、来源和日期。定时工作流每六小时尝试更新，不保证所有来源实时可用。当前版本不使用 AI 摘要、热度评分或第三方广告脚本，不转载全文。</p><p>项目发现依据 GitHub threejs 主题及星数门槛，不构成推荐、许可证核验或可运行性保证。资讯原文及版权归原作者。</p></section><section><h2>信源与反馈</h2><p>主要来源为 Three.js 及生态工具的官方 GitHub Releases、Three.js Forum 和 Codrops RSS。欢迎在 <a href="https://github.com/gxinxing/three-radar/issues">GitHub Issues</a> 提交纠错、信源建议或版权反馈。</p><p>本轮采集失败：'+escape("、".join(failed) or "无")+'</p></section>'
    (dest/"about").mkdir(exist_ok=True)
    (dest/"about"/"index.html").write_text(page("关于 Three Radar 三维雷达","Three Radar 是独立的 Three.js 与浏览器实时图形资讯索引，为设计师和开发者提供原始出处。","about/",about),encoding="utf-8")
    root=Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in ["",*[k+"/" for k in GUIDES],"about/"]:
        SubElement(SubElement(root,"url"),"loc").text=BASE+path
    (dest/"sitemap.xml").write_bytes(tostring(root,encoding="utf-8",xml_declaration=True))
