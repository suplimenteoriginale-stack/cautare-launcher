"""Indexul blogului suplimenteoriginale.ro pentru pagina /blog (stil Provitamine).

  python3 build_blog.py dist/so/blog.json [dist/so/index.json dist/so/blog-pr.json]

Citeste lista de articole din paginile /blog, /blog?p=1, ... si, pentru fiecare articol,
datele din schema BlogPosting (data, numar de cuvinte, descriere) si categoria din breadcrumb.
Iesire: {"updated": "...", "posts": [{u, t, img, x, d, m, c, cs}]} sortat de la cel mai nou.
  u = adresa, t = titlu, img = poza, x = rezumat, d = data publicarii (YYYY-MM-DD),
  m = minute de citit, c = categoria (nume), cs = categoria (slug pentru filtrare).
Cu indexul de produse dat, scrie si blog-pr.json pentru pagina articolului:
  {"posts": {slug-articol: {"pr": [id produse], "kw": "Magneziu", "cat": adresa categoriei}}, "prods": {id: {...}}}
  Produsele vin din linkurile din articol si din componentele de produse ale articolului (in ordine),
  apoi, pana la 8, din produsele in stoc care au cuvantul cheie in nume (cele cu mai multe recenzii primele).
Daca site-ul nu raspunde, se pastreaza indexul publicat anterior (fisierul nu se suprascrie gol).

Articolele noi: Gomag tine pagina /blog in cache pana la ~3 ore dupa publicare, in timp ce
pagina articolului raspunde imediat si sitemap_blog.xml se actualizeaza in ~20 de minute.
De aceea, pe langa /blog, se citesc si:
  - sitemap_blog.xml (articolele publice care lipsesc inca din /blog);
  - variabila BLOG_EXTRA (adrese de articole date manual, separate prin spatiu sau virgula;
    workflow-ul o completeaza din campul „articol” de la Run workflow).
Pentru acestea titlul, poza si rezumatul se iau direct din pagina articolului.
"""
import html
import json
import os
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


def same(u):
    return urllib.parse.unquote(html.unescape(u or "")).split("?")[0].split("#")[0].rstrip("/").lower()


def from_page(url):
    """Un articol care nu apare (inca) in /blog: datele vin din pagina lui."""
    page = get(url)
    def meta(prop):
        m = re.search(r'<meta[^>]+property="' + prop + r'"[^>]+content="([^"]*)"', page)
        return html.unescape(m.group(1)) if m else ""
    h1 = re.search(r'<h1[^>]*class="blog-title"[^>]*>(.*?)</h1>', page, re.S)
    t = text(h1.group(1)) if h1 else re.sub(r"\s+-\s+Suplimenteoriginale\.ro\s*$", "", meta("og:title"))
    i = page.find('class="-g-post-content-detail"')
    body = page[i:i + 20000] if i > 0 else ""
    body = re.sub(r"<style.*?</style>", " ", body, flags=re.S)
    x = text(body.split(">", 1)[1] if ">" in body else body)
    x = re.sub(r"^(Sursa foto:\s*\S+\s*)?(Actualizat la:\s*\d{1,2}\s+\w+\s+\d{4}\s*)?", "", x).strip()
    if not t:
        raise RuntimeError("pagina fara titlu")
    return {"u": url, "t": t, "img": meta("og:image"), "x": x[:400]}


def extra_urls():
    urls = []
    for u in re.split(r"[\s,]+", os.environ.get("BLOG_EXTRA", "")):
        if u.startswith(BASE + "/blog/") and u.endswith(".html"):
            urls.append(u)
    try:
        sm = get(BASE + "/sitemap_blog.xml")
        urls += [html.unescape(u) for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm)
                 if re.search(r"/blog/[^/]+\.html$", u) and "/en/" not in u]
    except Exception as e:
        print("::warning::sitemap_blog.xml indisponibil:", e)
    return urls


def add_missing(posts):
    have = {same(p["u"]) for p in posts}
    for u in extra_urls():
        if same(u) in have:
            continue
        have.add(same(u))
        try:
            posts.append(from_page(u))
            print("articol adaugat din afara /blog:", u)
        except Exception as e:
            print("::warning::", u, "nu s-a putut citi:", e)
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
    i = page.find('class="-g-post-content-detail"')
    j = page.find('wordpress-articles-h', i)
    body = page[i:j if j > 0 else None] if i > 0 else ""
    p["_links"] = [html.unescape(x) for x in re.findall(r'href="(https://www\.suplimenteoriginale\.ro/[^"#]+)"', body)]
    p["x"] = cut(p.get("x"))
    p["d"] = d
    p["m"] = max(1, round(words / 200)) if words else 0
    p["c"] = cat
    p["cs"] = slug(cat) if cat else ""
    return p


SKIP = ("politica", "despre-noi", "livrare", "termeni", "contact", "wishlist", "retur", "cont", "cos", "blog", "anpc", "gdpr", "cookies")
UNITS = r"(?:capsule|caps|tablete|comprimate|softgels|softgel|plicuri|gume|pastile|g|kg|ml|l|doze|portii)"


def last_seg(u):
    return urllib.parse.unquote(u.split("?")[0].rstrip("/").rsplit("/", 1)[-1]).lower()


def clean_title(t):
    t = re.sub(r"\s+\d{2}\.\d{4}\s*$", "", t or "").strip()
    t = re.sub(r"\s+SWU?\d+\s*$", "", t).strip()
    m = re.match(r"^(.*?,\s*\d+(?:[.,]\d+)?\s*" + UNITS + r")\b", t, re.I)
    return (m.group(1) if m else t).strip(" ,")


ACRONIME = {"MSM", "NAC", "CLA", "GABA", "DHA", "EPA", "DIM", "PQQ", "MCT", "HMB", "BCAA", "DHEA", "ALA", "ZMA", "HTP", "5-HTP"}


def keyword(p):
    t = re.split(r"\s*[:|–-]\s+|\s+-\s*", p.get("t", ""))[0].strip()
    if 0 < len(t.split()) <= 3:
        # titlurile noi pastreaza scrierea (Vitamina C, MSM); titlurile vechi, scrise cu majuscule,
        # trec la litere mici, mai putin codurile (C, D3, B12, Q10)
        if t.isupper():
            t = " ".join(w if len(w) == 1 or w in ACRONIME or any(ch.isdigit() for ch in w) else w.lower() for w in t.split())
        return t[:1].upper() + t[1:]
    return p.get("c") or ""


def norm(s):
    return slug(s or "").replace("-", " ")


def build_pr(posts, idx_path, dst):
    idx = json.load(open(idx_path, encoding="utf-8"))
    by_seg = {}
    for x in idx:
        by_seg.setdefault(last_seg(x["u"]), x)
    used, out = {}, {}
    for p in posts:
        links = p.pop("_links", [])
        kw = keyword(p)
        cat = ""
        pr, groups = [], set()

        def add(x):
            if not x or not x.get("a") or x["id"] in pr or (x.get("g") and x["g"] in groups):
                return
            pr.append(x["id"]); groups.add(x.get("g")); used[x["id"]] = x

        for u in links:
            seg = last_seg(u)
            if seg.endswith(".html"):
                add(by_seg.get(seg))
            elif not cat and seg and "/blog/" not in u and not any(k in seg for k in SKIP) and "/produse/" not in u:
                cat = u
        if kw and len(pr) < 8:
            k = norm(kw)
            cand = [x for x in idx if x.get("a") and k and (" " + k + " ") in (" " + norm(x["t"]) + " ")]
            cand.sort(key=lambda x: (-(x.get("rc") or 0), -(x.get("r") or 0)))
            for x in cand:
                if len(pr) >= 8:
                    break
                add(x)
        if not cat and kw:
            cat = BASE + "/produse?c=" + urllib.parse.quote(kw)
        out[last_seg(p["u"])] = {"pr": pr[:8], "kw": kw, "cat": cat}
    prods = {i: {"t": clean_title(x["t"]), "b": x.get("b", ""), "p": x.get("p"), "op": x.get("op"), "img": x.get("img", ""),
                 "u": x["u"], "r": x.get("r") or 0, "rc": x.get("rc") or 0} for i, x in used.items()}
    json.dump({"updated": time.strftime("%Y-%m-%d"), "posts": out, "prods": prods}, open(dst, "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    print(len(out), "articole,", len(prods), "produse ->", dst)


def main(dst, idx_path=None, pr_dst=None):
    try:
        posts = list_posts()
        if len(posts) < 5:
            raise RuntimeError("prea putine articole: %d" % len(posts))
        add_missing(posts)
        for p in posts:
            try:
                details(p)
            except Exception as e:
                print("::warning::", p["u"], e)
                p.update({"d": "", "m": 0, "c": "", "cs": ""})
            time.sleep(0.3)
        posts.sort(key=lambda p: p.get("d") or "", reverse=True)
        if idx_path and pr_dst:
            try:
                build_pr(posts, idx_path, pr_dst)
            except Exception as e:
                print("::warning::blog-pr.json nu s-a putut construi:", e)
        for p in posts:
            p.pop("_links", None)
        out = {"updated": time.strftime("%Y-%m-%d"), "posts": posts}
    except Exception as e:
        print("::warning::Blog indisponibil (", e, "), se pastreaza indexul publicat")
        out = json.loads(get(PREV))
        if pr_dst:
            try:
                open(pr_dst, "w", encoding="utf-8").write(get(PREV.replace("blog.json", "blog-pr.json")))
            except Exception as e2:
                print("::warning::nici blog-pr.json anterior nu e disponibil:", e2)
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(out["posts"]), "articole ->", dst)


if __name__ == "__main__":
    main(*sys.argv[1:4])
