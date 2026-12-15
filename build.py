from html import escape
import json
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

ROOT = Path(__file__).resolve().parent
DEFAULT = "en"
BASE = "https://xiaozhong007.github.io/little-ruler-site/"
FILES = {"home": "", "help": "support.html", "privacy": "privacy.html"}
ISSUES = "https://github.com/xiaozhong007/little-ruler-site/issues/new"
GITHUB_PRIVACY = "https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement"
GLYPHS = {
    "globe": '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
    "arrow": '<path d="M4 12h15m-6-6 6 6-6 6"/>',
    "chevron": '<path d="m7 10 5 5 5-5"/>',
    "measure": '<path d="M4 8V4h4m8 0h4v4m0 8v4h-4m-8 0H4v-4m8-9v10m-3-8 3-3 3 3"/>',
    "curve": '<path d="M3 4v16h18M6 15l5-5 4 2 5-6"/>',
    "lock": '<rect x="5" y="10" width="14" height="11" rx="3"/><path d="M8 10V7a4 4 0 0 1 8 0v3m-4 5v2"/>',
}


def glyph(name):
    return f'<svg aria-hidden="true" class="glyph {name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{GLYPHS[name]}</svg>'


def route(lang, page):
    prefix = "" if lang == DEFAULT else f"{lang}/"
    return prefix + FILES[page]


def href(lang, page):
    return BASE + route(lang, page)


def content(tag, value):
    return f"<{tag}>{escape(value)}</{tag}>"


def link(url, value):
    return f'<a href="{url}">{escape(value)}</a>'


def metadata(lang, page, data, locales):
    title = data["hero"] if page == "home" else data[page]
    title = escape(f'{title} · {data["brand"]}' + (" | iPhone · iPad" if page == "home" else ""))
    description = escape({"home": data["intro"], "help": " ".join(data["steps"][:2]), "privacy": data["policies"][0][1]}[page])
    canonical = href(lang, page)
    alternates = "".join(f'<link rel="alternate" hreflang="{other}" href="{href(other, page)}">' for other in locales)
    default = f'<link rel="alternate" hreflang="x-default" href="{href(DEFAULT, page)}">'
    application = {"@context":"https://schema.org","@type":"MobileApplication","name":data["brand"],"description":data["intro"],"url":canonical,"inLanguage":lang,"image":BASE+"icon.png","operatingSystem":"iOS 17+, iPadOS 17+","applicationCategory":"LifestyleApplication"}
    structured = '<script type="application/ld+json">'+json.dumps(application, ensure_ascii=False).replace("<","\\u003c")+'</script>' if page == "home" else ""
    return f'''<title>{title}</title><meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">{alternates}{default}
<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE}growth.webp">{structured}'''


def navigation(lang, page, data, locales, assets):
    options = "".join(f'<a lang="{other}" dir="auto" hreflang="{other}" href="{href(other,page)}"'+(' aria-current="page"' if other == lang else '')+f'>{escape(item["name"])}</a>' for other, item in locales.items())
    switcher = f'<details class="languages"><summary aria-label="{escape(data["language"])}">{glyph("globe")}<span>{escape(data["name"])}</span>{glyph("chevron")}</summary><div class="options">{options}</div></details>'
    brand = f'<a class="brand" href="{href(lang,"home")}"><img src="{assets}icon.png" alt="" width="40" height="40">{escape(data["brand"])}</a>'
    return f'<header>{brand}<nav>{link(href(lang,"help"),data["help"])}{switcher}</nav></header>'


def home(lang, data, assets):
    title = content("h1",data["hero"])
    intro = content("p",data["intro"])
    cta = f'<a class="button" href="{href(lang,"help")}">{escape(data["cta"])}{glyph("arrow")}</a>'
    art = f'<div class="picture"><img fetchpriority="high" src="{assets}growth.webp" width="960" height="720" alt=""></div>'
    hero = f'<section class="hero"><div class="hero-copy">{title}{intro}{cta}</div>{art}</section>'
    cards = "".join(f'<article><i>{glyph(icon)}</i><div>{content("h3",head)}{content("p",body)}</div></article>' for icon,(head,body) in zip(("measure","curve","lock"),data["features"]))
    preview = f'<div class="preview"><img loading="lazy" src="{assets}journal/{lang}.webp" width="440" height="956" alt="{escape(data["screenshot"])}"></div>'
    return f'<main>{hero}<section class="journal">{preview}<div class="journal-copy">{content("h2",data["journal"])}{cards}</div></section></main>'


def section(pair):
    heading, body = pair
    return f'<section>{content("h2",heading)}{content("p",body)}</section>'


def measurement_video(lang, data, assets):
    guide = f"{assets}guide/"
    label = escape(data["cta"])
    language_name = escape(data["name"])
    return f'''<video class="measure-film" controls playsinline preload="none" aria-label="{label}" poster="{guide}measure.webp" width="864" height="464">
<source src="{guide}measure.mp4" type="video/mp4">
<track kind="captions" srclang="{lang}" label="{language_name}" src="{guide}{lang}.vtt">
<a href="{guide}measure.mp4">{label}</a></video>'''


def document(lang, page, data, assets):
    title = content("h1",data[page])
    if page == "privacy":
        sections = "".join(section(pair) for pair in data["policies"])
        return f'<main class="document">{title}{sections}<p>{link(GITHUB_PRIVACY,data["githubPrivacy"])} · {link(href(lang,"help"),data["help"])}</p></main>'
    steps = "".join(content("li",step) for step in data["steps"])
    instructions = content("h2",data["stepsTitle"])+measurement_video(lang,data,assets)+f'<ol>{steps}</ol>'
    heading, label, reminder = data["contact"]
    contact = content("h2",heading)+f'<p>{link(ISSUES,label)}</p>'+content("p",reminder)
    return f'<main class="document">{title}<section>{instructions}</section>{section(data["wallPhoto"])}{section(data["troubleshooting"])}{section(data["records"])}<section>{contact}</section></main>'


def render(lang, page, data, locales):
    assets = "./" if lang == DEFAULT else "../"
    nav = navigation(lang,page,data,locales,assets)
    body = home(lang,data,assets) if page == "home" else document(lang,page,data,assets)
    footer = f'<footer><div><strong>{escape(data["brand"])}</strong><span dir="ltr">iPhone · iPad</span></div><div>{link(href(lang,"help"),data["help"])}{link(href(lang,"privacy"),data["privacy"])}</div></footer>'
    return f'''<!doctype html>
<html lang="{lang}" dir="{data["dir"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{metadata(lang,page,data,locales)}
<link rel="icon" href="{assets}icon.png"><link rel="stylesheet" href="{assets}style.css"></head>
<body>{nav}{body}{footer}</body></html>
'''


def preserve_english_links():
    directory = ROOT / DEFAULT
    directory.mkdir(exist_ok=True)
    for page, filename in FILES.items():
        target = href(DEFAULT, page)
        alias = directory / (filename or "index.html")
        alias.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Little Ruler</title><link rel="canonical" href="{target}">
<meta http-equiv="refresh" content="0; url={target}"></head>
<body><a href="{target}">Little Ruler</a></body></html>''')


def build():
    locales = {path.stem:json.loads(path.read_text()) for path in sorted((ROOT/"locales").glob("*.json"))}
    if DEFAULT not in locales:
        raise ValueError("Missing default language")
    sitemap = Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for lang,data in locales.items():
        for page in FILES:
            target = ROOT/route(lang,page)
            if page == "home":
                target = target/"index.html"
            target.parent.mkdir(exist_ok=True)
            target.write_text(render(lang,page,data,locales))
            SubElement(SubElement(sitemap,"url"),"loc").text = href(lang,page)
    preserve_english_links()
    (ROOT/"sitemap.xml").write_bytes(tostring(sitemap,encoding="utf-8",xml_declaration=True))


if __name__ == "__main__":
    build()
