// Builds brand-pack.zip in the browser: setup.md plus the logo, guidelines and photos saved during onboarding.
// Used by the thanks page and by "Set up another client" (agencies). Needs JSZip loaded first.
(function () {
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
  function safe(s) { return String(s || "").replace(/[^a-z0-9._-]+/gi, "-").replace(/^-+|-+$/g, "") || "file"; }
  function setupFile(o, fs) {
    var list = function (a) { return a && a.length ? a.map(function (b) { return "- " + b.name + (b.url ? " (" + b.url + ")" : ""); }).join("\n") : "- (none yet: suggest some, starting with businesses in the same country)"; };
    var photos = {}; fs.forEach(function (f) { if (f.slot.indexOf("photos-") === 0) { var k = f.slot.replace(/^photos-/, ""); photos[k] = (photos[k] || 0) + 1; } });
    var plines = Object.keys(photos).map(function (k) { return "- photos/" + k + "/: " + photos[k]; }).join("\n") || "- none uploaded";
    var has = function (slot) { return fs.some(function (f) { return f.slot === slot; }); };
    return "# Static Studio setup\n\nYour AI reads this file during setup. Edit it any time.\n\n" +
      "## Brand\n- Name: " + o.brand + "\n- Website: " + o.website + "\n- Industry: " + o.niche + "\n- Kit: " + o.kit + "\n\n" +
      "## Location and language\n- Country: " + (o.country || "not given") + "\n- Town or region: " + (o.region || "not given") + "\n- Sells to: " + (o.reach || "not given") +
      "\n- Currency: " + (o.currency || "not given") + "\n- Spelling: " + (o.spelling || "not given") +
      "\n- Write every ad and page in this spelling, with this currency and local wording. Start research with competitors in this country.\n\n" +
      "## Brand look\n- Colours: " + ((o.colours || []).join(", ") || "take from the website") + "\n- Headline font: " + (o.font_head || "take from the website") + "\n- Body font: " + (o.font_body || "take from the website") +
      "\n- Logo: " + (has("logo") ? "brand/logo" : "take from the website") +
      "\n- Brand guidelines: " + (has("guidelines") ? "brand/guidelines (read it in full; it overrides the website)" : "none uploaded") + "\n\n" +
      "## Images\n" + plines + "\n- Find extra photos on the web: " + (o.web_images || "yes") + "\n- Create AI images when nothing fits: " + (o.ai_images || "no") + " (always ask with the cost first)\n\n" +
      "## Tools\n- AI: " + (o.ai || "not chosen") + "\n- Design tool for ads: " + (o.design || "not chosen") + "\n- Website platform: " + (o.platform || "not chosen") + "\n- Meta ad account with past ads: " + (o.ad_account || "not answered") + "\n\n" +
      "## Competitors\n" + list(o.competitors) + "\n\n## Brands they love (inspiration)\n" + list(o.style) + "\n\n" +
      "## Ideal customer\n" + (o.audience || "(not given)") + "\n\n## Goal\n" + (o.goal || "(not given)") + "\n";
  }
  function save(blob, name) { var a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 5000); }
  function build(o, name) {
    return files().then(function (fs) {
      var md = setupFile(o, fs);
      if (!window.JSZip) { save(new Blob([md], { type: "text/markdown" }), "setup.md"); return { files: 0 }; }
      var z = new JSZip(), root = z.folder("brand-pack"), used = {};
      root.file("setup.md", md);
      fs.forEach(function (f) {
        var path = f.slot === "logo" ? "brand/logo" + ext(f) : f.slot === "guidelines" ? "brand/guidelines" + ext(f) : "photos/" + f.slot.replace(/^photos-/, "") + "/" + safe(f.name);
        if (used[path]) path = path.replace(/(\.[^./]+)?$/, "-" + Object.keys(used).length + "$1"); used[path] = 1;
        root.file(path, f.blob);
      });
      return z.generateAsync({ type: "blob" }).then(function (b) { save(b, name || "brand-pack.zip"); return { files: fs.length }; });
    });
  }
  function clearFiles() {
    return new Promise(function (res) {
      try { var r = indexedDB.open("ss-onboarding", 1); r.onupgradeneeded = function () { r.result.createObjectStore("files", { keyPath: "id" }); };
        r.onsuccess = function () { var t = r.result.transaction("files", "readwrite"); t.objectStore("files").clear(); t.oncomplete = function () { res(); }; t.onerror = function () { res(); }; };
        r.onerror = function () { res(); }; } catch (e) { res(); }
    });
  }
  window.SSPack = { files: files, setupFile: setupFile, build: build, clearFiles: clearFiles, slug: safe };
})();
