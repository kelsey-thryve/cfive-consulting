// After Stripe Checkout: fetch the paid order, show the downloads, and build the brand pack
// (setup file + the logo, guidelines and photos saved in this browser during onboarding).
(function () {
  var box = document.getElementById("order");
  var id = new URLSearchParams(location.search).get("session_id");
  var NAME = { static: "Static Studio", pages: "Website Studio", bundle: "Static Studio and Website Studio" };
  if (!id) { box.innerHTML = "<p>We couldn't find your order. Check your email for the receipt, or contact kelsey@cfiveconsulting.com.</p>"; return; }
  fetch("/api/static-studio/order?session_id=" + encodeURIComponent(id))
    .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error); return j; }); })
    .then(function (o) {
      var dl = (o.downloads || []).map(function (x) { return '<a class="b1" href="' + esc(x.url) + '">Download ' + esc(x.name) + "</a>"; }).join("");
      box.innerHTML = "<p><b>" + esc(o.brand) + "</b> · " + esc(NAME[o.kit] || "Static Studio") + "</p>" +
        '<div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px">' + dl + '<button type="button" class="b2" id="pack">Download your brand pack</button></div>' +
        '<p id="packnote" style="color:var(--muted);margin-top:12px;font-size:14px">Your brand pack holds your answers, logo, guidelines and photos. Put it in the same folder as your kit.</p>';
      document.getElementById("pack").onclick = function () { buildPack(o); };
    })
    .catch(function (e) { box.innerHTML = "<p>" + esc(e.message || "Something went wrong") + ". Your payment is safe: email kelsey@cfiveconsulting.com and we'll send your download.</p>"; });

  function files() {
    return new Promise(function (res) {
      try {
        var r = indexedDB.open("ss-onboarding", 1);
        r.onupgradeneeded = function () { r.result.createObjectStore("files", { keyPath: "id" }); };
        r.onsuccess = function () { var g = r.result.transaction("files").objectStore("files").getAll(); g.onsuccess = function () { res(g.result || []); }; g.onerror = function () { res([]); }; };
        r.onerror = function () { res([]); };
      } catch (e) { res([]); }
    });
  }
  function ext(f) { var m = /\.[a-z0-9]{2,5}$/i.exec(f.name || ""); return m ? m[0].toLowerCase() : ""; }
  function buildPack(o) {
    var note = document.getElementById("packnote");
    files().then(function (fs) {
      var md = setupFile(o, fs), safe = function (s) { return String(s).replace(/[^a-z0-9._-]+/gi, "-"); };
      if (!window.JSZip) { save(new Blob([md], { type: "text/markdown" }), "static-studio-setup.md"); return; }
      var z = new JSZip(), root = z.folder("brand-pack"), used = {};
      root.file("setup.md", md);
      fs.forEach(function (f) {
        var path = f.slot === "logo" ? "brand/logo" + ext(f) : f.slot === "guidelines" ? "brand/guidelines" + ext(f) : "photos/" + f.slot.replace(/^photos-/, "") + "/" + safe(f.name);
        if (used[path]) path = path.replace(/(\.[^.]+)?$/, "-" + Object.keys(used).length + "$1"); used[path] = 1;
        root.file(path, f.blob);
      });
      note.textContent = "Building your brand pack...";
      z.generateAsync({ type: "blob" }).then(function (b) {
        save(b, "brand-pack.zip");
        note.textContent = "Downloaded brand-pack.zip (" + fs.length + " file" + (fs.length === 1 ? "" : "s") + " plus your setup file). Put it in the same folder as your kit.";
        try { localStorage.removeItem("ss-onboarding"); } catch (e) {}
      });
    });
  }
  function save(blob, name) { var a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); a.remove(); }
  function setupFile(o, fs) {
    var list = function (a) { return a && a.length ? a.map(function (b) { return "- " + b.name + (b.url ? " (" + b.url + ")" : ""); }).join("\n") : "- (none yet: suggest some, starting with businesses in the same country)"; };
    var photos = {}; fs.forEach(function (f) { if (f.slot.indexOf("photos-") === 0) { var k = f.slot.replace(/^photos-/, ""); photos[k] = (photos[k] || 0) + 1; } });
    var plines = Object.keys(photos).map(function (k) { return "- photos/" + k + "/: " + photos[k]; }).join("\n") || "- none uploaded";
    return "# Static Studio setup\n\nYour AI reads this file during setup. Edit it any time.\n\n" +
      "## Brand\n- Name: " + o.brand + "\n- Website: " + o.website + "\n- Industry: " + o.niche + "\n- Kit: " + o.kit + "\n\n" +
      "## Location and language\n- Country: " + (o.country || "not given") + "\n- Town or region: " + (o.region || "not given") + "\n- Sells to: " + (o.reach || "not given") +
      "\n- Currency: " + (o.currency || "not given") + "\n- Spelling: " + (o.spelling || "not given") +
      "\n- Write every ad and page in this spelling, with this currency and local wording. Start research with competitors in this country.\n\n" +
      "## Brand look\n- Colours: " + ((o.colours || []).join(", ") || "take from the website") + "\n- Headline font: " + (o.font_head || "take from the website") + "\n- Body font: " + (o.font_body || "take from the website") +
      "\n- Logo: " + (fs.some(function (f) { return f.slot === "logo"; }) ? "brand/logo" : "take from the website") +
      "\n- Brand guidelines: " + (fs.some(function (f) { return f.slot === "guidelines"; }) ? "brand/guidelines (read it in full; it overrides the website)" : "none uploaded") + "\n\n" +
      "## Images\n" + plines + "\n- Find extra photos on the web: " + (o.web_images || "yes") + "\n- Create AI images when nothing fits: " + (o.ai_images || "no") + " (always ask with the cost first)\n\n" +
      "## Tools\n- AI: " + (o.ai || "not chosen") + "\n- Design tool for ads: " + (o.design || "not chosen") + "\n- Website platform: " + (o.platform || "not chosen") + "\n- Meta ad account with past ads: " + (o.ad_account || "not answered") + "\n\n" +
      "## Competitors\n" + list(o.competitors) + "\n\n## Brands they love (inspiration)\n" + list(o.style) + "\n\n" +
      "## Ideal customer\n" + (o.audience || "(not given)") + "\n\n## Goal\n" + (o.goal || "(not given)") + "\n";
  }
  function esc(s) { return String(s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
})();
