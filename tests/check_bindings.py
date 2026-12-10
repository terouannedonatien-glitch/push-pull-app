#!/usr/bin/env python3
"""Vérifie que le gabarit de l'app utilise toutes les données affichées par le dashboard."""
import re, sys, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "source/Main.dc.html").read_text(encoding="utf-8")
old = re.search(r"</helmet>(.*?)</x-dc>", src, re.S).group(1)
old = re.sub(r'hint-[a-z-]+="[^"]*"', "", old)
spec = importlib.util.spec_from_file_location("b", ROOT / "build.py")
# reprend la fonction expand sans lancer le build complet
code = (ROOT / "build.py").read_text(encoding="utf-8").split("template = expand(")[0]
ns = {"__file__": str(ROOT / "build.py")}
exec(code, ns)
new = ns["expand"]((ROOT / "design/template.html").read_text(encoding="utf-8"))
def keys(t): return set(re.findall(r"\{\{\s*([^{}]+?)\s*\}\}", t))
missing = sorted(keys(old) - keys(new))
extra = sorted(keys(new) - keys(old))
print("liaisons dashboard :", len(keys(old)), "| app :", len(keys(new)))
print("absentes de l'app  :", missing or "aucune")
print("nouvelles dans l'app:", extra or "aucune")
sys.exit(1 if missing or extra else 0)
