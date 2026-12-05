"""Indexul blogului suplimenteoriginale.ro pentru pagina /blog (stil Provitamine).

  python3 build_blog.py dist/so/blog.json

Citeste lista de articole din paginile /blog, /blog?p=1, ... si, pentru fiecare articol,
datele din schema BlogPosting (data, numar de cuvinte, descriere) si categoria din breadcrumb.
Iesire: {"updated": "...", "posts": [{u, t, img, x, d, m, c, cs}]} sortat de la cel mai nou.
  u = adresa, t = titlu, img = poza, x = rezumat, d = data publicarii (YYYY-MM-DD),
  m = minute de citit, c = categoria (nume), cs = categoria (slug pentru filtrare).
Daca site-ul nu raspunde, se pastreaza indexul publicat anterior (fisierul nu se suprascrie gol).
"""
import html
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

BASE = "https://www.suplimenteoriginale.ro"
PREV = "https://suplimenteoriginale-stack.github.io/cautare-launcher/so/blog.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; so-blog-index/1.0)"}


def get(url, tries=3):
    url = urllib.parse.quote(url, safe=":/?=&%#")
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
        except Exception:
            if t == tries - 1:
                raise
            time.sleep(3 * (t + 1))


def text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def slug(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def list_posts():
    posts, seen = [], set()
    for p in range(0, 30):
        page = get(BASE + "/blog" + (f"?p={p}" if p else ""))
        boxes = page.split('class="-g-post-box"')[1:]
        new = 0
        for b in boxes:
            m = re.search(r'class="-g-post-title"><a href="([^"]+)">(.*?)</a>', b, re.S)
            if not m:
                continue
            url = html.unescape(m.group(1))
            if url in seen:
                continue
            seen.add(url); new += 1
            img = re.search(r'<img[^>]+src="([^"]+)"', b)
            body = b[m.end():]
            body = body.split('class="-g-post-readMore"')[0]
            x = text(body.rsplit("<a", 1)[0] if body.rstrip().endswith("<a") else body)
            x = re.sub(r"^(Sursa foto:\s*\S+\s*)?(Actualizat la:\s*\d{1,2}\s+\w+\s+\d{4}\s*)?", "", x).strip()
            x = re.sub(r"\.{3,}\s*$", "…", x)
            posts.append({"u": url, "t": text(m.group(2)), "img": html.unescape(img.group(1)) if img else "", "x": x})
        if not new:
            break
    return posts


def cut(s, n=240):
    s = (s or "").strip()
    if len(s) <= n:
        return s
    return s[:n].rsplit(" ", 1)[0].rstrip(" ,.;:") + "…"


def details(p):
    page = get(p["u"])
    d, words, cat = "", 0, ""
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            o = json.loads(blk)
        except Exception:
            continue
        for it in (o if isinstance(o, list) else [o]):
            if not isinstance(it, dict):
                continue
            if it.get("@type") == "BlogPosting":
                d = (it.get("datePublished") or it.get("dateCreated") or "")[:10]
                try:
                    words = int(it.get("wordCount") or 0)
                except ValueError:
                    words = 0
                desc = text(it.get("description") or "")
                if len(desc) > 40 and (not p.get("x") or p["x"].lower().startswith("cuprins")):
                    p["x"] = desc
                if not p.get("img") and isinstance(it.get("image"), str):
                    p["img"] = it["image"]
            if it.get("@type") == "BreadcrumbList":
                el = sorted(it.get("itemListElement") or [], key=lambda e: e.get("position", 0))
                names = [(e.get("item") or {}).get("name", "") for e in el]
                # Home, Blog, [categorii...], articol -> categoria directa a articolului
                if len(names) >= 4:
                    cat = names[-2]
    p["x"] = cut(p.get("x"))
    p["d"] = d
    p["m"] = max(1, round(words / 200)) if words else 0
    p["c"] = cat
    p["cs"] = slug(cat) if cat else ""
    return p


def main(dst):
    try:
        posts = list_posts()
        if len(posts) < 5:
            raise RuntimeError("prea putine articole: %d" % len(posts))
        for p in posts:
            try:
                details(p)
            except Exception as e:
                print("::warning::", p["u"], e)
                p.update({"d": "", "m": 0, "c": "", "cs": ""})
            time.sleep(0.3)
        posts.sort(key=lambda p: p.get("d") or "", reverse=True)
        out = {"updated": time.strftime("%Y-%m-%d"), "posts": posts}
    except Exception as e:
        print("::warning::Blog indisponibil (", e, "), se pastreaza indexul publicat")
        out = json.loads(get(PREV))
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(out["posts"]), "articole ->", dst)


if __name__ == "__main__":
    main(sys.argv[1])
