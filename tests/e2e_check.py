#!/usr/bin/env python3
"""Browser E2E (Playwright + system Chrome). Usage: python3 tests/e2e_check.py [base_url]"""
import sys
from playwright.sync_api import sync_playwright
BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8820").rstrip("/")
fails, errs, reqs = [], [], []
def check(c, m):
    if not c: fails.append(m)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page()
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("request", lambda r: reqs.append(r.url))
    pg.goto(BASE + "/"); pg.wait_for_timeout(500)
    total = pg.locator("tr[data-cat]").count()
    pg.select_option("#f-level", "required"); pg.wait_for_timeout(200)
    vis = pg.locator("tr[data-cat]:not(.hidden)").count()
    check(total >= 10 and 0 < vis < total, f"filter required ({vis}/{total})")
    check("shown" in pg.inner_text("#f-count"), "count text")
    pg.select_option("#f-level", ""); pg.select_option("#f-cat", "connected-fitness"); pg.wait_for_timeout(200)
    check(pg.locator("tr[data-cat]:not(.hidden)").count() == 2, "category filter")
    # device page flow: Tonal with 12-month minimum
    pg.goto(BASE + "/devices/tonal-home-gym/"); pg.wait_for_timeout(300)
    check(pg.input_value("#calc-monthly") == "59.95" and pg.input_value("#calc-min") == "12", "prefill tonal")
    pg.fill("#calc-device", "3995"); pg.fill("#calc-years", "0.5"); pg.click("#calc button[type=submit]")
    t = pg.inner_text("#calc .out")
    check("$4,714.40 over 12 months" in t, f"tonal total: {t[:80]!r}")
    pg.fill("#calc-years", "3"); pg.wait_for_timeout(100)
    check("over 36 months" in pg.inner_text("#calc .out"), "live update")
    cookies = pg.context.cookies()
    ls = pg.evaluate("() => localStorage.length + sessionStorage.length")
    check(not cookies and ls == 0, "no cookies/storage")
    host = BASE.split("//")[1].split("/")[0]
    check(all(host in u for u in reqs), "only same-origin requests: " + ", ".join(u for u in reqs if host not in u))
    b.close()
check(not errs, "console errors: " + "; ".join(errs))
print("E2E FAILURES:\n - " + "\n - ".join(fails) if fails else "E2E OK"); sys.exit(1 if fails else 0)
