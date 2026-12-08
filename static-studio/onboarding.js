// Static Studio onboarding: 8 steps, then Stripe Checkout with the answers attached.
// Uploaded files (guidelines, logo, photos) stay in this browser (IndexedDB) and are zipped
// into the buyer's brand pack on the thanks page. Nothing is uploaded to our server.
(function () {
  var form = document.getElementById("ob");
  var panels = [].slice.call(document.querySelectorAll(".panel"));
  var bars = [].slice.call(document.querySelectorAll("#progress i"));
  var back = document.getElementById("back"), next = document.getElementById("next"), err = document.getElementById("err");
  var step = 0, KEY = "ss-onboarding";
  var PRICES = window.SS_PRICES || { static: 69, pages: 69, bundle: 99 };
  var KIT_NAME = { static: "Static Studio", pages: "Website Studio", bundle: "Static Studio + Website Studio" };
  var GUIDE = window.SS_GUIDE || {};

  // ---------- file storage (IndexedDB) ----------
  var DB = null;
  function db() {
    if (DB) return DB;
    DB = new Promise(function (res, rej) {
      try {
        var r = indexedDB.open("ss-onboarding", 1);
        r.onupgradeneeded = function () { r.result.createObjectStore("files", { keyPath: "id" }); };
        r.onsuccess = function () { res(r.result); };
        r.onerror = function () { rej(r.error); };
      } catch (e) { rej(e); }
    });
    return DB;
  }
  function tx(mode, fn) { return db().then(function (d) { return new Promise(function (res, rej) { var t = d.transaction("files", mode), s = t.objectStore("files"), out = fn(s); t.oncomplete = function () { res(out && out.result !== undefined ? out.result : out); }; t.onerror = function () { rej(t.error); }; }); }); }
  function putFile(slot, file) { var id = slot + ":" + Date.now() + ":" + Math.random().toString(36).slice(2, 7); return tx("readwrite", function (s) { return s.put({ id: id, slot: slot, name: file.name, type: file.type, blob: file }); }).then(function () { return id; }); }
  function allFiles() { return tx("readonly", function (s) { return s.getAll(); }); }
  function delFile(id) { return tx("readwrite", function (s) { return s.delete(id); }); }
  function clearSlot(slot) { return allFiles().then(function (fs) { return Promise.all(fs.filter(function (f) { return f.slot === slot; }).map(function (f) { return delFile(f.id); })); }); }

  // ---------- form state ----------
  var q = new URLSearchParams(location.search);
  try { var saved = JSON.parse(localStorage.getItem(KEY) || "{}"); Object.keys(saved).forEach(function (k) { set(k, saved[k]); }); } catch (e) {}
  if (q.get("niche")) set("niche", q.get("niche"));
  if (q.get("kit")) set("kit", q.get("kit"));

  // Agencies: "Set up another client" from the thanks page opens this form with ?order=cs_...
  // No payment: the last step builds a brand pack for the new client. Starts fresh once per visit.
  var ORDER = /^cs_[A-Za-z0-9_]+$/.test(q.get("order") || "") ? q.get("order") : "";
  if (ORDER) {
    var flag = "ss-client-" + ORDER + "-" + (performance.timeOrigin || Date.now());
    try {
      if (!sessionStorage.getItem("ss-client-active")) {
        var keep = {}; ["ai", "design", "platform", "kit"].forEach(function (k) { var v = data()[k]; if (v) keep[k] = v; });
        [].forEach.call(form.querySelectorAll("input:not([type=radio]):not([type=checkbox]),select,textarea"), function (el) { if (!(el.name in keep)) el.value = ""; });
        [].forEach.call(form.querySelectorAll("input[type=radio]"), function (el) { if (!(el.name in keep)) el.checked = false; });
        if (window.SSPack) SSPack.clearFiles();
        sessionStorage.setItem("ss-client-active", flag); save();
      }
    } catch (e) {}
    var kitBox = form.querySelector(".kits"); if (kitBox) kitBox.parentNode.hidden = true;
    var h = panels[0].querySelector("h2"); if (h) h.textContent = "Tell us about your client";
    var em = form.elements.email; if (em) em.closest("label").hidden = true;
    [].forEach.call(form.querySelectorAll("[data-consent]"), function (el) { el.hidden = true; });
    var n2 = panels[panels.length - 1].querySelector(".note2"); if (n2) n2.textContent = "This is included in your purchase. Download the brand pack, put it in a new folder with your kit, and run set up static studio there.";
  }

  function set(name, val) {
    var els = form.elements[name]; if (!els) return;
    if (els.length && els[0] && els[0].type === "radio") { [].forEach.call(els, function (r) { r.checked = r.value === val; }); }
    else if (els.type === "checkbox") els.checked = val === "yes";
    else els.value = val;
  }
  function data() {
    var d = {}; new FormData(form).forEach(function (v, k) { if (typeof v === "string") d[k] = v.trim(); });
    ["web_images", "ai_images", "ready", "agree_terms", "digital_consent"].forEach(function (k) { if (form.elements[k]) d[k] = form.elements[k].checked ? "yes" : "no"; });
    return d;
  }
  function save() { try { var d = data(); delete d.agree_terms; delete d.digital_consent; localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
  function cleanUrl(u) { u = (u || "").trim(); if (!u) return ""; if (!/^https?:\/\//i.test(u)) u = "https://" + u; try { return new URL(u).href; } catch (e) { return null; } }
  function brands(prefix, d) { var out = []; for (var i = 1; i <= 5; i++) { var n = d[prefix + "_name_" + i], u = d[prefix + "_url_" + i]; if (n || u) out.push({ name: n || u, url: cleanUrl(u) || "" }); } return out; }
  function kit() { return data().kit || "static"; }
  function colours(d) { var out = []; for (var i = 1; i <= 4; i++) { var c = (d["colour_" + i] || "").toUpperCase(); if (/^#[0-9A-F]{6}$/.test(c)) out.push(c); } return out; }

  // ---------- location ----------
  var TLD = [[/\.(co\.uk|org\.uk|uk)$/, "GB"], [/\.(com\.au|net\.au|au)$/, "AU"], [/\.(co\.nz|nz)$/, "NZ"], [/\.ca$/, "CA"], [/\.ie$/, "IE"], [/\.(co\.za|za)$/, "ZA"], [/\.(com\.sg|sg)$/, "SG"], [/\.us$/, "US"]];
  var LANG = { "en-GB": "GB", "en-AU": "AU", "en-NZ": "NZ", "en-CA": "CA", "en-IE": "IE", "en-ZA": "ZA", "en-SG": "SG", "en-US": "US" };
  function guessCountry() {
    var host = ""; try { host = new URL(cleanUrl(data().website) || "http://x").hostname; } catch (e) {}
    for (var i = 0; i < TLD.length; i++) if (TLD[i][0].test(host)) return [TLD[i][1], "your web address (" + host.replace(/^www\./, "") + ")"];
    var l = (navigator.languages || [navigator.language || ""]).map(function (x) { return LANG[x]; }).filter(Boolean)[0];
    return l ? [l, "your browser's language settings"] : null;
  }
  function applyCountry(code) {
    var sel = form.elements.country, opt = [].filter.call(sel.options, function (o) { return o.value === code; })[0]; if (!opt) return false;
    sel.value = code;
    if (opt.dataset.cur && !form.elements.currency.value) form.elements.currency.value = opt.dataset.cur;
    if (opt.dataset.lang && !form.elements.spelling.value) form.elements.spelling.value = opt.dataset.lang;
    return true;
  }
  form.elements.country.addEventListener("change", function () {
    var opt = this.options[this.selectedIndex];
    form.elements.currency.value = opt.dataset.cur || ""; form.elements.spelling.value = opt.dataset.lang || "";
    document.querySelector("[data-other-country]").hidden = this.value !== "OTHER"; save();
  });
  function enterLocation() {
    var note = document.getElementById("locnote");
    document.querySelector("[data-other-country]").hidden = form.elements.country.value !== "OTHER";
    if (form.elements.country.value) { note.hidden = true; return; }
    var g = guessCountry(); if (!g) { note.hidden = true; return; }
    if (!applyCountry(g[0])) { note.hidden = true; return; }
    note.textContent = "We've filled this in from " + g[1] + ". Change it if that's wrong."; note.hidden = false; save();
  }

  // ---------- brand: guidelines auto-fill ----------
  var FONTS = ["Inter", "Roboto", "Open Sans", "Lato", "Montserrat", "Poppins", "Raleway", "Nunito Sans", "Nunito", "Work Sans", "Playfair Display", "Merriweather", "Lora", "Source Sans Pro", "Source Sans 3", "Source Serif",
    "PT Sans", "PT Serif", "Oswald", "Archivo", "Manrope", "DM Sans", "DM Serif Display", "Plus Jakarta Sans", "Space Grotesk", "Outfit", "Sora", "Rubik", "Karla", "Barlow", "Mulish", "Libre Baskerville",
    "Cormorant Garamond", "EB Garamond", "Fraunces", "Bebas Neue", "Anton", "League Spartan", "Hanken Grotesk", "Figtree", "Urbanist", "Lexend", "Josefin Sans", "Quicksand", "Cabin", "Heebo", "IBM Plex Sans",
    "IBM Plex Serif", "Geist", "Instrument Sans", "Instrument Serif", "Helvetica Neue", "Helvetica", "Arial", "Futura", "Gotham", "Proxima Nova", "Avenir Next", "Avenir", "Gill Sans", "Garamond",
    "Baskerville", "Didot", "Bodoni", "Brandon Grotesque", "Circular", "Graphik", "GT America", "GT Walsheim", "Neue Haas Grotesk", "Akzidenz-Grotesk", "Univers", "Frutiger", "Calibri", "Georgia", "Times New Roman",
    "Canela", "Recoleta", "Sofia Pro", "Museo Sans", "Aktiv Grotesk", "Apercu", "Founders Grotesk", "Tiempos", "Euclid", "Satoshi", "General Sans", "Clash Display", "Cabinet Grotesk"];
  function findFonts(text) {
    var hits = [];
    FONTS.forEach(function (f) {
      var re = new RegExp("\\b" + f.replace(/[-\s]/g, "[-\\s]?") + "\\b", "i"), at = text.search(re);
      if (at >= 0) hits.push({ f: f, at: at });
    });
    // Keep the longer name when one contains another (Avenir Next over Avenir).
    hits = hits.filter(function (h) { return !hits.some(function (o) { return o !== h && o.f.length > h.f.length && o.f.toLowerCase().indexOf(h.f.toLowerCase()) === 0; }); });
    hits.sort(function (a, b) { return a.at - b.at; });
    return hits.map(function (h) { return h.f; });
  }
  function findColours(text) {
    var out = [], seen = {}, m;
    function add(h) { h = h.toUpperCase(); if (h.length === 4) h = "#" + h[1] + h[1] + h[2] + h[2] + h[3] + h[3]; if (!seen[h]) { seen[h] = 1; out.push(h); } }
    (text.match(/#[0-9a-f]{6}\b|#[0-9a-f]{3}\b/gi) || []).forEach(add);
    var hexLabel = /\bhex\s*:?\s*#?([0-9a-f]{6})\b/gi; while ((m = hexLabel.exec(text))) add("#" + m[1]);
    var rgb = /\bR\s*:?\s*(\d{1,3})\s*,?\s*G\s*:?\s*(\d{1,3})\s*,?\s*B\s*:?\s*(\d{1,3})|\brgb\s*\(?\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})/gi;
    while ((m = rgb.exec(text))) { var v = (m[1] ? [m[1], m[2], m[3]] : [m[4], m[5], m[6]]).map(Number); if (v.every(function (x) { return x <= 255; })) add("#" + v.map(function (x) { return ("0" + x.toString(16)).slice(-2); }).join("")); }
    return out;
  }
  function imageColours(file) {
    return new Promise(function (res) {
      var url = URL.createObjectURL(file), im = new Image();
      im.onload = function () {
        var c = document.createElement("canvas"), s = 64, px; c.width = s; c.height = s; var x = c.getContext("2d");
        try { x.drawImage(im, 0, 0, s, s); px = x.getImageData(0, 0, s, s).data; } catch (e) { return res([]); }
        var buckets = {};
        for (var i = 0; i < px.length; i += 4) {
          if (px[i + 3] < 128) continue; var r = px[i], g = px[i + 1], b = px[i + 2];
          if (Math.min(r, g, b) > 235) continue; // skip a white background
          var k = (r >> 4) + "," + (g >> 4) + "," + (b >> 4); var bk = buckets[k] = buckets[k] || [0, 0, 0, 0]; bk[0] += r; bk[1] += g; bk[2] += b; bk[3]++;
        }
        var top = Object.keys(buckets).map(function (k) { var b = buckets[k]; return { n: b[3], c: [b[0] / b[3], b[1] / b[3], b[2] / b[3]] }; })
          .filter(function (b) { return b.n > 20; }).sort(function (a, b) { return b.n - a.n; });
        var out = [];
        top.forEach(function (t) { if (out.length < 4 && out.every(function (o) { return Math.abs(o[0] - t.c[0]) + Math.abs(o[1] - t.c[1]) + Math.abs(o[2] - t.c[2]) > 60; })) out.push(t.c); });
        URL.revokeObjectURL(url);
        res(out.map(function (c) { return "#" + c.map(function (v) { return ("0" + Math.round(v).toString(16)).slice(-2); }).join("").toUpperCase(); }));
      };
      im.onerror = function () { res([]); }; im.src = url;
    });
  }
  function pdfText(file) {
    if (!window.pdfjsLib) return Promise.resolve("");
    pdfjsLib.GlobalWorkerOptions.workerSrc = "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
    return file.arrayBuffer().then(function (buf) { return pdfjsLib.getDocument({ data: buf }).promise; }).then(function (pdf) {
      var pages = []; for (var i = 1; i <= Math.min(pdf.numPages, 40); i++) pages.push(pdf.getPage(i).then(function (p) { return p.getTextContent().then(function (t) { return t.items.map(function (x) { return x.str; }).join(" "); }); }));
      return Promise.all(pages).then(function (a) { return a.join("\n"); });
    }).catch(function () { return ""; });
  }
  function setColours(list, onlyEmpty) {
    for (var i = 1; i <= 4; i++) {
      var t = form.elements["colour_" + i]; if (!list[i - 1]) continue; if (onlyEmpty && t.value) continue;
      t.value = list[i - 1]; document.querySelector('[data-sw="' + i + '"]').value = list[i - 1].toLowerCase();
    }
  }
  function showFound(msg, warn) { var f = document.getElementById("gfound"); f.textContent = msg; f.className = "found" + (warn ? " warn" : ""); f.hidden = false; }
  window.SS_readGuidelines = function (file) {
    showFound("Reading " + file.name + "...");
    clearSlot("guidelines").then(function () { return putFile("guidelines", file); }).catch(function () {});
    var isPdf = /pdf$/i.test(file.type) || /\.pdf$/i.test(file.name);
    var p = isPdf ? pdfText(file).then(function (t) { return { cols: findColours(t), fonts: findFonts(t) }; })
                  : imageColours(file).then(function (c) { return { cols: c, fonts: [] }; });
    return p.then(function (r) {
      if (r.cols.length) setColours(r.cols.slice(0, 4));
      if (r.fonts[0]) form.elements.font_head.value = r.fonts[0];
      if (r.fonts[1]) form.elements.font_body.value = r.fonts[1]; else if (r.fonts[0] && !form.elements.font_body.value) form.elements.font_body.value = r.fonts[0];
      save();
      var nc = Math.min(r.cols.length, 4), nf = Math.min(r.fonts.length, 2), bits = [];
      if (nc) bits.push(nc + " colour" + (nc > 1 ? "s" : "")); if (nf) bits.push(nf + " font" + (nf > 1 ? "s" : ""));
      if (bits.length) showFound("Found " + bits.join(" and ") + " in your guidelines and filled them in below. Check they're right. Your AI also reads the full file during setup.");
      else showFound("We couldn't read colours or fonts from this file automatically. It's saved, and your AI will read it in full during setup. Fill in what you know below.", true);
      return r;
    });
  };
  document.getElementById("guidelines").addEventListener("change", function () { if (this.files[0]) window.SS_readGuidelines(this.files[0]); });
  document.getElementById("logo").addEventListener("change", function () {
    var file = this.files[0]; if (!file) return;
    clearSlot("logo").then(function () { return putFile("logo", file); }).catch(function () {});
    var pv = document.getElementById("logoprev"); pv.src = URL.createObjectURL(file); pv.hidden = false;
    imageColours(file).then(function (c) { if (c.length) { setColours(c, true); save(); } });
  });
  [].forEach.call(document.querySelectorAll("[data-sw]"), function (sw) {
    var t = form.elements["colour_" + sw.dataset.sw];
    sw.addEventListener("input", function () { t.value = sw.value.toUpperCase(); save(); });
    t.addEventListener("input", function () { if (/^#[0-9a-f]{6}$/i.test(t.value)) sw.value = t.value.toLowerCase(); });
    if (/^#[0-9a-f]{6}$/i.test(t.value)) sw.value = t.value.toLowerCase();
  });
  function dropZone(d, onFiles) {
    d.addEventListener("dragover", function (e) { e.preventDefault(); d.classList.add("over"); });
    d.addEventListener("dragleave", function () { d.classList.remove("over"); });
    d.addEventListener("drop", function (e) { e.preventDefault(); d.classList.remove("over"); if (e.dataTransfer.files.length) onFiles(e.dataTransfer.files); });
  }
  dropZone(document.getElementById("gdrop"), function (f) { window.SS_readGuidelines(f[0]); });

  // ---------- photos ----------
  function slug(s) { return s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }
  function addPhotos(slot, files) { return Promise.all([].filter.call(files, function (f) { return /^image\//.test(f.type); }).map(function (f) { return putFile(slot, f); })).then(thumbs); }
  function renderGuide() {
    var n = data().niche || "other", items = GUIDE[n] || GUIDE.other || [], box = document.getElementById("guide");
    if (box.dataset.n === n) return thumbs(); box.dataset.n = n;
    box.innerHTML = items.concat([["Anything else", "Other photos you'd like your AI to consider."]]).map(function (it) {
      var s = "photos-" + slug(it[0]);
      return '<div class="gi"><b>' + esc(it[0]) + "</b><p>" + esc(it[1]) + '</p><label class="drop"><b>Add photos</b><input type="file" multiple accept="image/*" data-slot="' + s + '"></label><div class="thumbs" data-thumbs="' + s + '"></div></div>';
    }).join("");
    [].forEach.call(box.querySelectorAll("input[data-slot]"), function (inp) {
      inp.addEventListener("change", function () { addPhotos(inp.dataset.slot, inp.files); inp.value = ""; });
      dropZone(inp.parentNode, function (f) { addPhotos(inp.dataset.slot, f); });
    });
    thumbs();
  }
  var thumbUrls = [];
  function thumbs() {
    return allFiles().then(function (fs) {
      thumbUrls.forEach(URL.revokeObjectURL); thumbUrls = [];
      [].forEach.call(document.querySelectorAll("[data-thumbs]"), function (t) {
        t.innerHTML = fs.filter(function (f) { return f.slot === t.dataset.thumbs; }).map(function (f) { var u = URL.createObjectURL(f.blob); thumbUrls.push(u); return '<span><img src="' + u + '" alt=""><button type="button" data-del="' + f.id + '" aria-label="Remove ' + esc(f.name) + '">&times;</button></span>'; }).join("");
      });
      [].forEach.call(document.querySelectorAll("[data-del]"), function (b) { b.onclick = function () { delFile(b.dataset.del).then(thumbs); }; });
      var logo = fs.filter(function (f) { return f.slot === "logo"; })[0], pv = document.getElementById("logoprev");
      if (logo && pv.hidden) { pv.src = URL.createObjectURL(logo.blob); pv.hidden = false; }
      var g = fs.filter(function (f) { return f.slot === "guidelines"; })[0];
      if (g && document.getElementById("gfound").hidden) showFound("Saved: " + g.name + ". Your AI reads it in full during setup.");
      return fs;
    }).catch(function () { return []; });
  }

  // ---------- steps ----------
  function showKitFields() { var k = kit(); document.querySelectorAll("[data-for]").forEach(function (el) { var f = el.getAttribute("data-for"); el.hidden = !(k === "bundle" || k === f); }); }
  function validate(i) {
    var d = data();
    if (i === 0) {
      if (!d.brand) return "Add your business or brand name.";
      if (!d.website || !cleanUrl(d.website)) return "Add your website, for example yourbrand.co.uk.";
      if (!d.niche) return "Choose your industry.";
    }
    if (i === 1) {
      if (!d.country) return "Choose your country.";
      if (d.country !== "US" && d.country !== "AU") return "Static Studio is only available in the United States and Australia for now.";
      if (d.country === "OTHER" && !d.country_other) return "Tell us which country you're in.";
    }
    if (i === 4 && brands("comp", d).length < 3) return "Add at least 3 competitors.";
    if (i === 6 && !d.ai) return "Choose the AI you use, or Not sure yet.";
    if (i === 7 && !ORDER && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.email || "")) return "Add a valid email address.";
    if (i === 7 && !ORDER && d.agree_terms !== "yes") return "Please tick the box to agree to the terms.";
    if (i === 7 && !ORDER && d.digital_consent !== "yes") return "Please tick the box to get your download straight away.";
    return "";
  }
  function esc(s) { return String(s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function summary() {
    var d = data(), chips = function (list) { return list.length ? '<div class="chips">' + list.map(function (b) { return "<span>" + esc(b.name) + "</span>"; }).join("") + "</div>" : "None yet"; };
    var sel = form.elements.niche, nicheName = sel.options[sel.selectedIndex] ? sel.options[sel.selectedIndex].text : "";
    var cs = form.elements.country, countryName = d.country === "OTHER" ? d.country_other : (cs.options[cs.selectedIndex] ? cs.options[cs.selectedIndex].text : "");
    var k = kit();
    thumbs().then(function (fs) {
      var photos = fs.filter(function (f) { return f.slot.indexOf("photos-") === 0; }).length;
      var hasLogo = fs.some(function (f) { return f.slot === "logo"; }), hasG = fs.some(function (f) { return f.slot === "guidelines"; });
      var sw = colours(d).map(function (c) { return '<span style="display:inline-block;width:14px;height:14px;border-radius:4px;vertical-align:-2px;background:' + c + '"></span>'; }).join(" ");
      document.getElementById("summary").innerHTML =
        "<dt>Kit</dt><dd>" + KIT_NAME[k] + ", $" + PRICES[k] + " one-time</dd>" +
        "<dt>Business</dt><dd>" + esc(d.brand) + " · " + esc(d.website) + "</dd>" +
        "<dt>Industry</dt><dd>" + esc(nicheName) + "</dd>" +
        "<dt>Location</dt><dd>" + esc([d.region, countryName].filter(Boolean).join(", ")) + " · " + esc(d.currency || "currency not set") + " · " + esc(d.spelling || "spelling not set") + "</dd>" +
        "<dt>Brand</dt><dd>" + (hasG ? "Guidelines added · " : "") + (hasLogo ? "Logo added · " : "No logo yet · ") + (sw || "Colours from your website") + (d.font_head ? " · " + esc(d.font_head) : "") + "</dd>" +
        "<dt>Photos</dt><dd>" + photos + " uploaded" + (d.web_images === "yes" ? " · Find more on the web" : "") + (d.ai_images === "yes" ? " · AI images if approved" : "") + "</dd>" +
        "<dt>Competitors</dt><dd>" + chips(brands("comp", d)) + "</dd>" +
        "<dt>Brands you love</dt><dd>" + chips(brands("style", d)) + "</dd>" +
        "<dt>Setup</dt><dd>AI: " + esc(d.ai || "not chosen") + (k !== "pages" ? " · Ads in: " + esc(d.design || "not chosen") : "") + (k !== "static" ? " · Website on: " + esc(d.platform || "not chosen") : "") + "</dd>";
    });
  }
  function payLabel() { return ORDER ? "Download this client's brand pack" : "Continue to payment, $" + PRICES[kit()]; }
  function show(i) {
    step = i;
    panels.forEach(function (p, j) { p.classList.toggle("on", j === i); });
    bars.forEach(function (b, j) { b.classList.toggle("on", j <= i); });
    back.style.visibility = i === 0 ? "hidden" : "visible";
    next.textContent = i === panels.length - 1 ? payLabel() : "Continue";
    if (i === 1) enterLocation();
    if (i === 2) thumbs();
    if (i === 3) renderGuide();
    if (i === 6) showKitFields();
    if (i === panels.length - 1) summary();
    err.textContent = ""; window.scrollTo(0, 0);
  }
  window.SS_show = show;
  next.addEventListener("click", function () {
    var m = validate(step); if (m) { err.textContent = m; return; }
    save();
    if (step < panels.length - 1) return show(step + 1);
    checkout();
  });
  back.addEventListener("click", function () { if (step > 0) show(step - 1); });
  form.addEventListener("input", function () { save(); if (step === panels.length - 1) { summary(); next.textContent = payLabel(); } });

  function payload(d, fs) {
    return { kit: kit(), brand: d.brand, website: cleanUrl(d.website), niche: d.niche, ai: d.ai || "", design: d.design || "", platform: d.platform || "",
      ad_account: d.ad_account || "", ready: d.ready || "", email: d.email, audience: d.audience || "", goal: d.goal || "",
      country: d.country === "OTHER" ? (d.country_other || "Other") : d.country, region: d.region || "", currency: d.currency || "", spelling: d.spelling || "", reach: d.reach || "",
      colours: colours(d), font_head: d.font_head || "", font_body: d.font_body || "", web_images: d.web_images, ai_images: d.ai_images,
      photos: fs.filter(function (f) { return f.slot.indexOf("photos-") === 0; }).length,
      has_logo: fs.some(function (f) { return f.slot === "logo"; }) ? "yes" : "no", has_guidelines: fs.some(function (f) { return f.slot === "guidelines"; }) ? "yes" : "no",
      competitors: brands("comp", d), style: brands("style", d),
      terms_version: window.SS_TERMS || "", agree_terms: d.agree_terms, digital_consent: d.digital_consent, consent_at: new Date().toISOString() };
  }
  function clientPack() {
    var d = data();
    next.disabled = true; next.textContent = "Checking your purchase...";
    var check = window.SS_API ? fetch("/api/static-studio/order?session_id=" + encodeURIComponent(ORDER)).then(function (r) { if (!r.ok) throw new Error("We couldn't find a paid order for this link"); return r.json(); }) : Promise.resolve({});
    check.then(function (o) {
      return allFiles().catch(function () { return []; }).then(function (fs) {
        var b = payload(d, fs); if (o.kit) b.kit = o.kit;
        next.textContent = "Building the brand pack...";
        return SSPack.build(b, "brand-pack-" + SSPack.slug(d.brand).toLowerCase() + ".zip");
      });
    }).then(function () {
      err.textContent = ""; next.disabled = false; next.textContent = payLabel();
      try { sessionStorage.removeItem("ss-client-active"); } catch (e) {}
      document.getElementById("summary").insertAdjacentHTML("afterend", '<div class="found" style="margin-top:16px">Downloaded. Put it in a new folder with your kit and type <b>set up static studio</b>. <a href="?order=' + encodeURIComponent(ORDER) + '" style="text-decoration:underline">Set up another client</a></div>');
    }).catch(function (e) { err.textContent = e.message + ". Email kelsey@cfiveconsulting.com if this keeps happening."; next.disabled = false; next.textContent = payLabel(); });
  }
  function checkout() {
    var d = data();
    if (ORDER) return clientPack();
    if (!window.SS_API) { err.textContent = "This is a preview, so checkout is switched off. At launch this button opens secure Stripe checkout."; return; }
    allFiles().catch(function () { return []; }).then(function (fs) {
      var body = payload(d, fs);
      next.disabled = true; next.textContent = "Opening secure checkout...";
      fetch(window.SS_API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || "Checkout failed"); return j; }); })
        .then(function (j) { location.href = j.url; })
        .catch(function (e) { err.textContent = e.message + ". Please try again, or email kelsey@cfiveconsulting.com."; next.disabled = false; next.textContent = payLabel(); });
    });
  }
  show(0);
})();
