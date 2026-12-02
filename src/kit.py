#!/usr/bin/env python3
"""Shared static-site kit (Diamond Ray Inc traffic builds). Imports conf.py from the same folder."""
import html as H
import json
import os
import shutil

import conf as C

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(os.path.dirname(HERE), "dist")
PROJECT = os.environ.get("CF_PAGES_PROJECT", C.PROJECT)
ORIGIN = os.environ.get("SITE_ORIGIN", f"https://{PROJECT}.pages.dev")
URLS = []


def e(s):
    return H.escape(str(s), quote=True)


def fit_title(t):
    t = " ".join(t.split())
    if C.SITE not in t and len(f"{t} | {C.SITE}") <= 60:
        t = f"{t} | {C.SITE}"
    if len(t) > 60:
        cut = t[:60]
        t = (cut.rsplit(" ", 1)[0] if " " in cut else cut).rstrip(" |—–-:,")
    return t


def fit_desc(d, lo=120, hi=160):
    d = " ".join(d.split())
    if len(d) < lo:
        d = d.rstrip(".") + ". " + C.DESC_PAD
    if len(d) > hi:
        cut = d[:hi]
        d = (cut.rsplit(" ", 1)[0] if " " in cut else cut).rstrip(".,;: ") + "."
    return d


def crumbs_schema(cr):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i, "name": l, **({"item": ORIGIN + h} if h else {})} for i, (l, h) in enumerate(cr, 1)]}


def faq_schema(qa):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}


def app_schema(name, desc, path="/"):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "url": ORIGIN + path, "description": desc,
            "applicationCategory": C.APP_CATEGORY, "operatingSystem": "Any", "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "publisher": {"@type": "Organization", "name": C.OPERATOR, "email": C.EMAIL}}


def org_schema():
    return {"@context": "https://schema.org", "@type": "Organization", "name": C.OPERATOR, "email": C.EMAIL, "url": ORIGIN + "/"}


def page(rel, title, desc, body, crumbs=None, schemas=None, scripts=None, noindex=False):
    path = "/" if rel == "index.html" else "/" + rel.replace("index.html", "")
    canon = ORIGIN + path
    ft = fit_title(title)
    dd = fit_desc(desc)
    robots = "noindex,follow" if noindex else "index,follow"
    if crumbs and not schemas:
        schemas = [crumbs_schema(crumbs)]
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, separators=(",", ":"))}</script>' for s in (schemas or []))
    crumb = ""
    if crumbs:
        parts = [e(l) if (i == len(crumbs) - 1 or not h) else f'<a href="{e(h)}">{e(l)}</a>' for i, (l, h) in enumerate(crumbs)]
        crumb = '<nav class="crumbs" aria-label="Breadcrumb">' + " &rsaquo; ".join(parts) + "</nav>"
    sc = "".join(f'<script src="{e(s)}" defer></script>' for s in (scripts or []))
    nav = "".join(f'<a href="{e(h)}">{e(l)}</a>' for l, h in C.NAV)
    foot = "".join(f'<a href="{e(h)}">{e(l)}</a>' for l, h in C.FOOT)
    rel_links = "".join(f'<a class="btn ghost" href="{e(u)}" rel="noopener">{e(l)}</a>' for l, u in C.RELATED)
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(ft)}</title>
<meta name="description" content="{e(dd)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{e(canon)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(C.SITE)}">
<meta property="og:title" content="{e(ft)}">
<meta property="og:description" content="{e(dd)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{ORIGIN}/og/og-default.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
{ld}
{sc}
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header class="site"><div class="wrap">
<a class="brand" href="/">{e(C.SITE)} <span>{e(C.BRAND_TAG)}</span></a>
<nav class="top" aria-label="Primary">{nav}</nav>
</div></header>
<div class="notice" role="note"><div class="wrap"><strong>{e(C.NOTICE_LABEL)}</strong> {e(C.NOTICE)}</div></div>
<main id="main"><div class="wrap">
{crumb}
{body}
<aside class="shop" aria-label="Related free tools">
<h2>{e(C.RELATED_H2)}</h2>
<div class="btns">{rel_links}</div>
<p class="small">Free companion tools from {e(C.OPERATOR)}.</p>
</aside>
</div></main>
<footer class="site"><div class="wrap">
<p><strong>{e(C.OPERATOR)}</strong> &middot; Contact: <a href="mailto:{e(C.EMAIL)}">{e(C.EMAIL)}</a> &middot; {e(C.CHECKED_LABEL)} {e(C.CHECKED_TXT)}.</p>
<p>{foot}<a href="/about/">About</a><a href="/privacy/">Privacy (CCPA)</a><a href="/terms/">Terms &amp; No-Reliance</a></p>
<p class="small">{e(C.DISCLAIMER)}</p>
</div></footer>
</body>
</html>
"""
    out = os.path.join(DIST, rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    if not noindex:
        URLS.append(path)


def build_about(extra=""):
    body = f"""
<h1>About {e(C.SITE)}</h1>
<p>{C.ABOUT_HTML}</p>
{extra}
<p>{e(C.SITE)} is run by <strong>{e(C.OPERATOR)}</strong>. Contact: <a href="mailto:{e(C.EMAIL)}">{e(C.EMAIL)}</a>. Names of companies and products are used only to describe them; trademarks belong to their owners, and no affiliation or endorsement is implied.</p>
"""
    cr = [("Home", "/"), ("About", None)]
    page("about/index.html", f"About {C.SITE}", C.ABOUT_DESC, body, cr, [crumbs_schema(cr), org_schema()])


def build_legal():
    ext = "".join(f"<li>{x}</li>" for x in C.PRIVACY_EXTERNAL)
    privacy = f"""
<h1>Privacy Notice</h1>
<p>Effective {e(C.EFFECTIVE_TXT)}. Operated by {e(C.OPERATOR)} (<a href="mailto:{e(C.EMAIL)}">{e(C.EMAIL)}</a>).</p>
<h2>What stays in your browser</h2>
<p>{C.PRIVACY_LOCAL}</p>
<h2>What leaves your browser</h2>
<ul class="facts">{ext}<li><strong>Hosting:</strong> this site is served by Cloudflare Pages, which keeps standard request logs (such as IP address and time).</li></ul>
<h2>Cookies and tracking</h2>
<p>We set no cookies, write nothing to browser storage, and load no analytics, advertising or third-party scripts, fonts or pixels. Because nothing tracks you, there is no cookie banner.</p>
<h2>California privacy rights (CCPA / CPRA)</h2>
<p>We do not sell or share personal information. California residents may ask what we hold about them, or ask us to correct or delete it, by emailing <a href="mailto:{e(C.EMAIL)}">{e(C.EMAIL)}</a>. We will not discriminate against you for asking. Because this site collects no account, form or tracking data, we normally hold nothing about you.</p>
<h2>Children (COPPA)</h2>
<p>This site is not directed to children under 13, and we do not knowingly collect personal information from anyone under 13.</p>
<h2>Email (CAN-SPAM)</h2>
<p>This site has no email signup and sends no marketing email. If we ever add email alerts, they will need your opt-in and confirmation, clearly identify {e(C.OPERATOR)} as the sender, include a working unsubscribe link and a valid postal address, and honor opt-outs promptly.</p>
<p class="small">Questions: <a href="mailto:{e(C.EMAIL)}">{e(C.EMAIL)}</a>.</p>
"""
    extra = "".join(f"<h2>{i}. {t}</h2><p>{b}</p>" for i, (t, b) in enumerate(C.TERMS_SECTIONS, 3))
    n = 3 + len(C.TERMS_SECTIONS)
    terms = f"""
<h1>Terms of Use &amp; No-Reliance Disclaimer</h1>
<p>Effective {e(C.EFFECTIVE_TXT)}. Operated by {e(C.OPERATOR)}.</p>
<h2>1. Informational only. {e(C.NOT_ADVICE)}</h2>
<p>{C.TERMS_INFO}</p>
<h2>2. Accuracy and no reliance</h2>
<p>{C.TERMS_ACCURACY} Do not rely on this site as your only source. Always confirm with the official source, the business or a qualified professional before you act.</p>
{extra}
<h2>{n}. No affiliation or endorsement</h2>
<p>Company, product, agency and organization names are used only to identify them. Trademarks belong to their owners. Unless a page says so, we are not affiliated with, endorsed by or sponsored by anyone named here, and listing something is not a recommendation.</p>
<h2>{n + 1}. Limitation of liability and governing law</h2>
<p>The site is provided &ldquo;as is&rdquo; without warranty of any kind. To the fullest extent permitted by law, {e(C.OPERATOR)} is not liable for losses, fees, fines, penalties or other damages arising from use of this site. These terms are governed by California law. Questions: <a href="mailto:{e(C.EMAIL)}">{e(C.EMAIL)}</a>.</p>
"""
    cr = [("Home", "/"), ("Privacy", None)]
    page("privacy/index.html", "Privacy Notice (CCPA, COPPA, CAN-SPAM)",
         f"Privacy notice for {C.SITE}: {C.PRIVACY_DESC_BIT}, no cookies or trackers, CCPA rights, COPPA and CAN-SPAM. Operated by {C.OPERATOR}.",
         privacy, cr)
    cr = [("Home", "/"), ("Terms", None)]
    page("terms/index.html", "Terms of Use and No-Reliance Disclaimer",
         f"Terms for {C.SITE} by {C.OPERATOR}: informational only, {C.NOT_ADVICE.lower().rstrip('.')}, no reliance, no endorsement, no affiliation, California law.",
         terms, cr)


def build_404():
    page("404.html", "Page not found", f"This page was not found on {C.SITE}. Go back to the home page to use the free tool.",
         '<h1>Page not found</h1><p><a href="/">Go to the home page</a>.</p>', noindex=True)


def write_support(llms_text, config=None):
    os.makedirs(os.path.join(DIST, "assets"), exist_ok=True)
    for fn in os.listdir(os.path.join(HERE, "assets")):
        shutil.copy2(os.path.join(HERE, "assets", fn), os.path.join(DIST, "assets", fn))
    if config is not None:
        json.dump(config, open(os.path.join(DIST, "assets", "config.json"), "w"), separators=(",", ":"))
    for fn in os.listdir(os.path.join(HERE, "static")):
        sp = os.path.join(HERE, "static", fn)
        if os.path.isdir(sp):
            shutil.copytree(sp, os.path.join(DIST, fn), dirs_exist_ok=True)
        else:
            shutil.copy2(sp, os.path.join(DIST, fn))
    connect = " ".join(["'self'"] + list(C.CONNECT_SRC))
    csp = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
           f"connect-src {connect}; manifest-src 'self'; base-uri 'none'; form-action 'none'; "
           "frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests")
    hdr = f"""/*
  Content-Security-Policy: {csp}
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: accelerometer=(), autoplay=(), camera=(), geolocation=(), gyroscope=(), magnetometer=(), microphone=(), payment=(), usb=()
  Cross-Origin-Opener-Policy: same-origin
  Cross-Origin-Resource-Policy: same-origin

https://:version.{PROJECT}.pages.dev/*
  X-Robots-Tag: noindex

/404.html
  X-Robots-Tag: noindex

/404
  X-Robots-Tag: noindex

/assets/*
  Cache-Control: public, max-age=3600

/og/*
  Cache-Control: public, max-age=86400

/llms.txt
  Content-Type: text/plain; charset=utf-8
"""
    open(os.path.join(DIST, "_headers"), "w").write(hdr)
    open(os.path.join(DIST, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n")
    items = "".join(f"  <url><loc>{e(ORIGIN + u)}</loc><lastmod>{C.CHECKED}</lastmod></url>\n" for u in URLS)
    open(os.path.join(DIST, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}</urlset>\n')
    open(os.path.join(DIST, "llms.txt"), "w").write(llms_text)


def reset():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
