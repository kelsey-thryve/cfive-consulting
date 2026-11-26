// After Stripe Checkout: check the order is paid, then offer the kit download(s), the brand pack and the install guide.
// Kit downloads go through /api/static-studio/download, which checks payment again, so the files can't be fetched without paying.
(function () {
  var box = document.getElementById("order");
  var id = new URLSearchParams(location.search).get("session_id");
  var NAME = { static: "Static Studio", pages: "Website Studio", bundle: "Static Studio and Website Studio" };
  var install = box.dataset.install || "install";
  if (!id) { box.innerHTML = "<p>We couldn't find your order. Check your email for the receipt, or contact kelsey@cfiveconsulting.com.</p>"; return; }
  fetch("/api/static-studio/order?session_id=" + encodeURIComponent(id))
    .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error); return j; }); })
    .then(function (o) {
      var dl = (o.downloads || []).map(function (x) { return '<a class="b1" href="' + esc(x.url) + '">1. Download ' + esc(x.name) + "</a>"; }).join("");
      box.innerHTML = "<p><b>" + esc(o.brand) + "</b> · " + esc(NAME[o.kit] || "Static Studio") + "</p>" +
        '<div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px">' + dl +
        '<button type="button" class="b1" id="pack">2. Download your brand pack</button>' +
        '<a class="b2" href="' + esc(install) + '">3. Open the install guide</a></div>' +
        '<p id="packnote" style="color:var(--muted);margin-top:12px;font-size:14px">Bookmark this page: your download links work here for 12 months. The brand pack holds your answers, logo, guidelines and photos.</p>' +
        '<div class="note2" style="margin-top:22px"><b>Agency or more than one brand?</b> One purchase covers all your clients. ' +
        '<a href="' + esc(box.dataset.start || "start") + '?order=' + encodeURIComponent(id) + '" style="text-decoration:underline">Set up another client</a> to make a brand pack for them in a few minutes, no extra payment.</div>';
      document.getElementById("pack").onclick = function () {
        var note = document.getElementById("packnote"); note.textContent = "Building your brand pack...";
        SSPack.build(o, "brand-pack-" + SSPack.slug(o.brand).toLowerCase() + ".zip").then(function (r) {
          note.textContent = "Downloaded your brand pack (" + r.files + " uploaded file" + (r.files === 1 ? "" : "s") + " plus your setup file). Put it in the same folder as your kit.";
        });
      };
    })
    .catch(function (e) { box.innerHTML = "<p>" + esc(e.message || "Something went wrong") + ". Your payment is safe: email kelsey@cfiveconsulting.com and we'll send your download.</p>"; });
  function esc(s) { return String(s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
})();
