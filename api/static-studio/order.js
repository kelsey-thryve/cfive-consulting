// GET /api/static-studio/order?session_id=cs_...
// Returns a paid order's onboarding answers and the download link.
// Vercel environment variable: STRIPE_SECRET_KEY. Download links go through /api/static-studio/download, which checks payment again.
module.exports = async (req, res) => {
  const id = String((req.query && req.query.session_id) || "");
  if (!/^cs_[A-Za-z0-9_]+$/.test(id)) return res.status(400).json({ error: "Missing order number" });
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) return res.status(503).json({ error: "Orders aren't switched on yet" });
  const r = await fetch(`https://api.stripe.com/v1/checkout/sessions/${id}`, { headers: { Authorization: `Bearer ${key}` } });
  const s = await r.json();
  if (!r.ok || s.payment_status !== "paid" || (s.metadata || {}).product !== "static-studio")
    return res.status(404).json({ error: "We couldn't find a paid order with that number" });
  const m = s.metadata;
  const split = (p) => Object.keys(m).filter((k) => k.startsWith(p)).sort()
    .map((k) => { const [name, url] = m[k].split("|"); return { name, url }; });
  res.setHeader("Cache-Control", "no-store");
  return res.status(200).json({
    brand: m.brand, website: m.website, niche: m.niche, kit: m.kit, ai: m.ai, design: m.design, platform: m.platform,
    ad_account: m.ad_account, audience: m.audience, goal: m.goal,
    country: m.country, region: m.region, currency: m.currency, spelling: m.spelling, reach: m.reach,
    colours: (m.colours || "").split(",").filter(Boolean), font_head: m.font_head, font_body: m.font_body, web_images: m.web_images, ai_images: m.ai_images, competitors: split("comp_"), style: split("style_"),
    downloads: [
      ...(m.kit !== "pages" ? [{ name: "Static Studio", url: `/api/static-studio/download?session_id=${id}&kit=static` }] : []),
      ...(m.kit !== "static" ? [{ name: "Website Studio", url: `/api/static-studio/download?session_id=${id}&kit=website` }] : []),
    ],
  });
};
