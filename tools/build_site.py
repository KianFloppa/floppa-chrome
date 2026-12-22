#!/usr/bin/env python3
"""Builds the Floppa Chrome website (https://floppachrome.pages.dev) into updates/.

Everything on the site comes from the app's own data, so it can't go stale:
  - the boosts on /features/ are read from src/boosts.rs (name, description, category, recommended, warning, policies)
  - version, date, SHA-256 and size come from updates/version.json and updates/FloppaChrome.exe
  - the patch notes come from updates/changelog.json (written by release.sh)
It also writes sitemap.xml (lastmod = the day a page really changed, kept in tools/site_lastmod.json),
robots.txt, llms.txt, feed.xml, security.txt, 404.html and the share picture assets/og.png.
Page scripts and the stylesheet are copied from tools/site/ into updates/assets/.

Never moves /version.json or /FloppaChrome.exe: every installed copy updates itself from those two addresses.
Contact: the site points to the contact page on floppaland.com and the legal imprint (both list the address).
Usage: python3 tools/build_site.py   (release.sh runs it)
"""
import datetime
import hashlib
import html
import io
import json
import pathlib
import re
import zoneinfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "updates"
SRC = ROOT / "tools" / "site"
HOST = "https://floppachrome.pages.dev"
GITHUB = "https://github.com/KianFloppa/floppa-chrome"
PATREON = "https://www.patreon.com/c/kianfloppa"
IMPRINT = "https://mein.online-impressum.de/kianfloppa/"
CONTACT = "https://floppaland.com/contact/"
DISCORD = "https://discord.gg/eMkAEEGpPB"
BING = "9A0A752A0233CA00ADC194C65C154B3F"  # same Bing Webmaster code on every KianFloppa site (INDEXING.md)
INDEXNOW_KEY = "5f0b8c1e93a64d2c8e7a41b6d0f3c972"
TODAY = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Berlin")).date()
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

e = html.escape


# Platform icons in the download buttons (2026-12-22, Kian's pick): Windows (Devicon, MIT), Tux (Simple Icons, CC0). Styled by svg.osi in site.css.
WIN_SVG = '<svg class="osi" viewBox="0 0 128 128" aria-hidden="true"><path d="M67.328 67.331h60.669V128H67.328zm-67.325 0h60.669V128H.003zM67.328 0h60.669v60.669H67.328zM.003 0h60.669v60.669H.003z"/></svg>'
TUX_SVG = '<svg class="osi" viewBox="0 0 24 24" aria-hidden="true"><path d="M12.504 0c-.155 0-.315.008-.48.021-4.226.333-3.105 4.807-3.17 6.298-.076 1.092-.3 1.953-1.05 3.02-.885 1.051-2.127 2.75-2.716 4.521-.278.832-.41 1.684-.287 2.489a.424.424 0 00-.11.135c-.26.268-.45.6-.663.839-.199.199-.485.267-.797.4-.313.136-.658.269-.864.68-.09.189-.136.394-.132.602 0 .199.027.4.055.536.058.399.116.728.04.97-.249.68-.28 1.145-.106 1.484.174.334.535.47.94.601.81.2 1.91.135 2.774.6.926.466 1.866.67 2.616.47.526-.116.97-.464 1.208-.946.587-.003 1.23-.269 2.26-.334.699-.058 1.574.267 2.577.2.025.134.063.198.114.333l.003.003c.391.778 1.113 1.132 1.884 1.071.771-.06 1.592-.536 2.257-1.306.631-.765 1.683-1.084 2.378-1.503.348-.199.629-.469.649-.853.023-.4-.2-.811-.714-1.376v-.097l-.003-.003c-.17-.2-.25-.535-.338-.926-.085-.401-.182-.786-.492-1.046h-.003c-.059-.054-.123-.067-.188-.135a.357.357 0 00-.19-.064c.431-1.278.264-2.55-.173-3.694-.533-1.41-1.465-2.638-2.175-3.483-.796-1.005-1.576-1.957-1.56-3.368.026-2.152.236-6.133-3.544-6.139zm.529 3.405h.013c.213 0 .396.062.584.198.19.135.33.332.438.533.105.259.158.459.166.724 0-.02.006-.04.006-.06v.105a.086.086 0 01-.004-.021l-.004-.024a1.807 1.807 0 01-.15.706.953.953 0 01-.213.335.71.71 0 00-.088-.042c-.104-.045-.198-.064-.284-.133a1.312 1.312 0 00-.22-.066c.05-.06.146-.133.183-.198.053-.128.082-.264.088-.402v-.02a1.21 1.21 0 00-.061-.4c-.045-.134-.101-.2-.183-.333-.084-.066-.167-.132-.267-.132h-.016c-.093 0-.176.03-.262.132a.8.8 0 00-.205.334 1.18 1.18 0 00-.09.4v.019c.002.089.008.179.02.267-.193-.067-.438-.135-.607-.202a1.635 1.635 0 01-.018-.2v-.02a1.772 1.772 0 01.15-.768c.082-.22.232-.406.43-.533a.985.985 0 01.594-.2zm-2.962.059h.036c.142 0 .27.048.399.135.146.129.264.288.344.465.09.199.14.4.153.667v.004c.007.134.006.2-.002.266v.08c-.03.007-.056.018-.083.024-.152.055-.274.135-.393.2.012-.09.013-.18.003-.267v-.015c-.012-.133-.04-.2-.082-.333a.613.613 0 00-.166-.267.248.248 0 00-.183-.064h-.021c-.071.006-.13.04-.186.132a.552.552 0 00-.12.27.944.944 0 00-.023.33v.015c.012.135.037.2.08.334.046.134.098.2.166.268.01.009.02.018.034.024-.07.057-.117.07-.176.136a.304.304 0 01-.131.068 2.62 2.62 0 01-.275-.402 1.772 1.772 0 01-.155-.667 1.759 1.759 0 01.08-.668 1.43 1.43 0 01.283-.535c.128-.133.26-.2.418-.2zm1.37 1.706c.332 0 .733.065 1.216.399.293.2.523.269 1.052.468h.003c.255.136.405.266.478.399v-.131a.571.571 0 01.016.47c-.123.31-.516.643-1.063.842v.002c-.268.135-.501.333-.775.465-.276.135-.588.292-1.012.267a1.139 1.139 0 01-.448-.067 3.566 3.566 0 01-.322-.198c-.195-.135-.363-.332-.612-.465v-.005h-.005c-.4-.246-.616-.512-.686-.71-.07-.268-.005-.47.193-.6.224-.135.38-.271.483-.336.104-.074.143-.102.176-.131h.002v-.003c.169-.202.436-.47.839-.601.139-.036.294-.065.466-.065zm2.8 2.142c.358 1.417 1.196 3.475 1.735 4.473.286.534.855 1.659 1.102 3.024.156-.005.33.018.513.064.646-1.671-.546-3.467-1.089-3.966-.22-.2-.232-.335-.123-.335.59.534 1.365 1.572 1.646 2.757.13.535.16 1.104.021 1.67.067.028.135.06.205.067 1.032.534 1.413.938 1.23 1.537v-.043c-.06-.003-.12 0-.18 0h-.016c.151-.467-.182-.825-1.065-1.224-.915-.4-1.646-.336-1.77.465-.008.043-.013.066-.018.135-.068.023-.139.053-.209.064-.43.268-.662.669-.793 1.187-.13.533-.17 1.156-.205 1.869v.003c-.02.334-.17.838-.319 1.35-1.5 1.072-3.58 1.538-5.348.334a2.645 2.645 0 00-.402-.533 1.45 1.45 0 00-.275-.333c.182 0 .338-.03.465-.067a.615.615 0 00.314-.334c.108-.267 0-.697-.345-1.163-.345-.467-.931-.995-1.788-1.521-.63-.4-.986-.87-1.15-1.396-.165-.534-.143-1.085-.015-1.645.245-1.07.873-2.11 1.274-2.763.107-.065.037.135-.408.974-.396.751-1.14 2.497-.122 3.854a8.123 8.123 0 01.647-2.876c.564-1.278 1.743-3.504 1.836-5.268.048.036.217.135.289.202.218.133.38.333.59.465.21.201.477.335.876.335.039.003.075.006.11.006.412 0 .73-.134.997-.268.29-.134.52-.334.74-.4h.005c.467-.135.835-.402 1.044-.7zm2.185 8.958c.037.6.343 1.245.882 1.377.588.134 1.434-.333 1.791-.765l.211-.01c.315-.007.577.01.847.268l.003.003c.208.199.305.53.391.876.085.4.154.78.409 1.066.486.527.645.906.636 1.14l.003-.007v.018l-.003-.012c-.015.262-.185.396-.498.595-.63.401-1.746.712-2.457 1.57-.618.737-1.37 1.14-2.036 1.191-.664.053-1.237-.2-1.574-.898l-.005-.003c-.21-.4-.12-1.025.056-1.69.176-.668.428-1.344.463-1.897.037-.714.076-1.335.195-1.814.12-.465.308-.797.641-.984l.045-.022zm-10.814.049h.01c.053 0 .105.005.157.014.376.055.706.333 1.023.752l.91 1.664.003.003c.243.533.754 1.064 1.189 1.637.434.598.77 1.131.729 1.57v.006c-.057.744-.48 1.148-1.125 1.294-.645.135-1.52.002-2.395-.464-.968-.536-2.118-.469-2.857-.602-.369-.066-.61-.2-.723-.4-.11-.2-.113-.602.123-1.23v-.004l.002-.003c.117-.334.03-.752-.027-1.118-.055-.401-.083-.71.043-.94.16-.334.396-.4.69-.533.294-.135.64-.202.915-.47h.002v-.002c.256-.268.445-.601.668-.838.19-.201.38-.336.663-.336zm7.159-9.074c-.435.201-.945.535-1.488.535-.542 0-.97-.267-1.28-.466-.154-.134-.28-.268-.373-.335-.164-.134-.144-.333-.074-.333.109.016.129.134.199.2.096.066.215.2.36.333.292.2.68.467 1.167.467.485 0 1.053-.267 1.398-.466.195-.135.445-.334.648-.467.156-.136.149-.267.279-.267.128.016.034.134-.147.332a8.097 8.097 0 01-.69.468zm-1.082-1.583V5.64c-.006-.02.013-.042.029-.05.074-.043.18-.027.26.004.063 0 .16.067.15.135-.006.049-.085.066-.135.066-.055 0-.092-.043-.141-.068-.052-.018-.146-.008-.163-.065zm-.551 0c-.02.058-.113.049-.166.066-.047.025-.086.068-.14.068-.05 0-.13-.02-.136-.068-.01-.066.088-.133.15-.133.08-.031.184-.047.259-.005.019.009.036.03.03.05v.02h.003z"/></svg>'

def nice_date(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


# ---------------------------------------------------------------- data from the app

def rust_str(s):
    return s.replace('\\"', '"').replace("\\\\", "\\")


def boosts():
    src = (ROOT / "src" / "boosts.rs").read_text(encoding="utf-8")
    out = []
    pat = (r'Boost \{\s*id: "([^"]+)",\s*name: "((?:[^"\\]|\\.)*)",\s*desc: "((?:[^"\\]|\\.)*)",\s*cat: Cat::(\w+),\s*'
           r'recommended: (true|false),\s*warning: (None|Some\("((?:[^"\\]|\\.)*)"\)),\s*writes: &\[(.*?)\],\s*\}')
    for m in re.finditer(pat, src, re.S):
        w = m.group(8)
        pols = re.findall(r'pol\("([^"]+)"', w)
        pols += [f"Windows: chrome.exe {n}" for n in re.findall(r'key: IFEO_CHROME, name: "([^"]+)"', w)]
        if "UBOL_KEY" in w:
            pols.append("uBlock Origin Lite install entry (not a policy)")
        out.append({"id": m.group(1), "name": rust_str(m.group(2)), "desc": rust_str(m.group(3)), "cat": m.group(4),
                    "rec": m.group(5) == "true", "warn": rust_str(m.group(7) or ""), "policies": pols})
    assert out, "no boosts parsed from src/boosts.rs"
    return out


BOOSTS = boosts()
NOT_RECOMMENDED = re.findall(r'"([a-z_]+)"', re.search(r"pub const NOT_RECOMMENDED: &\[&str\] = &\[(.*?)\];", (ROOT / "src" / "boosts.rs").read_text(encoding="utf-8")).group(1))
VERSION = json.loads((OUT / "version.json").read_text(encoding="utf-8"))
LOG = json.loads((OUT / "changelog.json").read_text(encoding="utf-8"))
EXE_MB = (OUT / "FloppaChrome.exe").stat().st_size / 1_000_000
N = len(BOOSTS)
N_REC = sum(b["rec"] for b in BOOSTS)
VER = VERSION["version"]
UPDATED = nice_date(VERSION.get("date") or LOG[0]["date"])
SIZE = f"{EXE_MB:.1f} MB"


def asset_v(name):
    """cache-busting ?v= from the file's content"""
    return hashlib.sha256((OUT / "assets" / name).read_bytes()).hexdigest()[:10]


# ---------------------------------------------------------------- page frame

NAV = [("/features/", "Features"), ("/safety/", "Safety"), ("/patch-notes/", "Patch notes"), ("/stats/", "Stats")]


def header(path):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if path == h else ""}>{t}</a>' for h, t in NAV)
    dl_cur = ' aria-current="page"' if path == "/download/" else ""
    return f"""<header class="top"><div class="wrap">
<a class="brand" href="/"><img src="/icon.png" alt="" width="32" height="32">FLOPPA <span>CHROME</span></a>
<nav aria-label="Main">{links}</nav>
<a class="top-dl" href="/download/"{dl_cur}>Download</a>
</div></header>"""


FOOTER = f"""<footer class="foot"><div class="wrap">
<div id="kf-footer" data-by="Made by" data-links="Legal imprint|{IMPRINT};Privacy|/privacy/;Terms|/legal/;Source code|{GITHUB}" data-note="Only official download: floppachrome.pages.dev. Not affiliated with Google."></div>
</div></footer>
<script src="/assets/kf-footer.js?v={asset_v('kf-footer.js')}" defer></script>"""   # 2026-12-14 (Kian): the short shared footer; the other sites are one click away through @KianFloppa


def breadcrumbs(path, name):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Floppa Chrome", "item": HOST + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": HOST + path}]}


PAGES = {}  # path -> html


def page(path, title, desc, main, crumb=None, ld=None, scripts=(), noindex=False, extra_head=""):
    assert len(title) <= 70, title
    assert 50 <= len(desc) <= 160, (path, len(desc))
    canonical = HOST + path
    lds = list(ld or [])
    if crumb:
        lds.append(breadcrumbs(path, crumb))
    ld_html = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in lds)
    js = "".join(f'<script src="/assets/{s}?v={asset_v(s)}" defer></script>\n' for s in scripts)
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    PAGES[path] = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Floppa Chrome">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{HOST}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Floppa Chrome: Google Chrome, without the tracking">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1a1d21">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="alternate" type="application/rss+xml" title="Floppa Chrome patch notes" href="/feed.xml">
<link rel="preload" href="/fonts/chakra-petch-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/atkinson-hyperlegible-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={asset_v('site.css')}">
<link rel="stylesheet" href="/assets/kf-footer.css?v={asset_v('kf-footer.css')}">
{extra_head}{ld_html}<script src="/assets/live.js?v={asset_v('live.js')}" defer></script>
{js}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{header(path)}
<main id="main">
{main}
</main>
{FOOTER}
</body>
</html>
"""


# ---------------------------------------------------------------- pages

AUTHOR = {"@type": "Person", "name": "KianFloppa", "url": "https://kianfloppa.pages.dev/"}
APP_DESC = f"Free, open-source Windows app that makes Google Chrome more private and faster with Chrome's own settings: {N} switches, every one reversible."
APP_LD = {
    "@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Floppa Chrome",
    "description": APP_DESC,
    "applicationCategory": "UtilitiesApplication", "operatingSystem": "Windows 10, Windows 11", "softwareVersion": VER,
    "datePublished": "2026-12-12", "dateModified": VERSION.get("date", ""), "downloadUrl": HOST + "/download/",
    "fileSize": SIZE, "license": "https://opensource.org/license/mit", "isAccessibleForFree": True,
    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}, "author": AUTHOR,
    "url": HOST + "/", "image": HOST + "/assets/og.png", "sameAs": [GITHUB],
}
SITE_LD = {"@context": "https://schema.org", "@type": "WebSite", "name": "Floppa Chrome", "url": HOST + "/", "author": AUTHOR}

MOCK_ROWS = ["Usage and crash reports off", "Visited-page data off", "No AI training on your data", "Feature tests: security fixes only",
             "uBlock Origin Lite adblocker", "Chrome fully closes", "Promotions and shopping off", "Surveys and feedback off"]


def home():
    rows = "".join(f'<li><span class="switch"></span><span class="row-name">{e(r)}<span class="row-state">Can be switched on</span></span></li>' for r in MOCK_ROWS)
    main = f"""<div class="wrap hero">
<div class="hero-text">
<p class="kind">Settings app for Google Chrome</p>
<h1>Google Chrome, without the tracking.</h1>
<p class="lede">Floppa Chrome switches off Google's usage reports, AI training on your data, feature tests, promotions and background running, and adds a real adblocker. It uses only Chrome's own official settings, so your Google sync, Netflix and all your extensions keep working. {N} switches, and every one can be switched back.</p>
<div class="hero-cta"><a class="btn-dl" href="/download/">{WIN_SVG}Download for Windows</a> <a class="btn-src" href="{GITHUB}" rel="noopener"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>Source code</a></div>
<div class="open"><span>Open source, MIT license</span><span>No account, no ads</span><span>Every change reversible</span></div>
<p class="meta">Version {VER}, updated {UPDATED}. A small settings app for the Google Chrome you already have, on Windows 10 and 11. Not a new browser.</p>
</div>
<div class="app" aria-label="Preview of the Floppa Chrome app">
<div class="app-bar"><img src="/icon.png" alt="" width="18" height="18">Floppa Chrome</div>
<ul class="app-rows" id="rows">{rows}</ul>
<div class="app-foot"><div class="bar"><i id="bar"></i></div><div class="bar-label" id="bar-label">0 of 8 recommended boosts on</div></div>
</div>
</div>
<div class="wrap"><div class="which">
<h2>Which one do you need?</h2>
<div class="which-grid">
<div class="which-card here"><p class="which-tag">This site</p><b>Floppa Chrome</b><span class="which-what">A small app that changes settings in your Google Chrome</span><p>You keep using Google Chrome. Floppa Chrome only switches off tracking, AI training, promotions and background running, and adds an adblocker. Google sync, sign-in and Netflix keep working. Nothing new to get used to.</p><a class="btn-dl" href="/download/">Download Floppa Chrome</a></div>
<div class="which-card"><p class="which-tag">Separate app</p><b>Floppa Browser</b><span class="which-what">A complete web browser of its own</span><p>It replaces Chrome instead of changing it: built on ungoogled-chromium, with Google taken out of the code itself. No Google sign-in or sync, so pick it if you want to leave Google behind.</p><a class="btn-line" href="https://floppabrowser.pages.dev" rel="noopener">Floppa Browser</a></div>
</div></div></div>
<div class="wrap"><div class="facts">
<a class="fact" href="/features/"><b>Every switch reversible</b><span>{N} switches, {N_REC} recommended with one click. The old value is saved first, and "Undo all" puts Chrome back exactly how it was.</span></a>
<a class="fact" href="/safety/"><b>Nothing you use breaks</b><span>Google sync, sign-in, Netflix and Spotify, Safe Browsing and your extensions are never touched.</span></a>
<a class="fact" href="/patch-notes/"><b>Updates itself</b><span>It checks for a new version when it starts and every 30 minutes, installs it and restarts (you can switch that off). {len(LOG)} {"version" if len(LOG) == 1 else "versions"} so far.</span></a>
</div></div>
<div class="wrap"><div class="support">
<p><b>Free, no ads, no account.</b> Made by KianFloppa. Support on Patreon means more time for Floppa Chrome and my other game projects and content.</p>
<a class="btn-line" href="{PATREON}" rel="noopener">Support on Patreon</a>
</div></div>"""
    page("/", "Floppa Chrome: Google Chrome without the tracking", APP_DESC,
         main, ld=[SITE_LD, APP_LD], scripts=["home.js"],
         extra_head=f'<meta name="msvalidate.01" content="{BING}">\n')


def download():
    main = f"""<div class="wrap narrow">
<h1>Download Floppa Chrome</h1>
<div class="dl-card">
<a class="btn-dl" href="/FloppaChrome.exe" download>{WIN_SVG}Download FloppaChrome.exe</a>
<p class="meta">Version {VER}, {SIZE}, updated {UPDATED}. For Windows 10 and 11 (64-bit) with Google Chrome. One file, no installer: start it and it updates itself.</p>
</div>
<div class="warn">
<h2>Expect a virus warning and an admin prompt</h2>
<p>Floppa Chrome changes Chrome's settings in a protected part of Windows, and it isn't code-signed yet, because a signing certificate costs money every year. Your browser, Windows SmartScreen and some antivirus programs may flag it because of that. It's a false alarm, and all of the code is <a href="{GITHUB}" rel="noopener">public on GitHub</a>.</p>
<ol class="steps">
<li>Your browser says the file isn't commonly downloaded: choose <b>Keep</b>.</li>
<li>Windows says <b>Windows protected your PC</b>: click <b>More info</b>, then <b>Run anyway</b>.</li>
<li>Windows asks whether the app may make changes: click <b>Yes</b>.</li>
</ol>
</div>
<h2 class="sub">After you start it</h2>
<ol class="steps">
<li>Click <b>Apply recommended</b>, or pick switches one by one.</li>
<li>Most settings work right away. To be sure, open <code>chrome://policy</code> in Chrome and click <b>Reload policies</b>, or restart Chrome.</li>
<li>Chrome asks once whether to enable uBlock Origin Lite: click <b>Enable extension</b>.</li>
<li>Chrome's menu now says <b>Managed by your organization</b>. That only means these settings are locked in. It goes away after <b>Undo all</b>.</li>
</ol>
<h2 class="sub">Stuck? Pick what you see</h2>
<details><summary>Your browser blocked the download</summary>
<p><b>Chrome</b> ("suspicious", "dangerous" or "not commonly downloaded"): press Ctrl+J to open your downloads, open the menu next to FloppaChrome.exe, choose <b>Keep</b> (it may say <b>Download suspicious file</b> or <b>Keep dangerous file</b>) and confirm.</p>
<p><b>Edge</b>: open the downloads (Ctrl+J), open the menu next to the file, choose <b>Keep</b>, then <b>Show more</b> and <b>Keep anyway</b>.</p>
<p><b>Firefox</b> ("This file may harm your computer" or "not commonly downloaded"): open the downloads list at the top right, right-click the file and choose <b>Allow Download</b>.</p>
<p>Only keep the file if you downloaded it from floppachrome.pages.dev.</p>
</details>
<details><summary>Windows blocked it</summary>
<p><b>Windows protected your PC</b> (SmartScreen): click <b>More info</b>, then <b>Run anyway</b>. It shows because the app is new and not signed yet.</p>
<p><b>Smart App Control</b> blocked it: Floppa Chrome can't start while Smart App Control is on. Please don't switch Smart App Control off just for this: Windows can't switch it back on later without a reset.</p>
</details>
<details><summary>Your antivirus removed it</summary>
<p><b>Microsoft Defender</b>: open Windows Security, go to <b>Virus &amp; threat protection</b>, then <b>Protection history</b>, open the entry for FloppaChrome.exe and choose <b>Restore</b> or <b>Allow on device</b>.</p>
<p>Other antivirus programs have a quarantine list with a restore button. Restore the file and add it as an exception there.</p>
</details>
<details><summary>Why it needs administrator rights</summary>
<p>Google Chrome only reads these settings from the system part of the Windows registry (the same place companies use to set up Chrome on work PCs). Windows only lets programs with administrator rights write there, so the app asks once when it starts.</p>
<p>Floppa Chrome saves your old value before it changes any setting. Flip a switch back, or press "Undo all", and your exact old settings return. More on the <a href="/safety/">safety page</a>.</p>
</details>
<details id="check"><summary>Check that you got the real file</summary>
<p>Open a command window in your Downloads folder and run <code>certutil -hashfile FloppaChrome.exe SHA256</code>. The result must be exactly this (version {VER}):</p>
<p><code class="hash">{VERSION["sha256"]}</code></p>
<p>The app's own updater checks the same value before it installs an update.</p>
</details>
<p class="small">Everything the app changes is on the <a href="/features/">features page</a>. Every version is in the <a href="/patch-notes/">patch notes</a>.</p>
<p class="small">Floppa Chrome is free. If it helps you, you can <a href="{PATREON}" rel="noopener">support it on Patreon</a>.</p>
</div>"""
    page("/download/", "Download – Floppa Chrome",
         f"Download Floppa Chrome {VER} for Windows, free and open source, and what to click when your browser, SmartScreen or antivirus warns you.",
         main, crumb="Download")


CAT_ORDER = ["Privacy", "Speed", "Gaming", "Clean"]
CAT_TITLE = {"Privacy": "Privacy", "Speed": "Speed", "Gaming": "While gaming", "Clean": "Less clutter"}
CAT_TEXT = {
    "Privacy": "What Chrome sends to Google in the background: usage and crash reports, the pages you visit, call logs, surveys, cloud spell check, AI training on your data and feature tests.",
    "Speed": "A real adblocker and graphics acceleration always on.",
    "Gaming": "For when Chrome stays open while you play: background tabs freeze and wake up less, Chrome gives way to your game for CPU and disk, a RAM limit, and no background network checks.",
    "Clean": "Promotions, shopping pop-ups, New Tab cards and AI buttons you never asked for.",
}
CAT_TEXT_SHORT = {"Privacy": "privacy and Google data collection", "Speed": "speed", "Gaming": "Chrome in the background while gaming", "Clean": "clutter"}


def features():
    cats = []
    for c in CAT_ORDER:
        items = sorted((b for b in BOOSTS if b["cat"] == c), key=lambda b: not b["rec"])
        if not items:
            continue
        lis = []
        for b in items:
            if b["id"] in NOT_RECOMMENDED:
                tags = '<span class="tag">Not recommended</span>'
            else:
                tags = '<span class="tag rec">Recommended</span>' if b["rec"] else '<span class="tag">Optional</span>'
            warn = f'<p class="small">What you give up: {e(b["warn"])}</p>' if b["warn"] else ""
            pol = ", ".join(f"<code>{e(p)}</code>" for p in b["policies"])
            lis.append(f'<li id="{e(b["id"])}"><h3>{e(b["name"])}</h3><p class="tags">{tags}</p><p>{e(b["desc"])}</p>{warn}<p class="small">Chrome setting: {pol}</p></li>')
        rec = sum(b["rec"] for b in items)
        cats.append(f"""<details class="cat" open><summary><span><b>{CAT_TITLE[c]}</b><small>{len(items)} boosts, {rec} recommended</small></span></summary>
<p class="cat-intro">{e(CAT_TEXT[c])}</p><ul class="boosts">{"".join(lis)}</ul></details>""")
    main = f"""<div class="wrap narrow">
<h1>Everything Floppa Chrome changes</h1>
<p class="lede">{N} switches. "Apply recommended" turns on the {N_REC} recommended ones, "Turn on all" every one, or you pick them yourself. Each one shows whether Chrome already had it, saves the old value first, and goes back to exactly that value when you switch it off. Optional switches say what you give up.</p>
{"".join(cats)}
<p class="small">Every setting is one of Chrome's official enterprise policies. The research behind each one, and the ones that were checked and left out, are in the <a href="{GITHUB}/blob/main/research/chrome-policies.md" rel="noopener">research notes</a>.</p>
</div>"""
    page("/features/", "All boosts – Floppa Chrome",
         f"All {N} switches in Floppa Chrome: Google data collection, AI training, adblock, background running and clutter, each with what it does.",
         main, crumb="Features")


def safety():
    main = f"""<div class="wrap narrow">
<h1>How Floppa Chrome keeps Chrome safe</h1>
<p class="lede">It only uses Chrome's own official settings, the same ones companies use for their work PCs. Before it changes one, it writes down the old value.</p>
<div class="two">
<section><h2>What it does for safety</h2><ul class="ticks">
<li><b>Every old value backed up</b><span>Switch a boost off and your original setting comes back. "Undo all" does it for all of them and removes the "Managed by your organization" note.</span></li>
<li><b>Shows what you already had</b><span>Settings that were already on before Floppa Chrome are marked, and so are settings another program set differently.</span></li>
<li><b>Trade-offs stay optional</b><span>Anything that can change how a site works, like blocking third-party cookies, is optional and says what you give up.</span></li>
<li><b>Checked before every release</b><span>An automatic check stops a release if two boosts change the same setting or anything touches the areas on the right.</span></li>
</ul></section>
<section><h2>What it never touches</h2><ul class="ticks never">
<li><b>Google sync and sign-in</b><span>Bookmarks, passwords and history keep syncing to your Google account.</span></li>
<li><b>Netflix, Spotify and other protected video</b><span>Chrome's component updates stay on, so the Widevine module keeps working.</span></li>
<li><b>Your extensions</b><span>No extension rules: everything you installed keeps working.</span></li>
<li><b>Your security</b><span>Safe Browsing, password leak checks and Chrome's own updates stay on. Security fixes from Google still arrive.</span></li>
</ul></section>
</div>
<h2 class="sub">Why antivirus programs flag it</h2>
<p>A new program that changes protected settings and isn't code-signed looks suspicious to antivirus programs. The code is open: anyone can read it on <a href="{GITHUB}" rel="noopener">GitHub</a>, and the <a href="/download/#check">download page</a> shows how to check that your file is the real one, and what to click when a warning shows.</p>
</div>"""
    page("/safety/", "Safety – Floppa Chrome",
         "How Floppa Chrome keeps Chrome safe: every old value backed up, Undo all, and what it never touches, from Google sync to Netflix and your extensions.",
         main, crumb="Safety")


def patch_notes():
    def item(x, first):
        vid = "v" + x["version"].replace(".", "-")
        return (f'<li id="{vid}"{" class=\"newest\"" if first else ""}><div class="ver">Version {e(x["version"])}'
                f'<small>{nice_date(x["date"]) if x.get("date") else ""}</small></div><p>{e(x["notes"])}</p></li>')
    newest = "".join(item(x, i == 0) for i, x in enumerate(LOG[:10]))
    older = "".join(item(x, False) for x in LOG[10:])
    older_html = f'<details class="older"><summary>Older versions ({len(LOG) - 10})</summary><ul class="notes">{older}</ul></details>' if older else ""
    main = f"""<div class="wrap narrow">
<h1>Patch notes</h1>
<p class="lede">The app checks for a new version when it starts and every 30 minutes while it's open, then updates and restarts itself. Automatic checks can be switched off next to the version line; then it only checks when you press "Check for updates".</p>
<ul class="notes">{newest}</ul>
{older_html}
</div>"""
    page("/patch-notes/", "Patch notes – Floppa Chrome",
         f"Every Floppa Chrome version in plain language, newest first. The latest is version {VER} from {UPDATED}; the app updates itself.",
         main, crumb="Patch notes")


def stats():
    main = """<div class="wrap">
<h1>Live stats</h1>
<p class="lede">Who is on this site right now, and how often Floppa Chrome was downloaded. Only totals are kept.</p>
<div class="st-grid">
<section class="card st-now"><h2><span class="dot" id="dot"></span>On this site right now</h2><p class="big" id="total">…</p><p class="muted" id="sub">connecting…</p></section>
<section class="card"><h2>Downloads from this site</h2><p class="big" id="dl-30">…</p><p class="muted">past 30 days, <b id="dl-all">…</b> all time</p></section>
<section class="card"><h2>Updates installed by the app</h2><p class="big" id="up-30">…</p><p class="muted">past 30 days, <b id="up-all">…</b> all time</p></section>
<section class="card"><h2>Visitors, past 30 days</h2><p class="big" id="m-u">…</p><p class="muted"><b id="m-v">…</b> visits, including refreshes</p></section>
<section class="card"><h2>Most online at once</h2><p class="big" id="r-m">…</p><p class="muted">past 30 days, <b id="r-a">…</b> all time</p></section>
<section class="card"><h2>Countries right now</h2><div id="countries" class="rows"><p class="muted">…</p></div></section>
<section class="card"><h2>Pages open right now</h2><div id="pages" class="rows"><p class="muted">…</p></div></section>
<section class="card wide"><h2>Top countries, past 30 days</h2><div id="rank" class="rows"><p class="muted">…</p></div></section>
</div>
<p class="small">Downloads and updates count each device once per day. Visitors are counted the same way, by a one-way code made from the IP address, the browser and a random daily code, which is deleted every day. No IP addresses and no cookies are stored. Details in the <a href="/privacy/">privacy policy</a>.</p>
</div>"""
    page("/stats/", "Live stats – Floppa Chrome",
         "Live stats for Floppa Chrome: people on the site right now, downloads, app updates and visitors over the past 30 days. Only totals are kept.",
         main, crumb="Live stats", scripts=["stats.js"])


def privacy():
    main = f"""<div class="wrap narrow prose">
<h1>Privacy policy</h1>
<p class="lede">No cookies, no tracking, no ads, no accounts, and the app sends no telemetry. Last updated 12 December 2026.</p>
<h2>1. Who is responsible</h2>
<p>KianFloppa, with address and email in the <a href="{IMPRINT}" rel="noopener">legal imprint</a>. You can also write through the <a href="/contact/">contact page</a>.</p>
<h2>2. Hosting</h2>
<p>This website and the app's update files are hosted by Cloudflare, Inc. (San Francisco, USA) with Cloudflare Pages. To deliver a page or a file, Cloudflare processes your IP address, the date and time, the requested address and your browser or app name. Legal basis: Art. 6(1)(f) GDPR (a working, secure website). Transfers to the USA rely on the EU-US Data Privacy Framework and standard contractual clauses.</p>
<h2>3. Live visitor counter</h2>
<p>While a page is open, it keeps a connection to the counter that shows how many people are on the site (the <a href="/stats/">live stats</a>). The counter holds your country (as Cloudflare reports it) and the page you're on, only in memory while the page is open. To count each device once per day, it makes a one-way code from your IP address, your browser name and a random code that changes every day; those codes are deleted every day at midnight UTC. Daily totals per country are kept for 30 days, and the record of most people online at once is kept. No IP address, cookie or identifier is stored. Legal basis: Art. 6(1)(f) GDPR; you can object under Art. 21 GDPR.</p>
<h2>4. Download and update counter</h2>
<p>When you download FloppaChrome.exe from this site, or when the app downloads an update of itself, a counter adds one, once per device per day, using the same daily one-way code as above. Only the totals are kept (past 30 days and all time). Legal basis: Art. 6(1)(f) GDPR.</p>
<h2>5. The app</h2>
<p>Floppa Chrome runs on your PC. What it saves (the old value of every Chrome setting it changed, which settings were on before it ran, and your update setting) stays on your PC in <code>C:\\ProgramData\\FloppaChrome</code>. The app contacts only this website: it reads <code>/version.json</code> when it starts and every 30 minutes while it's open (or only when you press "Check for updates", if automatic checks are switched off), and downloads an update from here when there is one. Those requests carry your IP address and the app's name and version, and are handled as in sections 2 and 4. It sends no telemetry, no crash reports and nothing about your PC or your browsing. If you switch on the uBlock Origin Lite boost, Chrome itself downloads that extension from the Chrome Web Store.</p>
<h2>6. Links to other sites</h2>
<p>Links to GitHub, Patreon, Discord, floppaland.com and the imprint provider send nothing until you click them. Then their own privacy policies apply.</p>
<h2>7. Email</h2>
<p>If you email me, I use your address and message only to answer you (Art. 6(1)(b) or (f) GDPR) and delete them when they're no longer needed.</p>
<h2>8. Your rights</h2>
<p>You have the right to access (Art. 15 GDPR), rectification (Art. 16), erasure (Art. 17), restriction (Art. 18), data portability (Art. 20) and to object (Art. 21). Write to the email address in the legal imprint. You can also complain to a data protection supervisory authority (Art. 77 GDPR).</p>
</div>"""
    page("/privacy/", "Privacy policy – Floppa Chrome",
         "Privacy policy of Floppa Chrome and its website: no cookies, no tracking, no telemetry; what hosting, the counters and the app's update check process.",
         main, crumb="Privacy policy")


def legal():
    main = f"""<div class="wrap narrow prose">
<h1>Terms and license</h1>
<h2>Legal imprint</h2>
<p>The legal imprint (Impressum) of KianFloppa is at <a href="{IMPRINT}" rel="noopener">mein.online-impressum.de/kianfloppa</a>.</p>
<h2>License</h2>
<p>Floppa Chrome is free and open source under the <a href="{GITHUB}/blob/main/LICENSE" rel="noopener">MIT license</a>. You may use, copy, change and share it; the license text has to stay with it. The fonts on this site are under the SIL Open Font License (<a href="/fonts/OFL-chakra-petch.txt">Chakra Petch</a>, <a href="/fonts/OFL-atkinson-hyperlegible.txt">Atkinson Hyperlegible</a>).</p>
<h2>Use at your own risk</h2>
<p>Floppa Chrome changes Google Chrome's settings. It saves every old value and can put everything back, but a website can still behave differently afterwards, especially with the optional switches. Floppa Chrome is given away for free; liability is limited as far as the law allows, which for a free gift under German law means intent and gross negligence (&sect; 521 BGB). Nothing here limits liability where the law doesn't allow it.</p>
<h2>Trademarks</h2>
<p>Floppa Chrome is not affiliated with, endorsed by or connected to Google or Microsoft. Google Chrome is a trademark of Google LLC. Windows is a trademark of Microsoft Corporation. uBlock Origin Lite belongs to its authors. Other names belong to their owners.</p>
<h2>Downloads</h2>
<p>The only official download is on this site. A file from anywhere else may be changed: check it with the SHA-256 value on the <a href="/download/#check">download page</a>.</p>
</div>"""
    page("/legal/", "Terms and license – Floppa Chrome",
         "Legal imprint, MIT license, use at your own risk and trademark notes for Floppa Chrome, the free app that makes Google Chrome private and fast.",
         main, crumb="Terms and license")


def contact():
    main = f"""<div class="wrap narrow prose">
<h1>Contact</h1>
<p class="lede">For problems, questions, press and business.</p>
<div class="two">
<section><h2>Email</h2><p>My email address is on my <a href="{CONTACT}" rel="noopener">main contact page</a> and in the <a href="{IMPRINT}" rel="noopener">legal imprint</a>. It's for problems, questions, press and business; I usually reply within a few days.</p></section>
<section><h2>Bugs and ideas</h2><p>Public bug reports and ideas are welcome as <a href="{GITHUB}/issues" rel="noopener">issues on GitHub</a>. For quick questions there's the <a href="{DISCORD}" rel="noopener">Floppa Discord</a>.</p></section>
</div>
<h2>A good bug report has</h2>
<ul class="ticks"><li><b>The Floppa Chrome version</b><span>It's in the app's title bar and on the <a href="/patch-notes/">patch notes</a>.</span></li>
<li><b>Your Chrome version</b><span>Open <code>chrome://version</code> in Chrome.</span></li>
<li><b>Which switch, and what it says</b><span>A screenshot of the row, including any red error text.</span></li>
<li><b>What chrome://policy shows</b><span>A screenshot of that page helps a lot.</span></li></ul>
<p class="small">Security problems: please report them privately by email first. What happens with your email is in the <a href="/privacy/">privacy policy</a>.</p>
</div>"""
    page("/contact/", "Contact – Floppa Chrome",
         "Contact KianFloppa about Floppa Chrome: email for problems, press and business, GitHub issues for bug reports, and what a good bug report needs.",
         main, crumb="Contact")


def not_found():
    main = """<div class="wrap narrow"><h1>Page not found</h1>
<p class="lede">This address doesn't exist (any more). The site has a <a href="/download/">download page</a>, the <a href="/features/">list of all boosts</a> and the <a href="/patch-notes/">patch notes</a>.</p></div>"""
    page("/404/", "Page not found – Floppa Chrome",
         "This page of the Floppa Chrome website doesn't exist. Go to the download page, the list of all boosts or the patch notes.",
         main, noindex=True)


# ---------------------------------------------------------------- files around the pages

def write(rel, text):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text(encoding="utf-8") != text:
        p.write_text(text, encoding="utf-8")


def og_image():
    """1200 x 630 share picture, drawn with the site's own fonts and icon"""
    from fontTools.ttLib import TTFont
    from PIL import Image, ImageDraw, ImageFont

    def font(name, size):
        f = TTFont(str(OUT / "fonts" / name))
        f.flavor = None
        b = io.BytesIO()
        f.save(b)
        b.seek(0)
        return ImageFont.truetype(b, size)
    img = Image.new("RGB", (1200, 630), "#1a1d21")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1200, 8], fill="#00dc5a")
    icon = Image.open(OUT / "icon.png").convert("RGBA").resize((96, 96), Image.LANCZOS)
    img.paste(icon, (80, 92), icon)
    big = font("chakra-petch-latin-700-normal.woff2", 64)
    d.text((196, 104), "FLOPPA", font=big, fill="#eceef0")
    d.text((196 + d.textlength("FLOPPA ", font=big), 104), "CHROME", font=big, fill="#00dc5a")
    head = font("chakra-petch-latin-700-normal.woff2", 76)
    d.text((80, 250), "Google Chrome,", font=head, fill="#eceef0")
    d.text((80, 336), "without the tracking.", font=head, fill="#eceef0")
    body = font("atkinson-hyperlegible-latin-400-normal.woff2", 34)
    d.text((80, 470), f"{N} switches, each one reversible. Free and open source.", font=body, fill="#a3abb4")
    d.text((80, 520), "floppachrome.pages.dev", font=font("atkinson-hyperlegible-latin-700-normal.woff2", 34), fill="#78c8ff")
    buf = io.BytesIO()
    img.save(buf, "PNG")
    p = OUT / "assets" / "og.png"
    if not p.exists() or p.read_bytes() != buf.getvalue():
        p.write_bytes(buf.getvalue())


def sitemap_and_more():
    state_p = ROOT / "tools" / "site_lastmod.json"
    state = json.loads(state_p.read_text()) if state_p.exists() else {}
    urls = []
    for path, doc in PAGES.items():
        if path == "/404/":
            continue
        h = hashlib.sha256(doc.encode()).hexdigest()
        if state.get(path, {}).get("hash") != h:
            state[path] = {"hash": h, "lastmod": TODAY.isoformat()}
        img = f"<image:image><image:loc>{HOST}/assets/og.png</image:loc></image:image>" if path == "/" else ""
        urls.append(f"<url><loc>{HOST}{path}</loc><lastmod>{state[path]['lastmod']}</lastmod>{img}</url>")
    state_p.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(urls) + "\n</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {HOST}/sitemap.xml\n")
    write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
    write("googlee3e2342532254b80.html", "google-site-verification: googlee3e2342532254b80.html")  # Search Console ownership: never remove
    write(".well-known/security.txt", f"# Security contact for floppachrome.pages.dev (RFC 9116). Please report problems privately first.\n"
          f"Contact: {CONTACT}\nExpires: 2027-11-14T00:00:00.000Z\nPreferred-Languages: en, de\n"
          f"Canonical: {HOST}/.well-known/security.txt\n")
    cats = ", ".join(f'{CAT_TEXT_SHORT[c]} ({sum(b["cat"] == c for b in BOOSTS)})' for c in CAT_ORDER)
    cats = ", ".join(f'{CAT_TEXT_SHORT[c]} ({sum(b["cat"] == c for b in BOOSTS)})' for c in CAT_ORDER)
    write("llms.txt", f"""# Floppa Chrome

> Floppa Chrome is a free, open-source (MIT) Windows app by KianFloppa that makes Google Chrome more private and faster using only Chrome's official enterprise policies. It has {N} switches ({N_REC} recommended, {N - N_REC} optional), each showing whether Chrome already had the setting, saving the old value and putting it back when switched off; "Undo all" restores everything. It never touches Google sync, sign-in, Widevine (Netflix), Safe Browsing or extension rules. Newest version: {VER} ({UPDATED}). It updates itself (on start and every 30 minutes). Not affiliated with Google.

Areas: {cats}.

## Pages
- [Home]({HOST}/): what Floppa Chrome does
- [Download]({HOST}/download/): the download, SHA-256, and what to do about virus warnings and the admin prompt
- [Features]({HOST}/features/): all {N} switches with the Chrome policy behind each
- [Safety]({HOST}/safety/): backups, Undo all, what it never touches
- [Patch notes]({HOST}/patch-notes/): every version in plain language
- [Live stats]({HOST}/stats/): visitors, downloads and app updates (totals only)
- [Privacy policy]({HOST}/privacy/), [Terms and license]({HOST}/legal/), [Contact]({HOST}/contact/)

## Elsewhere
- Source code and research notes: {GITHUB}
- Official download address: {HOST}/download/ (anything else is not official)
- All KianFloppa sites: https://kianfloppa.pages.dev/
""")
    items = []
    for x in LOG[:30]:
        pub = ""
        if x.get("date"):
            dt = datetime.datetime.combine(datetime.date.fromisoformat(x["date"]), datetime.time(12), zoneinfo.ZoneInfo("Europe/Berlin"))
            pub = dt.strftime("%a, %d %b %Y %H:%M:%S %z")
        vid = "v" + x["version"].replace(".", "-")
        items.append(f"<item><title>Floppa Chrome {e(x['version'])}</title><link>{HOST}/patch-notes/#{vid}</link>"
                     f"<guid isPermaLink=\"false\">floppachrome-{e(x['version'])}</guid><pubDate>{pub}</pubDate><description>{e(x['notes'])}</description></item>")
    write("feed.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Floppa Chrome patch notes</title><link>{HOST}/patch-notes/</link>
<description>Every Floppa Chrome version in plain language.</description><language>en</language>
{"".join(items)}
</channel></rss>
""")


def main():
    (OUT / "assets").mkdir(exist_ok=True)
    for f in sorted(SRC.iterdir()):  # site.css and the scripts
        target = OUT / "assets" / f.name
        data = f.read_bytes()
        if not target.exists() or target.read_bytes() != data:
            target.write_bytes(data)
    og_image()
    for build in (home, download, features, safety, patch_notes, stats, privacy, legal, contact, not_found):
        build()
    for path, doc in PAGES.items():
        write("404.html" if path == "/404/" else ("index.html" if path == "/" else path.strip("/") + "/index.html"), doc)
    sitemap_and_more()
    print(f"site built: {len(PAGES)} pages, {N} boosts, version {VER}")


if __name__ == "__main__":
    main()
