#!/usr/bin/env python3
"""Static generator for Sub Lock Registry -> ../dist."""
import json
import os
import re

import conf as C
import kit as K
from content import D, LEVELS
from kit import e

CATS = sorted({d["cat"] for d in D})


def cslug(c):
    return re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")


def badge(level):
    l, cls, _ = LEVELS[level]
    return f'<span class="badge {cls}">{e(l)}</span>'


def calc_form(d=None, fid="calc"):
    m = d.get("monthly") if d else None
    a = d.get("annual") if d else None
    billing = "monthly" if m else "annual"
    mm = 12 if d and d["level"] == "required" else 0
    return f"""
<form class="calc costcalc" id="{fid}" novalidate>
<h2>{"Cost of owning it with the plan" if d else "Device + subscription cost calculator"}</h2>
<div class="row3">
<div><label for="{fid}-device">Device price ($)</label><input id="{fid}-device" name="device" inputmode="decimal" placeholder="e.g. 299" value=""></div>
<div><label for="{fid}-monthly">Plan price per month ($)</label><input id="{fid}-monthly" name="monthly" inputmode="decimal" value="{m if m else ''}"></div>
<div><label for="{fid}-annual">Plan price per year ($)</label><input id="{fid}-annual" name="annual" inputmode="decimal" value="{a if a else ''}"></div>
<div><label for="{fid}-billing">Billing</label><select id="{fid}-billing" name="billing"><option value="monthly"{" selected" if billing == "monthly" else ""}>Monthly</option><option value="annual"{" selected" if billing == "annual" else ""}>Yearly</option></select></div>
<div><label for="{fid}-years">Years you expect to keep it</label><input id="{fid}-years" name="years" inputmode="decimal" value="3"></div>
<div><label for="{fid}-min">Required minimum months</label><input id="{fid}-min" name="minMonths" inputmode="numeric" value="{mm}"></div>
</div>
<div class="btns"><button class="btn" type="submit">Calculate total cost</button></div>
<div class="out" hidden aria-live="polite"></div>
<p class="small">Plan prices are pre-filled from the maker's page {"for this product " if d else ""}when we have them (checked {e(C.CHECKED_TXT)}). Enter the device price you see at checkout.</p>
</form>"""


def row(d):
    return (f'<tr data-cat="{e(cslug(d["cat"]))}" data-level="{e(d["level"])}"><td><a href="/devices/{e(d["slug"])}/">{e(d["name"])}</a></td>'
            f'<td>{e(d["cat"])}</td><td>{badge(d["level"])}</td><td>{e(d["plan"])}</td><td>{e(d["price_txt"])}</td>'
            f'<td><a href="{e(d["src"])}" rel="noopener nofollow">maker page</a><span class="src">checked {e(C.CHECKED)}</span></td></tr>')


def table(items):
    rows = "".join(row(d) for d in items)
    return f'<div class="tablewrap"><table><thead><tr><th>Product</th><th>Category</th><th>Lock level</th><th>Plan</th><th>Plan price (as listed)</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table></div>'


FAQ = [
    ("What is a subscription lock?", "A subscription lock is when a device you buy needs a paid plan for some or all of its main features, such as video recording, classes, insights or smart controls."),
    ("Where do the prices come from?", f"Each price and feature is quoted or summarized from the maker's own public page on {C.CHECKED_TXT}, with a link to that page. Promotions and regional prices are not shown."),
    ("Does a listing mean a product is bad?", "No. The lock level only describes how much of the product depends on a plan, based on the maker's own words. Many plans are optional or good value for some buyers."),
    ("How do I report an error?", f"Email {C.EMAIL} with the maker's page that shows the correct detail and we will review it."),
]


def build_home():
    copts = "".join(f'<option value="{e(cslug(c))}">{e(c)}</option>' for c in CATS)
    lopts = "".join(f'<option value="{k}">{e(v[0])}</option>' for k, v in LEVELS.items())
    faq = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in FAQ)
    body = f"""
<h1>Which Devices Lock Features Behind a Subscription?</h1>
<p class="lede">A free, dated registry of {len(D)} popular devices whose features depend on a paid plan. Every entry quotes the maker's own page and shows when we checked it, so you can see the full cost before you buy.</p>
<p class="hook">Rule of thumb: add the plan price for every year you expect to own the device. The <a href="/calculator/">cost calculator</a> does the math.</p>
<div class="filters" role="search">
<div><label for="f-cat">Category</label><br><select id="f-cat"><option value="">All categories</option>{copts}</select></div>
<div><label for="f-level">Lock level</label><br><select id="f-level"><option value="">All lock levels</option>{lopts}</select></div>
<div><span id="f-count" class="small" aria-live="polite"></span></div>
</div>
{table(D)}
<p class="small">Lock levels: <a href="/lock-levels/">how we label them</a>. Categories: {" &middot; ".join(f'<a href="/categories/{cslug(c)}/">{e(c)}</a>' for c in CATS)}.</p>
<h2>Frequently asked questions</h2>
{faq}
"""
    K.page("index.html", "Devices That Lock Features Behind a Subscription",
           f"Free registry of {len(D)} devices that need a paid plan for key features, from cameras to fitness gear. Prices quoted from maker pages, dated, with a cost calculator.",
           body, None, [K.app_schema(C.SITE, "Registry of consumer hardware whose features depend on paid plans, with a cost calculator."), K.faq_schema(FAQ), K.org_schema()], ["/assets/app.js"])


def build_devices():
    for d in D:
        lv = LEVELS[d["level"]]
        src2 = f'<li>Also: <a href="{e(d["src2"])}" rel="noopener nofollow">{e(d["src2_title"])}</a></li>' if d.get("src2") else ""
        same = [x for x in D if x["cat"] == d["cat"] and x is not d]
        rel = "".join(f'<li><a href="/devices/{e(x["slug"])}/">{e(x["name"])}</a> ({e(LEVELS[x["level"]][0].lower())})</li>' for x in same)
        body = f"""
<h1>{e(d["name"])}: Subscription and Plan Costs</h1>
<p class="lede">{badge(d["level"])} {e(lv[2])}</p>
<div class="tablewrap"><table><tbody>
<tr><th>Maker</th><td>{e(d["maker"])}</td></tr>
<tr><th>Plan</th><td>{e(d["plan"])}</td></tr>
<tr><th>Plan price (as listed)</th><td>{e(d["price_txt"])}</td></tr>
<tr><th>Needs the plan</th><td>{e(d["locked"])}</td></tr>
<tr><th>Without a plan</th><td>{e(d["free"])}</td></tr>
<tr><th>Commitment and renewal</th><td>{e(d["commit"])}</td></tr>
<tr><th>Checked</th><td>{e(C.CHECKED_TXT)}</td></tr>
</tbody></table></div>
<h2>Official source</h2>
<ul class="facts"><li><a href="{e(d["src"])}" rel="noopener nofollow">{e(d["src_title"])}</a></li>{src2}</ul>
<p class="note">Prices and features change. This summary is not affiliated with {e(d["maker"])}; read the maker's current page before you buy.</p>
{calc_form(d, "calc")}
{"<h2>Similar devices in " + e(d["cat"]) + "</h2><ul class='facts'>" + rel + "</ul>" if rel else ""}
"""
        cr = [("Registry", "/"), (d["cat"], f"/categories/{cslug(d['cat'])}/"), (d["name"], None)]
        K.page(f"devices/{d['slug']}/index.html", f"{d['name']} Subscription Cost",
               f"{d['name']}: what needs the {d['plan']} plan, the listed price, what works without it, and the full cost of owning it. Quoted from {d['maker']}'s page.",
               body, cr, scripts=["/assets/app.js"])


def build_categories():
    for c in CATS:
        items = [d for d in D if d["cat"] == c]
        body = f"""
<h1>{e(c)} With Subscription Plans</h1>
<p class="lede">{len(items)} {e(c.lower())} products in the registry, with the plan each maker lists and how much of the product depends on it.</p>
{table(items)}
<p><a class="btn" href="/calculator/">Work out the total cost</a></p>
"""
        cr = [("Registry", "/"), (c, None)]
        K.page(f"categories/{cslug(c)}/index.html", f"{c}: Subscription Lock List",
               f"{c} whose features depend on a paid plan: {', '.join(d['maker'] for d in items)}. Listed plan prices quoted from maker pages with check dates.",
               body, cr)


def build_calculator():
    body = f"""
<h1>Device Plus Subscription Cost Calculator</h1>
<p class="lede">Add the device price and the plan price over the years you expect to keep it. Set a minimum term if the maker requires one (for example 12 months).</p>
{calc_form(None, "calc")}
<h2>Pre-filled examples</h2>
<ul class="links">{"".join(f'<li><a href="/devices/{e(d["slug"])}/">{e(d["name"])}</a></li>' for d in D)}</ul>
<p>For buy-versus-rent and pay-once-versus-subscribe comparisons across more products, try the free <a href="https://lifetime-cost.pages.dev/" rel="noopener">Lifetime Cost calculator</a>.</p>
"""
    cr = [("Registry", "/"), ("Cost calculator", None)]
    K.page("calculator/index.html", "Device Plus Subscription Cost Calculator",
           "Free calculator: device price plus monthly or yearly plan over the years you keep it, with minimum terms. Runs in your browser; nothing is stored.",
           body, cr, [K.crumbs_schema(cr), K.app_schema("Device plus subscription cost calculator", "Total cost of a device and its plan.", "/calculator/")], ["/assets/app.js"])


def build_levels():
    items = "".join(f"<h2>{badge(k)} {e(v[0])}</h2><p>{e(v[2])}</p><ul class='facts'>" +
                    "".join(f'<li><a href="/devices/{e(d["slug"])}/">{e(d["name"])}</a></li>' for d in D if d["level"] == k) + "</ul>" for k, v in LEVELS.items())
    body = f"""
<h1>How We Label Subscription Lock Levels</h1>
<p class="lede">Each product gets one of three labels, based only on what the maker's own page says on the checked date.</p>
{items}
<p class="note">A label is an editorial summary, not a judgment that a plan is good or bad value. If a maker's page changes, we re-check and update the label.</p>
"""
    cr = [("Registry", "/"), ("Lock levels", None)]
    K.page("lock-levels/index.html", "Subscription Lock Levels Explained",
           "How Sub Lock Registry labels devices: plan required, core features locked, or optional extras, based only on each maker's own page and the date checked.",
           body, cr)


def build_sources():
    rows = "".join(f'<tr><td><a href="/devices/{e(d["slug"])}/">{e(d["name"])}</a></td><td><a href="{e(d["src"])}" rel="noopener nofollow">{e(d["src_title"])}</a>'
                   + (f'<br><a href="{e(d["src2"])}" rel="noopener nofollow">{e(d["src2_title"])}</a>' if d.get("src2") else "") + f'</td><td>{e(C.CHECKED)}</td></tr>' for d in D)
    body = f"""
<h1>Sources and Method</h1>
<p class="lede">Only the maker's own pages are used for prices and features. Review sites, forums and news reports are not used as sources.</p>
<div class="tablewrap"><table><thead><tr><th>Product</th><th>Maker page</th><th>Checked</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Method</h2>
<ul class="facts">
<li>US list prices only; promotions, bundles, taxes and regional prices are left out.</li>
<li>Quotes are short and attributed. Feature lists are summarized, not copied.</li>
<li>Some maker sites block automated checks; we read those pages in a browser.</li>
<li>Corrections: email <a href="mailto:{e(C.EMAIL)}">{e(C.EMAIL)}</a> with the official page.</li>
</ul>
"""
    cr = [("Registry", "/"), ("Sources", None)]
    K.page("sources/index.html", "Sources and Method for the Registry",
           "Every Sub Lock Registry entry cites the maker's own page with the date checked. US list prices only; promotions, taxes and regional prices left out.",
           body, cr)


def main():
    K.reset()
    build_home(); build_devices(); build_categories(); build_calculator(); build_levels(); build_sources()
    K.build_about(); K.build_legal(); K.build_404()
    lines = "".join(f"- {d['name']} ({LEVELS[d['level']][0]}): {K.ORIGIN}/devices/{d['slug']}/ (source: {d['src']})\n" for d in D)
    llms = f"""# {C.SITE}
> Free registry by {C.OPERATOR} ({C.EMAIL}) of consumer hardware whose features depend on a paid subscription, with plan prices and features quoted from each maker's own page (checked {C.CHECKED}). Informational only; not financial or legal advice; not affiliated with any maker.

## Key pages
- Registry: {K.ORIGIN}/
- Cost calculator: {K.ORIGIN}/calculator/
- Lock levels: {K.ORIGIN}/lock-levels/
- Sources and method: {K.ORIGIN}/sources/

## Entries
{lines}
## Companion tools
- Lifetime Cost: https://lifetime-cost.pages.dev/
"""
    K.write_support(llms)
    json.dump({"checked": C.CHECKED, "levels": {k: v[0] for k, v in LEVELS.items()}, "devices": D},
              open(os.path.join(K.DIST, "assets", "data.json"), "w"), separators=(",", ":"))
    print("Built", len(K.URLS), "pages into", K.DIST)


if __name__ == "__main__":
    main()
