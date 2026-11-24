// After Stripe Checkout: fetch the paid order, show the downloads and build the personalised setup file.
(function () {
  var box = document.getElementById("order");
  var id = new URLSearchParams(location.search).get("session_id");
  var NAME = {static: "Static Studio", pages: "Page Studio", bundle: "Static Studio and Page Studio"};
  if (!id) { box.innerHTML = "<p>We couldn't find your order. Check your email for the receipt, or contact kelsey@cfiveconsulting.com.</p>"; return; }
  fetch("/api/static-studio/order?session_id=" + encodeURIComponent(id))
    .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error); return j; }); })
    .then(function (o) {
      try { localStorage.removeItem("ss-onboarding"); } catch (e) {}
      var url = URL.createObjectURL(new Blob([setupFile(o)], { type: "text/markdown" }));
      var dl = (o.downloads || []).map(function (x) { return '<a class="btn blue" href="' + esc(x.url) + '">Download ' + esc(x.name) + "</a>"; }).join("");
      box.innerHTML = "<p><b>" + esc(o.brand) + "</b> · " + esc(NAME[o.kit] || "Static Studio") + "</p>" +
        '<div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px">' + dl +
        '<a class="btn ghost" style="color:var(--ink)" href="' + url + '" download="static-studio-setup.md">Download your setup file</a></div>' +
        '<p class="muted" style="margin-top:12px;font-size:14px">Put the setup file in the same folder as your kit. It holds your brand, competitors, style brands and tools.</p>';
    })
    .catch(function (e) { box.innerHTML = "<p>" + esc(e.message || "Something went wrong") + ". Your payment is safe: email kelsey@cfiveconsulting.com and we'll send your download.</p>"; });
  function setupFile(o) {
    var list = function (a) { return a.length ? a.map(function (b) { return "- " + b.name + (b.url ? " (" + b.url + ")" : ""); }).join("\n") : "- (none yet: ask your AI to suggest some)"; };
    return "# Static Studio setup\n\nYour AI reads this file during setup. Edit it any time.\n\n" +
      "## Brand\n- Name: " + o.brand + "\n- Website: " + o.website + "\n- Industry: " + o.niche + "\n- Kit: " + o.kit + "\n\n" +
      "## Tools\n- AI: " + (o.ai || "not chosen") + "\n- Design tool for ads: " + (o.design || "not chosen") + "\n- Website platform: " + (o.platform || "not chosen") + "\n- Meta ad account with past ads: " + (o.ad_account || "not answered") + "\n\n" +
      "## Direct competitors\n" + list(o.competitors) + "\n\n## Style brands\n" + list(o.style) + "\n\n" +
      "## Ideal customer\n" + (o.audience || "(not given)") + "\n\n## Goal\n" + (o.goal || "(not given)") + "\n";
  }
  function esc(s) { return String(s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
})();
