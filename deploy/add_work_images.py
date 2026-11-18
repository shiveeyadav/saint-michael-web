#!/usr/bin/env python3
"""Adds real screenshots of each project to /portfolio and adds HelpAndSearch as a project.
Backs up the current files first. Safe to run twice."""
import os, re, shutil, subprocess, time, urllib.request
RAW = "https://raw.githubusercontent.com/shiveeyadav/saint-michael-web/main/img/work/"
conf = subprocess.run(["nginx", "-T"], capture_output=True, text=True).stdout
root = None
for block in conf.split("server {"):
    if re.search(r"server_name[^;]*\bsaintmichaelwebservices\.com", block):
        m = re.search(r"^\s*root\s+([^;]+);", block, re.M)
        if m: root = m.group(1).strip(); break
assert root and os.path.isdir(root), f"web root not found: {root}"
pf = next((p for p in [f"{root}/portfolio.html", f"{root}/portfolio/index.html"] if os.path.exists(p)), None)
ix = f"{root}/index.html"
assert pf and os.path.exists(ix), f"pages not found under {root}"
bk = f"/root/backups/smws-{time.strftime('%Y%m%d-%H%M%S')}"; os.makedirs(bk)
shutil.copy2(pf, bk + "/portfolio.html"); shutil.copy2(ix, bk + "/index.html")
os.makedirs(f"{root}/img/work", exist_ok=True)
shots = {"excaliburlabware.com": ("excaliburlabware", "Excalibur Labware home page"),
         "importfromasia.com": ("importfromasia", "ImportFromAsia product search"),
         "thealternative.social": ("thealternative", "The Alternative sign-up page"),
         "shipvolta.com": ("shipvolta", "Shipvolta home page"),
         "ideaship.shipvolta.com": ("ideaship", "Ideaship app builder"),
         "helpandsearch.com": ("helpandsearch", "HelpAndSearch search page")}
for dom, (name, alt) in shots.items():
    urllib.request.urlretrieve(RAW + name + ".webp", f"{root}/img/work/{name}.webp")
p = open(pf, encoding="utf-8").read()
if "helpandsearch.com" not in p:
    card = ('<article class="proj"><div class="bar"><i></i><i></i><i></i><span>helpandsearch.com</span></div>\n'
            '<div class="face" style="background:#1f5fbf"><small>Search engine · Charity</small><h3>HelpAndSearch</h3></div>\n'
            '<div class="body"><p>A web search engine and marketplace that gives back: 50% of the profits of the search engine and its marketplace go to homeless charities. '
            'People can search the web, add it to their browser as the default search, or shop in the marketplace.</p>'
            '<ul class="tags" aria-label="What we did"><li>Search engine</li><li>Marketplace</li><li>Hosting</li><li>Google SEO</li></ul>\n'
            '<a class="go" href="https://helpandsearch.com/" target="_blank" rel="noopener">Visit helpandsearch.com</a></div></article>')
    p = p.replace('</div></div></section><section class="cta-band">', card + '</div></div></section><section class="cta-band">', 1)
    p = p.replace("Shipvolta and Ideaship.", "Shipvolta, Ideaship and HelpAndSearch.")
if 'class="shot"' not in p:
    for dom, (name, alt) in shots.items():
        h = 432 if name == "ideaship" else (567 if name == "helpandsearch" else 504)
        p = p.replace(f"<span>{dom}</span></div>",
                      f'<span>{dom}</span></div><img class="shot" src="/img/work/{name}.webp" alt="{alt}" width="720" height="{h}" loading="lazy">', 1)
    p = p.replace("</head>", "<style>.proj .shot{display:block;width:100%;height:230px;object-fit:cover;object-position:top;border-bottom:1px solid var(--line);background:#eef2f6}.proj .face{min-height:0;padding:18px 26px}</style></head>", 1)
open(pf, "w", encoding="utf-8").write(p)
i = open(ix, encoding="utf-8").read()
if "helpandsearch.com" not in i:
    i = i.replace("ideaship.shipvolta.com<b>Ideaship</b></div>",
                  'ideaship.shipvolta.com<b>Ideaship</b></div><div class="chip"><div class="dots"><i></i><i></i><i></i></div>helpandsearch.com<b>HelpAndSearch</b></div>', 1)
    open(ix, "w", encoding="utf-8").write(i)
print("done. root:", root, "| portfolio:", pf, "| backup:", bk)
print("undo: cp", bk + "/portfolio.html", pf, "&& cp", bk + "/index.html", ix)
