// After Stripe Checkout: fetch the paid order, show the download and build the personalised setup file.
(function () {
  var box = document.getElementById("order");
  var id = new URLSearchParams(location.search).get("session_id");
  if (!id) { box.innerHTML = '<p>We couldn\'t find your order. Check your email for the receipt, or contact kelsey@cfiveconsulting.com.</p>'; return; }
  fetch("/api/static-studio/order?session_id=" + encodeURIComponent(id))
    .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error); return j; }); })
    .then(function (o) {
      try { localStorage.removeItem("ss-onboarding"); } catch (e) {}
      var md = setupFile(o);
      var url = URL.createObjectURL(new Blob([md], { type: "text/markdown" }));
      box.innerHTML = "<p><b>" + esc(o.brand) + "</b> · " + (o.plan === "agency" ? "Agency licence" : "Brand licence") + "</p>" +
        '<div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px">' +
        (o.download ? '<a class="btn blue" href="' + esc(o.download) + '">Download Static Studio</a>' : "") +
        '<a class="btn ghost" href="' + url + '" download="static-studio-setup.md">Download your setup file</a></div>' +
        '<p class="muted" style="margin-top:12px;font-size:14px">Put the setup file in the same folder as Static Studio. It holds your brand, competitors and style brands.</p>';
    })
    .catch(function (e) { box.innerHTML = "<p>" + esc(e.message || "Something went wrong") + ". Your payment is safe: email kelsey@cfiveconsulting.com and we'll send your download.</p>"; });

  function setupFile(o) {
    var list = function (a) { return a.length ? a.map(function (b) { return "- " + b.name + (b.url ? " (" + b.url + ")" : ""); }).join("\n") : "- (none yet: ask your AI to suggest some)"; };
    return "# Static Studio setup\n\nYour AI reads this file during setup. Edit it any time.\n\n" +
      "## Brand\n- Name: " + o.brand + "\n- Website: " + o.website + "\n- Industry: " + o.niche + "\n- Licence: " + o.plan + "\n- AI: " + (o.ai || "not chosen") + "\n\n" +
      "## Direct competitors\n" + list(o.competitors) + "\n\n## Style brands\n" + list(o.style) + "\n\n" +
      "## Ideal customer\n" + (o.audience || "(not given)") + "\n\n## Goal for the ads\n" + (o.goal || "(not given)") + "\n";
  }
  function esc(s) { return String(s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
})();
