"""Harta mica de recenzii pentru casetele de produs de pe site (stele + numar).

  python3 build_rt.py dist/so/index.json dist/so/rt.json

Cheia este ultima parte din adresa produsului (ex. "cystone-tractul-urinar-himalaya.html"),
pentru ca acelasi produs apare pe site si cu, si fara calea categoriei.
Valoarea este [nota medie, numar recenzii]; produsele fara recenzii lipsesc.
"""
import json
import sys
from urllib.parse import urlparse


def main(src, dst):
    items = json.load(open(src, encoding="utf-8"))
    out = {}
    for x in items:
        if not x.get("rc"):
            continue
        slug = urlparse(x.get("u") or "").path.rstrip("/").rsplit("/", 1)[-1].lower()
        if not slug:
            continue
        prev = out.get(slug)
        if not prev or x["rc"] > prev[1]:
            out[slug] = [x["r"], x["rc"]]
    json.dump(out, open(dst, "w", encoding="utf-8"), separators=(",", ":"))
    print(len(out), "produse cu recenzii ->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
