#!/usr/bin/env python3
"""Builds the website in updates/ (floppachrome.pages.dev) from src/boosts.rs, updates/version.json and
updates/changelog.json, so the site's list of settings, version and patch notes always match the app."""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = os.path.join(ROOT, "updates")


def boosts():
    src = open(os.path.join(ROOT, "src", "boosts.rs"), encoding="utf-8").read()
    out = []
    for m in re.finditer(r'Boost \{\s*id: "([^"]+)",\s*name: "([^"]+)",\s*desc: "((?:[^"\\]|\\.)*)",\s*cat: Cat::(\w+),\s*recommended: (true|false),\s*warning: (None|Some\("((?:[^"\\]|\\.)*)"\))', src):
        out.append({"id": m[1], "name": m[2], "desc": m[3].replace('\\"', '"'), "cat": m[4], "rec": m[5] == "true", "warn": (m[7] or "").replace('\\"', '"')})
    return out


CATS = [("Privacy", "Privacy"), ("Speed", "Speed"), ("Clean", "Less clutter")]
e = html.escape


def main():
    v = json.load(open(os.path.join(U, "version.json")))
    log = json.load(open(os.path.join(U, "changelog.json")))
    bs = boosts()
    if not bs:
        sys.exit("no boosts parsed from src/boosts.rs")
    rec = sum(b["rec"] for b in bs)
    sections = []
    for key, title in CATS:
        rows = []
        for b in [x for x in bs if x["cat"] == key]:
            tag = '<span class="tag rec">Recommended</span>' if b["rec"] else '<span class="tag opt">Optional</span>'
            warn = f'<p class="warn">{e(b["warn"])}</p>' if b["warn"] else ""
            rows.append(f'<li><div class="bn">{e(b["name"])} {tag}</div><p>{e(b["desc"])}</p>{warn}</li>')
        sections.append(f'<h3>{title}</h3><ul class="boosts">{"".join(rows)}</ul>')
    notes = "".join(f'<li><b>v{e(n["version"])}</b> <span class="date">{e(n["date"])}</span><br>{e(n["notes"])}</li>' for n in log[:20])
    desc = f"Free, open-source Windows app that makes Google Chrome more private and faster with Chrome's own settings: {len(bs)} switches, all reversible. Google sync, Netflix and your extensions keep working."
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Floppa Chrome: private, fast Google Chrome</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="https://floppachrome.pages.dev/">
<meta property="og:type" content="website">
<meta property="og:title" content="Floppa Chrome: private, fast Google Chrome">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="https://floppachrome.pages.dev/">
<meta name="theme-color" content="#1a1d21">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="stylesheet" href="/site.css">
</head>
<body>
<header><div class="wrap"><a class="brand" href="/"><img src="/icon.png" alt="" width="32" height="32">FLOPPA <span>CHROME</span></a></div></header>
<main class="wrap">
<section class="hero">
<h1>Google Chrome, <span>without the tracking</span></h1>
<p class="lead">Floppa Chrome switches off Google's usage reports, AI training on your data, feature tests, promotions and background running, and adds a real adblocker. It only uses Chrome's own official settings, so <b>Google sync, Netflix and Spotify, and all your extensions keep working</b>. Every switch can be flipped back, and "Undo all" puts Chrome back exactly how it was.</p>
<p><a class="dl" href="/FloppaChrome.exe" download>Download Floppa Chrome v{e(v["version"])}</a></p>
<p class="meta">Windows 10 and 11 &middot; free and open source (MIT) &middot; last update {e(v["date"])} &middot; {len(bs)} settings, {rec} recommended</p>
<div class="note"><b>Heads up:</b> Windows or your antivirus may warn about the download, because the app is new and not signed with a paid certificate. It also asks for admin rights, because Chrome only reads these settings from the system part of the registry. The full source code is on <a href="https://github.com/KianFloppa/floppa-chrome">GitHub</a>, so anyone can check what it does.</div>
</section>
<section>
<h2>What it changes</h2>
{"".join(sections)}
</section>
<section>
<h2>What it never touches</h2>
<p>Google sync and sign-in, Widevine (needed for Netflix and Spotify), Safe Browsing, password leak checks and extension rules. Those stay exactly as they are.</p>
<p>While settings are set, Chrome's menu says "Managed by your organization". That only means these settings are locked in, and it goes away after "Undo all".</p>
</section>
<section>
<h2>Patch notes</h2>
<ul class="notes">{notes}</ul>
</section>
<section class="support">
<h2>Support</h2>
<p>Floppa Chrome is free. If it helps you, you can support my game projects and content on <a href="https://patreon.com/kianfloppa">Patreon</a>.</p>
</section>
</main>
<footer><div class="wrap">KianFloppa &middot; <a href="https://github.com/KianFloppa/floppa-chrome">Source code</a> &middot; Not affiliated with Google. Chrome is a trademark of Google LLC.</div></footer>
</body>
</html>
"""
    open(os.path.join(U, "index.html"), "w", encoding="utf-8").write(page)
    print(f"site built: {len(bs)} boosts, v{v['version']}")


if __name__ == "__main__":
    main()
