# Sub Lock Registry

A registry of what each maker says still works on a connected device without a paid subscription, with source links.

A free tool from [Diamond Ray Inc](mailto:support@liteflow.app). Questions and corrections: support@liteflow.app.

## Local Rules API

The rules data behind several Diamond Ray tools comes from **[Local Rules API](https://local-rules.vercel.app/)**, a citation-backed lookup of local business rules from official government sources (read-only public endpoint: `https://local-rules.vercel.app/v1/`). This repository links back to it so you can look up the same kind of records for your own city.

## Disclaimer: accuracy and no reliance

This tool gives general, informational estimates only. It is not financial, tax, legal or investment advice. Prices, rates and terms change and may be out of date or wrong. Verify with the official source and a qualified professional before making any decision.

Everything here is provided "as is", without warranty of any kind (see the LICENSE). Diamond Ray Inc and the contributors are not liable for decisions made using this software or its data.

## Trademarks and affiliation

Company, product and brand names are the property of their owners and are used only to identify the things being discussed. This project is not affiliated with, endorsed by or sponsored by the device makers named. No third-party logos or trademarked artwork are included.

## Data and sources

| File | What it is |
|---|---|
| `src/content.py` | What each maker says still works without a paid plan, summarized from the makers' public support and pricing pages with link and date. |

Licensing of the data: Prices and terms are facts read from each company's public pages on the dates shown in the data. Descriptions are written in our own words. No company logos, images, screenshots or marketing copy are included.

## Run it

Needs Python 3.10+ and (for the tests only) Node 18+. The build uses the Python standard library only.

```bash
cd src && python3 build.py      # writes the static site to dist/
cd .. && python3 -m http.server 8000 --directory dist   # open http://127.0.0.1:8000
```

Optional:
- `cd src && python3 ogimg.py` renders the social image (needs Playwright with Chrome/Chromium, and the Asap font, SIL OFL 1.1, if you want the same typography).

## Tests

- `node tests/logic_check.js` (no server needed)
- browser checks such as `python3 tests/calc_check.py http://127.0.0.1:8000` or `tests/e2e_check.py` (need `pip install playwright`, a running local server, and the build above; each file's header shows its default port)
- `python3 tests/check.py http://127.0.0.1:PORT` crawls the built site (headers, SEO, links, banned-string scan). It expects Cloudflare Pages-style `_headers`, so run it against `npx wrangler pages dev dist --port PORT`; some checks also request third-party sites.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Diamond Ray Inc.
