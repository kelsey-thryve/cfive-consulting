// GET /api/static-studio/download?session_id=cs_...&kit=static|website
// Streams a kit zip only for a paid Stripe Checkout session that includes that kit.
// The zips live somewhere private (e.g. release assets on the private static-studio GitHub repo);
// their addresses and the read token are Vercel environment variables, never sent to the browser:
//   STRIPE_SECRET_KEY, STATIC_STUDIO_ZIP_URL, WEBSITE_STUDIO_ZIP_URL, KIT_DOWNLOAD_TOKEN (optional bearer token)
const MAX_AGE_DAYS = 365;
module.exports = async (req, res) => {
  const q = req.query || {};
  const id = String(q.session_id || ""), kit = String(q.kit || "");
  if (!/^cs_[A-Za-z0-9_]+$/.test(id) || !["static", "website"].includes(kit)) return res.status(400).json({ error: "Missing order number" });
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) return res.status(503).json({ error: "Downloads aren't switched on yet" });
  const r = await fetch(`https://api.stripe.com/v1/checkout/sessions/${id}`, { headers: { Authorization: `Bearer ${key}` } });
  const s = await r.json();
  const m = (s && s.metadata) || {};
  if (!r.ok || !["paid", "no_payment_required"].includes(s.payment_status) || m.product !== "static-studio") return res.status(404).json({ error: "We couldn't find a paid order with that number" });
  if ((Date.now() / 1000 - s.created) > MAX_AGE_DAYS * 86400) return res.status(410).json({ error: "This download link has expired. Email kelsey@cfiveconsulting.com and we'll send a new one" });
  const owns = kit === "static" ? m.kit !== "pages" : m.kit !== "static";
  if (!owns) return res.status(403).json({ error: "That kit isn't part of this order" });
  const src = kit === "static" ? process.env.STATIC_STUDIO_ZIP_URL : process.env.WEBSITE_STUDIO_ZIP_URL;
  if (!src) return res.status(503).json({ error: "Downloads aren't switched on yet" });
  const h = { Accept: "application/octet-stream" };
  if (process.env.KIT_DOWNLOAD_TOKEN) h.Authorization = `Bearer ${process.env.KIT_DOWNLOAD_TOKEN}`;
  const f = await fetch(src, { headers: h, redirect: "follow" });
  if (!f.ok) return res.status(502).json({ error: "The download isn't available right now. Please try again, or email kelsey@cfiveconsulting.com" });
  const buf = Buffer.from(await f.arrayBuffer());
  res.setHeader("Content-Type", "application/zip");
  res.setHeader("Content-Disposition", `attachment; filename="${kit === "static" ? "static-studio" : "website-studio"}.zip"`);
  res.setHeader("Cache-Control", "private, no-store");
  return res.status(200).send(buf);
};
