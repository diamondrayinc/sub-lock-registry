"""Site config for Subscription Lock Registry (build #16)."""
SITE = "Sub Lock Registry"
BRAND_TAG = "hardware"
PROJECT = "sub-lock-registry"
OPERATOR = "Diamond Ray Inc"
EMAIL = "support@liteflow.app"
CHECKED = "2026-11-26"
CHECKED_TXT = "November 26, 2026"
CHECKED_LABEL = "Maker pages checked"
EFFECTIVE_TXT = "November 26, 2026"
NOTICE_LABEL = "Prices change:"
NOTICE = "Every plan price and feature below is quoted from the maker's own page on the date shown. Check the maker's page before you buy."
DISCLAIMER = ("Informational only. Sub Lock Registry is not affiliated with, endorsed by or sponsored by any maker listed. Product and company names are trademarks of their owners and are used only to identify the products. "
              "Prices, plans and features come from each maker's public pages on the date shown and may have changed. Not financial or legal advice.")
DESC_PAD = "Quoted from maker pages, dated, with links."
NAV = [("Registry", "/"), ("Cost calculator", "/calculator/"), ("Lock levels", "/lock-levels/"), ("Sources", "/sources/")]
FOOT = [("Registry", "/"), ("Cost calculator", "/calculator/"), ("Lock levels", "/lock-levels/"), ("Sources", "/sources/")]
RELATED_H2 = "More free cost tools"
RELATED = [("Lifetime Cost calculator", "https://lifetime-cost.pages.dev/"), ("Books Cost calculator", "https://books-cost-calculator.pages.dev/")]
CONNECT_SRC = []
APP_CATEGORY = "UtilitiesApplication"
NOT_ADVICE = "Not financial or legal advice."
TERMS_INFO = ("Sub Lock Registry is an informational list of consumer hardware whose features depend on a paid plan. We are not a consumer agency, a law firm or a financial adviser, and nothing here is financial or legal advice.")
TERMS_ACCURACY = ("Each entry quotes or summarizes the maker's own public page on the checked date. Makers change prices, plan names and features often, regional prices differ, and promotions are not shown. Our lock level is an editorial label based on what the maker says, not a finding of fact or a legal judgment, and an entry here is not a claim that any maker did anything wrong.")
TERMS_SECTIONS = [
    ("Corrections", "If a maker or reader finds an error, email us with the official page that shows the correct detail and we will review and fix it promptly."),
    ("Calculator estimates", "The cost calculator multiplies the numbers you enter. It does not include tax, promotions, financing, resale value or price changes, and its result is an estimate only."),
]
TERMS_MUST = ["Corrections", "not financial or legal advice"]
PRIVACY_LOCAL = "The numbers you type into the calculator and the filters you choose are processed on your device only. We do not send them anywhere or store them."
PRIVACY_EXTERNAL = ["<strong>No third-party calls:</strong> the registry data ships with the page. Your browser loads files from this site only; links to maker pages open only when you click them."]
PRIVACY_DESC_BIT = "the calculator runs in your browser"
ABOUT_HTML = ("Sub Lock Registry is a free, dated list of consumer hardware whose features depend on a paid subscription, built so buyers can see the full cost before they buy. "
              "Every entry links to the maker's own page and shows the date we checked it. We label each product by how much of it is locked, from optional extras to plan-required.")
ABOUT_DESC = "About Sub Lock Registry, a free list by Diamond Ray Inc of consumer hardware whose features depend on paid plans, quoted from maker pages with dates."
OG_BG = "#24324a"
OG_L1 = "Which devices lock features"
OG_L2 = "behind a subscription?"
OG_L3 = "Maker-quoted  |  Dated  |  Free cost calculator"
FAVICON_TXT = "$/m"
EXTRA_FILES = ["/assets/app.js", "/assets/data.json"]
