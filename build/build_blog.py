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

Articolele din data/blog_manual.json (adaugate de rutina care publica articolul, din Chrome) intra mereu in index,
si cand /blog e inca in cache, si cand Cloudflare blocheaza robotul (403). Formatul unui articol:
  {"u", "t", "img", "x", "d", "m", "c", "cs", "links": [adresele din corpul articolului, in ordine]}
Cand /blog nu se poate citi de cel putin 2 zile (campul "live" din blog.json), scriptul pune blog_stale=true
in GITHUB_OUTPUT, iar workflow-ul deschide un issue.
"""
import datetime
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
MANUAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "blog_manual.json")
STALE_DAYS = 2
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


def load_manual():
    """Articolele adaugate de mana (data/blog_manual.json), cu linkurile din corp pentru blog-pr.json."""
    try:
        data = json.load(open(MANUAL, encoding="utf-8"))
    except FileNotFoundError:
        return []
    out = []
    for p in data.get("posts", []):
        p = dict(p)
        if not p.get("u") or not p.get("t"):
            continue
        p["_links"] = list(p.pop("links", []) or [])
        p["x"] = cut(p.get("x"))
        for k, v in (("img", ""), ("x", ""), ("d", ""), ("m", 0), ("c", "")):
            p.setdefault(k, v)
        p.setdefault("cs", slug(p["c"]) if p.get("c") else "")
        out.append(p)
    return out


def set_output(**kw):
    path = os.environ.get("GITHUB_OUTPUT")
    if not path:
        return
    with open(path, "a", encoding="utf-8") as f:
        for k, v in kw.items():
            f.write("%s=%s\n" % (k, str(v).replace("\n", " ")))


def days_since(d):
    try:
        return (datetime.date.today() - datetime.date.fromisoformat(d[:10])).days
    except (TypeError, ValueError):
        return 999


def main(dst, idx_path=None, pr_dst=None):
    today = time.strftime("%Y-%m-%d")
    manual = load_manual()
    error = ""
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
        have = {p["u"] for p in posts}
        extra = [p for p in manual if p["u"] not in have]
        if extra:
            print(len(extra), "articole din blog_manual.json (lipsesc inca din /blog)")
        posts += extra
        posts.sort(key=lambda p: p.get("d") or "", reverse=True)
        if idx_path and pr_dst:
            try:
                build_pr(posts, idx_path, pr_dst)
            except Exception as e:
                print("::warning::blog-pr.json nu s-a putut construi:", e)
        for p in posts:
            p.pop("_links", None)
        out = {"updated": today, "live": today, "posts": posts}
    except Exception as e:
        error = str(e)
        print("::warning::Blog indisponibil (", e, "), se pastreaza indexul publicat")
        out = json.loads(get(PREV))
        out.setdefault("live", out.get("updated", ""))
        prev_pr = None
        if pr_dst:
            try:
                prev_pr = json.loads(get(PREV.replace("blog.json", "blog-pr.json")))
            except Exception as e2:
                print("::warning::nici blog-pr.json anterior nu e disponibil:", e2)
        have = {p["u"] for p in out.get("posts", [])}
        extra = [p for p in manual if p["u"] not in have]
        if extra:
            print(len(extra), "articole adaugate din blog_manual.json")
            if idx_path and pr_dst:
                try:
                    build_pr(extra, idx_path, pr_dst + ".manual")
                    add = json.load(open(pr_dst + ".manual", encoding="utf-8"))
                    os.remove(pr_dst + ".manual")
                    prev_pr = prev_pr or {"posts": {}, "prods": {}}
                    prev_pr.setdefault("posts", {}).update(add["posts"])
                    prev_pr.setdefault("prods", {}).update(add["prods"])
                    prev_pr["updated"] = today
                except Exception as e3:
                    print("::warning::blog-pr.json: articolele manuale nu s-au putut adauga:", e3)
            for p in extra:
                p.pop("_links", None)
            out["posts"] = extra + out.get("posts", [])
            out["posts"].sort(key=lambda p: p.get("d") or "", reverse=True)
            out["updated"] = today
        if pr_dst and prev_pr is not None:
            json.dump(prev_pr, open(pr_dst, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(out["posts"]), "articole ->", dst)
    stale = bool(error) and days_since(out.get("live")) >= STALE_DAYS
    msg = ("/blog nu se poate citi din GitHub Actions din %s (%s). Articolele noi intra in index doar prin "
           "data/blog_manual.json." % (out.get("live") or "?", error)) if stale else ""
    if stale:
        print("::error::" + msg)
    set_output(blog_stale="true" if stale else "false", blog_msg=msg)


if __name__ == "__main__":
    main(*sys.argv[1:4])
