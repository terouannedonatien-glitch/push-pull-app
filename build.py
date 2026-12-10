#!/usr/bin/env python3
"""Construit la web app iPad à partir du fichier du dashboard (source/Main.dc.html).

Usage : python3 build.py            -> écrit le site dans docs/
"""
import hashlib, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "source" / "Main.dc.html"
OUT = ROOT / "docs"

html = SRC.read_text(encoding="utf-8")

helmet = re.search(r"<helmet>(.*?)</helmet>", html, re.S).group(1)
helmet = re.sub(r'<link[^>]+fonts\.googleapis\.com[^>]*>', "", helmet)
template = re.search(r"</helmet>(.*?)</x-dc>", html, re.S).group(1)
script = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', html, re.S).group(1)
through = re.search(r'const DATA_THROUGH = "([^"]+)"', script)
through = through.group(1) if through else ""

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(ROOT / "vendor", OUT / "vendor")
shutil.copy(ROOT / "src" / "runtime.js", OUT / "runtime.js")
shutil.copytree(ROOT / "icons", OUT / "icons")

page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Push Pull">
<meta name="theme-color" content="#E3E6E4" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#191C1F" media="(prefers-color-scheme: dark)">
<meta name="data-through" content="{through}">
<title>Push Pull</title>
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/icon-180.png">
<link rel="icon" href="icons/icon-192.png">
<link rel="stylesheet" href="vendor/fonts.css">
{helmet}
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
    "background_color": "#E3E6E4",
    "theme_color": "#15171A",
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
