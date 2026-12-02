#!/usr/bin/env python3
"""Generic checks: sitemap pages 200, SEO, CSP-safety, headers, robots/_headers/_redirects/verification, exposed files,
banned names/secrets, legal pages, external links (notes only).
Usage: python3 tests/check.py [base_url]  (default http://127.0.0.1:8820)"""
import json, os, re, sys, urllib.request, urllib.error
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import conf as C

args = [a for a in sys.argv[1:] if not a.startswith("--")]
BASE = (args[0] if args else "http://127.0.0.1:8820").rstrip("/")
DIST = os.path.join(os.path.dirname(__file__), "..", "dist")
ORIGIN = f"https://{C.PROJECT}.pages.dev"
fails, notes = [], []
fail = fails.append
UA = {"User-Agent": f"Mozilla/5.0 ({C.PROJECT} linkcheck; {C.EMAIL})"}

def get(url, method="GET"):
    import time
    for i in range(3):
        st, h, b = _get(url, method)
        if st not in (0, 502, 503, 504, 520, 522, 524): return st, h, b
        notes.append(f"retry {st} {url}"); time.sleep(1.5)
    return st, h, b

def _get(url, method="GET"):
    req = urllib.request.Request(url, method=method, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read() if method != "HEAD" else b""
    except urllib.error.HTTPError as ex:
        return ex.code, {k.lower(): v for k, v in ex.headers.items()}, ex.read()
    except Exception as ex:
        return 0, {}, str(ex).encode()

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links=[]; s.inline=0; s.style=0; s.handlers=0; s.meta={}; s.canon=None; s.title=""; s._t=False; s._ld=False; s.ld=[]; s.h1=0
    def handle_starttag(s, tag, a):
        a = dict(a)
        if "style" in a: s.style += 1
        if any(k.startswith("on") for k in a): s.handlers += 1
        if tag == "style": s.style += 1
        if tag == "a" and a.get("href"): s.links.append(a["href"])
        if tag == "link" and a.get("href"):
            s.links.append(a["href"])
            if a.get("rel") == "canonical": s.canon = a["href"]
        if tag == "script":
            if a.get("type") == "application/ld+json": s._ld = True; s.ld.append("")
            elif a.get("src"): s.links.append(a["src"])
            else: s.inline += 1
        if tag == "img" and a.get("src"): s.links.append(a["src"])
        if tag == "meta": s.meta[a.get("property") or a.get("name")] = a.get("content")
        if tag == "title": s._t = True
        if tag == "h1": s.h1 += 1
    def handle_endtag(s, tag):
        if tag == "title": s._t = False
        if tag == "script": s._ld = False
    def handle_data(s, d):
        if s._t: s.title += d
        if s._ld: s.ld[-1] += d

# 1. sitemap pages
st, _, sm = get(BASE + "/sitemap.xml")
if st != 200: fail(f"sitemap.xml {st}")
locs = re.findall(r"<loc>([^<]+)</loc>", sm.decode())
local_locs = re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(DIST, "sitemap.xml")).read())
if len(locs) != len(local_locs) or not locs: fail(f"sitemap urls live {len(locs)} vs dist {len(local_locs)}")
pages = {}
for loc in locs:
    if not loc.startswith(ORIGIN): fail(f"sitemap loc off-origin {loc}")
    path = urlparse(loc).path
    st, h, body = get(BASE + path)
    if st != 200: fail(f"{path} -> {st}"); continue
    pages[path] = body.decode("utf-8", "replace")
for extra in ["/404.html", "/robots.txt", "/llms.txt", "/assets/style.css", "/og/og-default.png"] + list(getattr(C, "EXTRA_FILES", [])):
    st, _, _ = get(BASE + extra)
    if st != 200: fail(f"{extra} -> {st}")
# exposed files must not be served
for bad in ["/.env", "/.git/HEAD", "/package.json", "/src/conf.py", "/tests/check.py", "/.dev.vars"]:
    st, _, body = get(BASE + bad)
    if st == 200 and b"Page not found" not in body: fail(f"exposed {bad} -> {st}")

# 2. per-page SEO / CSP-safety
ext = set(); titles = {}
for path, html in pages.items():
    p = P(); p.feed(html)
    t = p.title.strip()
    if not t or len(t) > 60: fail(f"{path} title len {len(t)}: {t!r}")
    titles.setdefault(t, []).append(path)
    d = p.meta.get("description") or ""
    if not (120 <= len(d) <= 160): fail(f"{path} meta description len {len(d)}")
    if p.h1 != 1: fail(f"{path} h1 count {p.h1}")
    if p.canon != ORIGIN + path: fail(f"{path} canonical {p.canon}")
    if p.inline or p.style or p.handlers: fail(f"{path} inline script/style/handler ({p.inline},{p.style},{p.handlers})")
    if p.meta.get("robots") != "index,follow": fail(f"{path} robots meta {p.meta.get('robots')}")
    if not p.meta.get("og:image"): fail(f"{path} og:image missing")
    for ld in p.ld:
        try: json.loads(ld)
        except Exception: fail(f"{path} bad JSON-LD")
    for l in p.links:
        u = urlparse(urljoin(BASE + path, l))
        if u.scheme in ("http", "https") and u.netloc != urlparse(BASE).netloc: ext.add(l.split("#")[0])
        elif l.startswith("/") or u.netloc == urlparse(BASE).netloc:
            q = u.path + (("?" + u.query) if u.query else "")
            if q not in pages:
                st, _, _ = get(BASE + q)
                if st != 200: fail(f"{path} internal link {l} -> {st}")
for t, ps in titles.items():
    if len(ps) > 1: fail(f"duplicate title {t!r}: {ps}")

# 3. headers
st, h, _ = get(BASE + "/")
for k in ["content-security-policy", "strict-transport-security", "x-content-type-options", "x-frame-options", "referrer-policy", "permissions-policy"]:
    if k not in h: fail(f"header {k} missing on /")
if "x-powered-by" in h: fail("x-powered-by leak")
if "set-cookie" in h: fail("cookie set on /")
csp = h.get("content-security-policy", "")
for frag in ["default-src 'none'", "script-src 'self'", "frame-ancestors 'none'", "object-src 'none'", "connect-src " + " ".join(["'self'"] + list(C.CONNECT_SRC))]:
    if frag not in csp: fail(f"CSP missing {frag}")
if "unsafe" in csp: fail("CSP has unsafe-*")
if h.get("x-frame-options", "").upper() != "DENY": fail("x-frame-options")
if h.get("x-content-type-options", "").lower() != "nosniff": fail("nosniff")
if "max-age=31536000" not in h.get("strict-transport-security", ""): fail("hsts max-age")

# 4. robots / _headers / _redirects / verification
robots = open(os.path.join(DIST, "robots.txt")).read()
if "Disallow" in robots: fail("robots.txt has Disallow lines (no private paths)")
if "sitemap.xml" not in robots: fail("robots sitemap")
hdrs = open(os.path.join(DIST, "_headers")).read()
if f"https://:version.{C.PROJECT}.pages.dev/*" not in hdrs or "X-Robots-Tag: noindex" not in hdrs: fail("deploy-id noindex rule")
llms = open(os.path.join(DIST, "llms.txt")).read()
if C.OPERATOR not in llms or C.EMAIL not in llms: fail("llms operator/contact")

# 5. banned terms, secrets
banned = [r"sb_secret", r"service_role", r"eyJ[A-Za-z0-9_-]{20,}", r"api[_-]?key\s*[:=]", r"sk_(live|test)_", r"whsec_", r"re_[A-Za-z0-9]{20,}"]
for root, _, files in os.walk(DIST):
    for fn in files:
        if fn.endswith(".png"): continue
        txt = open(os.path.join(root, fn), encoding="utf-8", errors="replace").read()
        for b in banned:
            if re.search(b, txt, re.I): fail(f"banned/secret pattern {b} in {os.path.relpath(os.path.join(root, fn), DIST)}")

# 6. legal pages
def text(path):
    return re.sub(r"<[^>]+>", " ", pages.get(path, ""))
pv = text("/privacy/"); tm = text("/terms/")
for k in ["CCPA", "COPPA", "CAN-SPAM", "no cookies", "Diamond Ray Inc", "support@liteflow.app"]:
    if k.lower() not in pv.lower(): fail(f"privacy missing {k}")
for k in ["Accuracy and no reliance", "No affiliation or endorsement", "Limitation of liability", "California law"] + list(getattr(C, "TERMS_MUST", [])):
    if k.lower() not in tm.lower(): fail(f"terms missing {k}")
for path in pages:
    if C.DISCLAIMER[:40] not in pages[path]: fail(f"{path} footer disclaimer missing")

# 7. external links (notes only; some official sites block bots)
from concurrent.futures import ThreadPoolExecutor
def _ext(u):
    req = urllib.request.Request(u, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return r.status, u
    except urllib.error.HTTPError as ex: return ex.code, u
    except Exception: return 0, u
own = [u for u in ext if not u.startswith(ORIGIN)]
with ThreadPoolExecutor(12) as ex_:
    bad_ext = [f"{st} {u}" for st, u in ex_.map(_ext, sorted(own)) if st != 200]
if bad_ext: notes.append("external non-200 (check in browser): " + "; ".join(bad_ext))

print(f"base {BASE}: {len(pages)} sitemap pages, {len(ext)} external links")
for n in notes: print("NOTE:", n)
if fails:
    print("FAILURES:"); [print(" -", f) for f in fails]; sys.exit(1)
print("ALL CHECKS PASSED")
