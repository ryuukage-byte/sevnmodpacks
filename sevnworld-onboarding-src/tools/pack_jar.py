"""Packs sevnworld-onboarding-src into a mod jar (META-INF, pack.mcmeta, data, assets).

Run from sevnworld-onboarding-src:  python -I tools/pack_jar.py <output.jar>
Every JSON file is parsed first, so a broken file never ends up in the jar.
"""
import json
import os
import sys
import zipfile

out = sys.argv[1]
entries = ["pack.mcmeta"]
for top in ("META-INF", "data", "assets"):
    for root, _, files in os.walk(top):
        entries += [os.path.join(root, f) for f in files]

for e in entries:
    if e.endswith(".json") or e.endswith(".mcmeta"):
        with open(e, encoding="utf-8") as f:
            json.load(f)

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for e in sorted(entries):
        z.write(e, e.replace(os.sep, "/"))
print(f"{len(entries)} files -> {out}")
