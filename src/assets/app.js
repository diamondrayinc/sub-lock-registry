/* Sub Lock Registry: filters + cost calculator. No storage, no network beyond same-origin. */
(function (root) {
  "use strict";
  function num(v) { var n = parseFloat(String(v).replace(/[$,\s]/g, "")); return isFinite(n) && n >= 0 ? n : 0; }
  function compute(o) {
    var years = Math.min(Math.max(num(o.years), 0), 30);
    var device = num(o.device);
    var planYear = o.billing === "annual" ? num(o.annual) : num(o.monthly) * 12;
    var minMonths = Math.min(Math.max(Math.round(num(o.minMonths)), 0), 60);
    var months = Math.max(years * 12, minMonths);
    var plan = o.billing === "annual" ? Math.ceil(months / 12) * num(o.annual) : months * num(o.monthly);
    var total = device + plan;
    return { device: device, planYear: planYear, plan: plan, total: total, months: months,
             share: total > 0 ? Math.round((plan / total) * 100) : 0, perMonth: months > 0 ? total / months : 0 };
  }
  function money(n) { return "$" + n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ","); }
  var api = { compute: compute, money: money, num: num };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }
  root.SLR = api;
  function initCalc(f) {
    var out = f.querySelector(".out");
    function run(ev) {
      if (ev) ev.preventDefault();
      var g = function (n) { var el = f.querySelector("[name=" + n + "]"); return el ? el.value : ""; };
      var r = compute({ device: g("device"), monthly: g("monthly"), annual: g("annual"), billing: g("billing"), years: g("years"), minMonths: g("minMonths") });
      out.textContent = "";
      var p = document.createElement("p"); p.className = "big"; p.textContent = money(r.total) + " over " + r.months + " months";
      var ul = document.createElement("ul"); ul.className = "facts";
      [["Device", money(r.device)], ["Plan payments", money(r.plan) + " (" + r.share + "% of the total)"], ["Average per month", money(r.perMonth)]]
        .forEach(function (x) { var li = document.createElement("li"); li.textContent = x[0] + ": " + x[1]; ul.appendChild(li); });
      var s = document.createElement("p"); s.className = "small";
      s.textContent = "Estimate only: no tax, promotions, financing, resale value or future price changes. Check the maker's current price.";
      out.appendChild(p); out.appendChild(ul); out.appendChild(s); out.hidden = false;
    }
    f.addEventListener("submit", run);
    f.addEventListener("input", function () { if (!out.hidden) run(); });
  }
  function initFilters() {
    var cat = document.getElementById("f-cat"), lvl = document.getElementById("f-level");
    if (!cat || !lvl) return;
    var count = document.getElementById("f-count");
    function apply() {
      var n = 0;
      document.querySelectorAll("tr[data-cat]").forEach(function (tr) {
        var show = (!cat.value || tr.getAttribute("data-cat") === cat.value) && (!lvl.value || tr.getAttribute("data-level") === lvl.value);
        tr.classList.toggle("hidden", !show); if (show) n++;
      });
      if (count) count.textContent = n + " shown";
    }
    cat.addEventListener("change", apply); lvl.addEventListener("change", apply); apply();
  }
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("form.costcalc").forEach(initCalc);
    initFilters();
  });
})(this);
