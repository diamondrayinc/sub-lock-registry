// Pure-logic checks for assets/app.js (node). Usage: node tests/logic_check.js [path-to-app.js]
const path = require("path");
const S = require(process.argv[2] || path.join(__dirname, "..", "src", "assets", "app.js"));
let n = 0, bad = 0;
function eq(a, b, m) { n++; if (Math.abs(a - b) > 0.005) { bad++; console.log("FAIL", m, a, "!=", b); } }
let r = S.compute({ device: 1445, monthly: 49.99, billing: "monthly", years: 3 });
eq(r.total, 1445 + 49.99 * 36, "peloton-style 3y monthly"); eq(r.months, 36, "months");
r = S.compute({ device: 2999, annual: 199, billing: "annual", years: 0.5, minMonths: 12 });
eq(r.months, 12, "min term enforced"); eq(r.plan, 199, "one annual payment"); eq(r.total, 3198, "eight-sleep-style year one");
r = S.compute({ device: "$1,000", monthly: "59.95", billing: "monthly", years: 1, minMonths: 12 });
eq(r.total, 1000 + 719.4, "string parsing"); eq(r.share, 42, "share %");
r = S.compute({ device: -5, monthly: "abc", billing: "monthly", years: 99 });
eq(r.total, 0, "bad input -> 0"); eq(r.months, 360, "years capped at 30");
r = S.compute({ device: 0, annual: 99, billing: "annual", years: 2.5 });
eq(r.plan, 297, "annual rounds up to whole years");
console.log(bad ? `${bad}/${n} FAILED` : `logic OK (${n} assertions)`); process.exit(bad ? 1 : 0);
