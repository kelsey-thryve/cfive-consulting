// Static Studio onboarding: 6 steps, then a Stripe Checkout session with the answers attached.
(function () {
  var form = document.getElementById("ob");
  var panels = [].slice.call(document.querySelectorAll(".panel"));
  var bars = [].slice.call(document.querySelectorAll("#progress i"));
  var back = document.getElementById("back"), next = document.getElementById("next"), err = document.getElementById("err");
  var step = 0, KEY = "ss-onboarding";
  var PRICES = window.SS_PRICES || {static: 69, pages: 69, bundle: 99};
  var KIT_NAME = {static: "Static Studio", pages: "Page Studio", bundle: "Both kits"};

  var q = new URLSearchParams(location.search);
  try { var saved = JSON.parse(localStorage.getItem(KEY) || "{}"); Object.keys(saved).forEach(function (k) { set(k, saved[k]); }); } catch (e) {}
  if (q.get("niche")) set("niche", q.get("niche"));
  if (q.get("kit")) set("kit", q.get("kit"));

  function set(name, val) {
    var els = form.elements[name]; if (!els) return;
    if (els.length && els[0] && (els[0].type === "radio")) { [].forEach.call(els, function (r) { r.checked = r.value === val; }); }
    else if (els.type === "checkbox") els.checked = val === "yes";
    else els.value = val;
  }
  function data() { var d = {}; new FormData(form).forEach(function (v, k) { d[k] = String(v).trim(); }); return d; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(data())); } catch (e) {} }
  function cleanUrl(u) { u = (u || "").trim(); if (!u) return ""; if (!/^https?:\/\//i.test(u)) u = "https://" + u; try { return new URL(u).href; } catch (e) { return null; } }
  function brands(prefix, d) {
    var out = [];
    for (var i = 1; i <= 5; i++) { var n = d[prefix + "_name_" + i], u = d[prefix + "_url_" + i]; if (n || u) out.push({ name: n || u, url: cleanUrl(u) || "" }); }
    return out;
  }
  function kit() { return data().kit || "static"; }
  function showKitFields() {
    var k = kit();
    document.querySelectorAll("[data-for]").forEach(function (el) {
      var f = el.getAttribute("data-for");
      el.hidden = !(k === "bundle" || k === f);
    });
  }

  function validate(i) {
    var d = data();
    if (i === 0) {
      if (!d.brand) return "Add your business or brand name.";
      if (!d.website || !cleanUrl(d.website)) return "Add your website, for example yourbrand.com.";
      if (!d.niche) return "Choose your industry.";
    }
    if (i === 1 && brands("comp", d).length < 3) return "Add at least 3 competitors.";
    if (i === 2 && brands("style", d).length < 1) return "Add at least one brand whose style you like.";
    if (i === 4 && !d.ai) return "Choose the AI you use, or Not sure yet.";
    if (i === 5 && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.email || "")) return "Add a valid email address.";
    return "";
  }
  function esc(s) { return String(s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function summary() {
    var d = data(), chips = function (list) { return '<div class="chips">' + list.map(function (b) { return "<span>" + esc(b.name) + "</span>"; }).join("") + "</div>"; };
    var sel = form.elements.niche, nicheName = sel.options[sel.selectedIndex] ? sel.options[sel.selectedIndex].text : "";
    var k = kit();
    document.getElementById("summary").innerHTML =
      "<dt>Kit</dt><dd>" + KIT_NAME[k] + ", $" + PRICES[k] + " once</dd>" +
      "<dt>Business</dt><dd>" + esc(d.brand) + " · " + esc(d.website) + "</dd>" +
      "<dt>Industry</dt><dd>" + esc(nicheName) + "</dd>" +
      "<dt>Competitors</dt><dd>" + chips(brands("comp", d)) + "</dd>" +
      "<dt>Style brands</dt><dd>" + chips(brands("style", d)) + "</dd>" +
      "<dt>Setup</dt><dd>AI: " + esc(d.ai || "not chosen") + (k !== "pages" ? " · Ads in: " + esc(d.design || "not chosen") : "") + (k !== "static" ? " · Website on: " + esc(d.platform || "not chosen") : "") + "</dd>";
  }
  function show(i) {
    step = i;
    panels.forEach(function (p, j) { p.classList.toggle("on", j === i); });
    bars.forEach(function (b, j) { b.classList.toggle("on", j <= i); });
    back.style.visibility = i === 0 ? "hidden" : "visible";
    next.textContent = i === panels.length - 1 ? "Continue to payment, $" + PRICES[kit()] : "Continue";
    if (i === 4) showKitFields();
    if (i === panels.length - 1) summary();
    err.textContent = ""; window.scrollTo(0, 0);
  }
  next.addEventListener("click", function () {
    var m = validate(step); if (m) { err.textContent = m; return; }
    save();
    if (step < panels.length - 1) return show(step + 1);
    checkout();
  });
  back.addEventListener("click", function () { if (step > 0) show(step - 1); });
  form.addEventListener("input", function () { save(); if (step === panels.length - 1) { summary(); next.textContent = "Continue to payment, $" + PRICES[kit()]; } });

  function checkout() {
    var d = data();
    if (!window.SS_API) { err.textContent = "This is a preview, so checkout is switched off. At launch this button opens secure Stripe checkout."; return; }
    var body = { kit: kit(), brand: d.brand, website: cleanUrl(d.website), niche: d.niche, ai: d.ai || "", design: d.design || "", platform: d.platform || "",
      ad_account: d.ad_account || "", ready: d.ready || "", email: d.email, audience: d.audience || "", goal: d.goal || "",
      competitors: brands("comp", d), style: brands("style", d) };
    next.disabled = true; next.textContent = "Opening secure checkout...";
    fetch(window.SS_API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || "Checkout failed"); return j; }); })
      .then(function (j) { location.href = j.url; })
      .catch(function (e) { err.textContent = e.message + ". Please try again, or email kelsey@cfiveconsulting.com."; next.disabled = false; next.textContent = "Continue to payment, $" + PRICES[kit()]; });
  }
  show(0);
})();
