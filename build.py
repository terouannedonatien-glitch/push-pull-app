#!/usr/bin/env python3
"""Construit la web app à partir du fichier du dashboard (source/Main.dc.html).

Le dashboard fournit les données et la logique (script). Le design de l'app
(gabarit + styles) vit dans design/ et remplace celui du dashboard.

Usage : python3 build.py            -> écrit le site dans docs/
"""
import hashlib, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "source" / "Main.dc.html"
OUT = ROOT / "docs"
DESIGN = ROOT / "design"

html = SRC.read_text(encoding="utf-8")
script = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', html, re.S).group(1)
through = re.search(r'const DATA_THROUGH = "([^"]+)"', script)
through = through.group(1) if through else ""

# ---------- Macros du gabarit ----------
SEGS = ('<sc-for list="{{%s}}" as="s"><sc-if value="{{s.isT}}">{{s.t}}</sc-if>'
        '<sc-if value="{{s.isB}}"><strong>{{s.t}}</strong></sc-if>'
        '<sc-if value="{{s.isC}}"><button type="button" class="cite" onClick="{{s.go}}">{{s.t}}</button></sc-if>'
        '<sc-if value="{{s.isG}}"><button type="button" class="term" onClick="{{s.tip}}">{{s.t}}</button></sc-if></sc-for>')
PX = ('<svg class="px" viewBox="0 0 120 100" aria-hidden="true" focusable="false"><sc-for list="{{%s.s}}" as="q">'
      '<sc-if value="{{q.P}}"><polyline class="{{q.c}}" points="{{q.p}}"></polyline></sc-if>'
      '<sc-if value="{{q.G}}"><polygon class="{{q.c}}" points="{{q.p}}"></polygon></sc-if>'
      '<sc-if value="{{q.C}}"><circle class="{{q.c}}" cx="{{q.cx}}" cy="{{q.cy}}" r="{{q.r}}"></circle></sc-if>'
      '<sc-if value="{{q.R}}"><rect class="{{q.c}}" x="{{q.x}}" y="{{q.y}}" width="{{q.w}}" height="{{q.h}}" rx="{{q.rx}}" transform="{{q.tf}}"></rect></sc-if>'
      '<sc-if value="{{q.E}}"><ellipse class="{{q.c}}" cx="{{q.cx}}" cy="{{q.cy}}" rx="{{q.ex}}" ry="{{q.ey}}" transform="{{q.tf}}"></ellipse></sc-if>'
      '<sc-if value="{{q.D}}"><path class="{{q.c}}" d="{{q.d}}"></path></sc-if></sc-for></svg>')
FICHES = ('<section class="block card"><h2 class="bh">%(title)s</h2><div class="fiches"><sc-for list="{{%(v)s}}" as="f">'
          '<details class="fiche"><summary><sc-if value="{{f.px.has}}"><span class="pxt fi-px {{f.px.acc}}">@@PX(f.px)@@</span></sc-if>'
          '<span class="fi-name">{{f.name}}</span><span class="sp sp-sm {{f.spCls}}">{{f.spLabel}}</span></summary>'
          '<div class="fbody"><p class="muted">{{f.meta}}</p><p><span class="fk">Exécution</span>{{f.x}}</p>'
          '<p><span class="fk">Pourquoi</span>@@SEGS(f.ysegs)@@</p><p><span class="fk">Source</span>@@SEGS(f.srcSegs)@@</p></div>'
          '</details></sc-for></div></section>')


def icon(body):
    return '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % body


ICONS = {
    "SX": icon('<path d="M6.5 6.5v11M17.5 6.5v11M3.5 9.5v5M20.5 9.5v5M6.5 12h11"></path>'),
    "PROGR": icon('<path d="M3.5 17l5.5-5.5 4 4 7.5-7.5"></path><path d="M15 8h5.5v5.5"></path>'),
    "BODY": icon('<rect x="3.5" y="3.5" width="17" height="17" rx="4"></rect><path d="M8 10a5.5 5.5 0 018 0"></path><path d="M12 10l1.5-2"></path>'),
    "GUIDE": icon('<path d="M12 6.5C10.3 5.2 7.9 4.5 4 4.5v13c3.9 0 6.3.7 8 2 1.7-1.3 4.1-2 8-2v-13c-3.9 0-6.3.7-8 2z"></path><path d="M12 6.5v13"></path>'),
    "CAL": icon('<rect x="3.5" y="4.5" width="17" height="16" rx="3.5"></rect><path d="M3.5 9.5h17M8 3v3M16 3v3"></path><path d="M8 16.5v-2.5M12 16.5v-4.5M16 16.5v-3"></path>'),
    "SET": icon('<path d="M4 7h9M17 7h3M4 17h3M11 17h9"></path><circle cx="15" cy="7" r="2"></circle><circle cx="9" cy="17" r="2"></circle>'),
    "SPARK": icon('<path d="M12 3.5l1.9 5.1 5.1 1.9-5.1 1.9L12 17.5l-1.9-5.1L5 10.5l5.1-1.9z"></path><path d="M18.5 16v4M16.5 18h4"></path>'),
    "LOAD": icon('<path d="M6.5 8h11l2 11.5h-15z"></path><path d="M9.5 8a2.5 2.5 0 015 0"></path>'),
    "DROP": icon('<path d="M3.5 7l5.5 5.5 4-4 7.5 7.5"></path><path d="M15 16h5.5v-5.5"></path>'),
    "FLAG": icon('<path d="M5.5 20.5v-16"></path><path d="M5.5 4.5h11l-2.2 4 2.2 4h-11"></path>'),
    "PACE": icon('<path d="M4 16.5a8 8 0 1116 0"></path><path d="M12 16.5l4-5"></path>'),
}


def expand(t):
    t = re.sub(r"@@FICHES\(([^|)]+)\|([^)]+)\)@@", lambda m: FICHES % {"v": m.group(1), "title": m.group(2)}, t)
    t = re.sub(r"@@PX\(([^)]+)\)@@", lambda m: PX % m.group(1), t)
    t = re.sub(r"@@SEGS\(([^)]+)\)@@", lambda m: SEGS % m.group(1), t)
    t = re.sub(r"@@ICON_([A-Z]+)@@", lambda m: ICONS[m.group(1)], t)
    left = re.findall(r"@@[A-Z_]+[^@]*@@", t)
    if left:
        raise SystemExit("Macros non résolues : %s" % left[:5])
    return t


template = expand((DESIGN / "template.html").read_text(encoding="utf-8"))

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(ROOT / "vendor", OUT / "vendor")
shutil.copy(ROOT / "src" / "runtime.js", OUT / "runtime.js")
shutil.copy(DESIGN / "style.css", OUT / "style.css")
shutil.copytree(ROOT / "icons", OUT / "icons")

# Garde-fou iPhone : note l'onglet touché ; si la page plante dans les 4 s, le chargement
# suivant le détecte, active le mode secours (style.css, .pp-safe) et l'affiche.
GUARD = """<script>
(function () {
  var K = "pp-crumb", S = "pp-safe", d = document.documentElement, msg = "";
  try {
    var c = localStorage.getItem(K), was = localStorage.getItem(S);
    if (c) {
      localStorage.removeItem(K);
      localStorage.setItem(S, "1");
      var ios = (navigator.userAgent.match(/OS (\\d+(?:_\\d+)*)/) || [])[1];
      msg = "L'app a planté sur l'onglet « " + c + " »" + (was ? ", mode secours déjà actif." : ". Mode secours activé : affichage simplifié.") + (ios ? " (iOS " + ios.replace(/_/g, ".") + ")" : "");
    }
    if (localStorage.getItem(S)) d.classList.add("pp-safe");
  } catch (e) {}
  if (!(window.CSS && CSS.supports("-webkit-touch-callout", "none")) && !d.classList.contains("pp-safe")) {
    var l = document.createElement("link");
    l.rel = "preload"; l.as = "font"; l.type = "font/woff2"; l.crossOrigin = "anonymous"; l.href = "vendor/fonts/Geist.woff2";
    document.head.appendChild(l);
  }
  var t = 0, clear = function () { try { localStorage.removeItem(K); } catch (e) {} };
  document.addEventListener("click", function (ev) {
    var b = ev.target && ev.target.closest ? ev.target.closest("button.nb") : null;
    if (!b) return;
    try { localStorage.setItem(K, b.textContent.replace(/\\s+/g, " ").trim()); } catch (e) {}
    clearTimeout(t); t = setTimeout(clear, 4000);
  }, true);
  document.addEventListener("visibilitychange", function () { if (document.hidden) clear(); });
  if (msg) document.addEventListener("DOMContentLoaded", function () {
    var n = document.createElement("div"), sp = document.createElement("span"), b = document.createElement("button");
    n.className = "pp-note"; n.setAttribute("role", "status"); sp.textContent = msg;
    b.type = "button"; b.textContent = "OK"; b.onclick = function () { n.remove(); };
    n.appendChild(sp); n.appendChild(b); document.body.appendChild(n);
  });
})();
</script>"""

page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Push Pull">
<meta name="theme-color" content="#F4F5F7" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0A0B0D" media="(prefers-color-scheme: dark)">
<meta name="data-through" content="{through}">
<title>Push Pull</title>
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/icon-180.png">
<link rel="icon" href="icons/icon-192.png">
{GUARD}
<link rel="stylesheet" href="vendor/fonts.css">
<link rel="stylesheet" href="style.css">
</head>
<body>
<div id="root"></div>
<script type="text/x-dc-template" id="dc-template">{template}</script>
<script src="vendor/preact.min.js"></script>
<script src="runtime.js"></script>
<script>
{script}
mountDC(Component);
</script>
<script>
if ("serviceWorker" in navigator) {{
  navigator.serviceWorker.register("sw.js").then(function (reg) {{
    document.addEventListener("visibilitychange", function () {{ if (!document.hidden) reg.update(); }});
  }});
  var reloaded = false;
  navigator.serviceWorker.addEventListener("controllerchange", function () {{ if (!reloaded) {{ reloaded = true; location.reload(); }} }});
}}
</script>
</body>
</html>
"""
(OUT / "index.html").write_text(page, encoding="utf-8")

manifest = {
    "name": "Push / Pull 12 semaines",
    "short_name": "Push Pull",
    "lang": "fr",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "background_color": "#0A0B0D",
    "theme_color": "#0A0B0D",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
    ],
}
(OUT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

files = sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file())
digest = hashlib.sha256()
for f in files:
    digest.update(f.encode()); digest.update((OUT / f).read_bytes())
version = digest.hexdigest()[:12]
sw = (ROOT / "src" / "sw.js").read_text(encoding="utf-8")
sw = sw.replace("__VERSION__", version).replace("__FILES__", json.dumps(["./"] + files))
(OUT / "sw.js").write_text(sw, encoding="utf-8")
(OUT / ".nojekyll").write_text("")
print(f"OK  version {version}  données jusqu'au {through}  {len(files)} fichiers")
