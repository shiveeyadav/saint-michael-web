#!/usr/bin/env python3
"""Adds an "Apps we've built" section to /portfolio and an "Apps" link to the home page.
The app cards are built from the apps directory (https://saintmichael-apps.shipvolta.com/apps.json,
only apps marked listed) and a small script refreshes them from the same list, so new apps
added to the directory show up on the site by themselves. Backs up the files first. Safe to run twice.
Run on the server:  curl -s https://raw.githubusercontent.com/shiveeyadav/saint-michael-web/main/deploy/add_apps.py | sudo python3
"""
import html, json, os, re, shutil, subprocess, sys, time, urllib.request

DIR = "https://saintmichael-apps.shipvolta.com"
root = os.environ.get("SMWS_ROOT")
if not root:
    conf = subprocess.run(["nginx", "-T"], capture_output=True, text=True).stdout
    for block in conf.split("server {"):
        if re.search(r"server_name[^;]*\bsaintmichaelwebservices\.com", block):
            m = re.search(r"^\s*root\s+([^;]+);", block, re.M)
            if m: root = m.group(1).strip(); break
assert root and os.path.isdir(root), f"web root not found: {root}"
pf = next((p for p in [f"{root}/portfolio.html", f"{root}/portfolio/index.html"] if os.path.exists(p)), None)
ix = f"{root}/index.html"
assert pf and os.path.exists(ix), f"pages not found under {root}"
bk = f"/root/backups/smws-apps-{time.strftime('%Y%m%d-%H%M%S')}" if os.access("/root", os.W_OK) else f"{root}/.backup-{time.strftime('%Y%m%d-%H%M%S')}"
os.makedirs(bk, exist_ok=True); shutil.copy2(pf, bk + "/portfolio.html"); shutil.copy2(ix, bk + "/index.html")

src = os.environ.get("APPS_JSON")
data = json.load(open(src)) if src else json.load(urllib.request.urlopen(DIR + "/apps.json", timeout=20))
apps = [a for a in data["apps"] if a.get("listed")]
e = lambda s: html.escape(str(s or ""), quote=True)

def card(a):
    host = a["url"].split("//")[1].rstrip("/")
    return (f'<article class="proj app"><div class="bar"><i></i><i></i><i></i><span>{e(host)}</span></div>'
            + (f'<img class="shot" src="{e(DIR + a["shot"])}" alt="{e(a["name"])}" width="720" height="405" loading="lazy">' if a.get("shot") else "")
            + f'<div class="face" style="background:{e(a.get("color", "#0f2236"))}"><small>{e((lambda k: k[:1].upper() + k[1:])(a.get("kind", "")))}</small><h3>{e(a["name"])}</h3></div>'
            + f'<div class="body"><p>{e(a.get("tagline"))}</p><ul class="tags">' + "".join(f"<li>{e(p)}</li>" for p in a.get("points", [])) + "</ul>"
            + (f'<p class="price">{e(a["price"])}</p>' if a.get("price") else "")
            + f'<a class="go" href="{e(a["url"])}/?ref=smws" target="_blank" rel="noopener">Open {e(a["name"])}</a></div></article>')

REFRESH = ("<script>(function(){var D='" + DIR + "',g=document.getElementById('appgrid');if(!g||!window.fetch)return;"
           "fetch(D+'/apps.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(function(j){"
           "var x=function(s){return String(s==null?'':s).replace(/[&<>\"']/g,function(c){return'&#'+c.charCodeAt(0)+';'})};"
           "var h=j.apps.filter(function(a){return a.listed}).map(function(a){var host=a.url.split('//')[1].replace(/\\/$/,'');"
           "return '<article class=\"proj app\"><div class=\"bar\"><i></i><i></i><i></i><span>'+x(host)+'</span></div>'"
           "+(a.shot?'<img class=\"shot\" src=\"'+x(D+a.shot)+'\" alt=\"'+x(a.name)+'\" width=\"720\" height=\"405\" loading=\"lazy\">':'')"
           "+'<div class=\"face\" style=\"background:'+x(a.color||'#0f2236')+'\"><small>'+x((a.kind||'').charAt(0).toUpperCase()+(a.kind||'').slice(1))+'</small><h3>'+x(a.name)+'</h3></div>'"
           "+'<div class=\"body\"><p>'+x(a.tagline)+'</p><ul class=\"tags\">'+(a.points||[]).map(function(p){return'<li>'+x(p)+'</li>'}).join('')+'</ul>'"
           "+(a.price?'<p class=\"price\">'+x(a.price)+'</p>':'')+'<a class=\"go\" href=\"'+x(a.url)+'/?ref=smws\" target=\"_blank\" rel=\"noopener\">Open '+x(a.name)+'</a></div></article>'}).join('');"
           "if(h)g.innerHTML=h}).catch(function(){})})();</script>")

SECTION = ('<section id="apps"><div class="w"><h2>Apps we\'ve built</h2>'
           '<p class="lead">Our own web apps for people and small businesses. Each one runs on Shipvolta, our hosting platform. '
           f'<a href="{DIR}/" target="_blank" rel="noopener">See all our apps</a>.</p>'
           '<div class="work" id="appgrid">' + "".join(card(a) for a in apps) + "</div></div></section>")
STYLE = "<style id=\"appcss\">#apps{padding-top:0}#apps h2{margin:0 0 8px}#apps .lead{margin:0 0 26px}.proj.app .shot{height:170px}#appgrid{grid-template-columns:repeat(3,1fr)}.proj.app .face{padding:14px 22px}.proj.app .face h3{font-size:1.35rem}.proj.app .body{padding:18px 22px 22px}@media(max-width:1000px){#appgrid{grid-template-columns:1fr 1fr}}@media(max-width:640px){#appgrid{grid-template-columns:1fr}}.proj .price{font-size:14px;color:#5b6b7c;margin:10px 0 0}</style>"

p = open(pf, encoding="utf-8").read()
p = re.sub(r'<section id="apps">.*?</section>(<script>\(function\(\)\{var D=.*?</script>)?', "", p, flags=re.S)
p = re.sub(r'<style id="appcss">.*?</style>', "", p, flags=re.S)
anchor = '<section class="cta-band">'
assert anchor in p, "cta-band not found on portfolio"
p = p.replace(anchor, SECTION + REFRESH + anchor, 1).replace("</head>", STYLE + "</head>", 1)
open(pf, "w", encoding="utf-8").write(p)

i = open(ix, encoding="utf-8").read()
if 'href="/portfolio#apps"' not in i:
    i = i.replace('<a href="/portfolio">Our work</a>', '<a href="/portfolio">Our work</a><a href="/portfolio#apps">Apps</a>', 1)
    open(ix, "w", encoding="utf-8").write(i)
print(f"done: {len(apps)} apps on {pf} | backup: {bk}")
print("undo: cp", bk + "/portfolio.html", pf, "&& cp", bk + "/index.html", ix)
