// POST /api/static-studio/checkout
// Creates a Stripe Checkout session with the onboarding answers in its metadata.
// Vercel environment variables (set in Vercel, never in code):
//   STRIPE_SECRET_KEY, STRIPE_PRICE_STATIC, STRIPE_PRICE_PAGES, STRIPE_PRICE_BUNDLE
const NICHES = ["agencies", "saas", "fitness", "ecommerce", "builders", "other"];
const clip = (s, n) => String(s || "").slice(0, n);

module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ error: "Method not allowed" });
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) return res.status(503).json({ error: "Checkout isn't switched on yet" });
  let b = req.body || {};
  if (typeof b === "string") { try { b = JSON.parse(b); } catch { b = {}; } }

  const kit = ["static", "pages", "bundle"].includes(b.kit) ? b.kit : "static";
  const price = { static: process.env.STRIPE_PRICE_STATIC, pages: process.env.STRIPE_PRICE_PAGES, bundle: process.env.STRIPE_PRICE_BUNDLE }[kit];
  if (!price) return res.status(503).json({ error: "This kit isn't on sale yet" });
  if (!b.brand || !b.website || !b.email) return res.status(400).json({ error: "Missing brand, website or email" });
  // Sold in the US and Australia only for now (no tax registrations elsewhere).
  if (!["US", "AU"].includes(b.country)) return res.status(400).json({ error: "Static Studio is only available in the United States and Australia for now" });
  if (b.agree_terms !== "yes" || b.digital_consent !== "yes") return res.status(400).json({ error: "Please agree to the terms and tick the download box" });

  const origin = `https://${req.headers["x-forwarded-host"] || req.headers.host}`;
  const f = new URLSearchParams();
  f.append("mode", "payment");
  f.append("line_items[0][price]", price);
  f.append("line_items[0][quantity]", "1");
  f.append("customer_email", clip(b.email, 200));
  f.append("allow_promotion_codes", "true");
  // Tax: none collected while sales are limited to the US and Australia (below the registration thresholds).
  // Leave STRIPE_AUTOMATIC_TAX off unless that changes.
  f.append("billing_address_collection", "required");
  // Optional: Stripe's own terms tick-box (needs the terms URL set in Stripe's public business details first).
  if (process.env.STRIPE_TOS_CONSENT === "on") f.append("consent_collection[terms_of_service]", "required");
  if (process.env.STRIPE_AUTOMATIC_TAX === "on") { f.append("automatic_tax[enabled]", "true"); f.append("tax_id_collection[enabled]", "true"); }
  f.append("success_url", `${origin}/static-studio/thanks?session_id={CHECKOUT_SESSION_ID}`);
  f.append("cancel_url", `${origin}/static-studio/start`);
  const meta = {
    product: "static-studio", kit, brand: clip(b.brand, 200), website: clip(b.website, 300),
    niche: NICHES.includes(b.niche) ? b.niche : "other", ai: clip(b.ai, 60), design: clip(b.design, 40), platform: clip(b.platform, 40), ad_account: clip(b.ad_account, 20), ready: clip(b.ready, 10),
    audience: clip(b.audience, 480), goal: clip(b.goal, 480),
    country: clip(b.country, 60), region: clip(b.region, 120), currency: clip(b.currency, 3).toUpperCase(), spelling: clip(b.spelling, 40), reach: clip(b.reach, 20),
    colours: (Array.isArray(b.colours) ? b.colours : []).filter((c) => /^#[0-9A-Fa-f]{6}$/.test(c)).slice(0, 4).join(","),
    font_head: clip(b.font_head, 80), font_body: clip(b.font_body, 80), web_images: b.web_images === "yes" ? "yes" : "no", ai_images: b.ai_images === "yes" ? "yes" : "no",
    terms_version: clip(b.terms_version, 40), agree_terms: "yes", digital_consent: "yes", consent_at: clip(b.consent_at, 40) || new Date().toISOString(),
    photos: String(Math.max(0, Math.min(9999, parseInt(b.photos, 10) || 0))), has_logo: b.has_logo === "yes" ? "yes" : "no", has_guidelines: b.has_guidelines === "yes" ? "yes" : "no",
  };
  (b.competitors || []).slice(0, 5).forEach((x, i) => { meta[`comp_${i + 1}`] = clip(`${x.name}|${x.url || ""}`, 480); });
  (b.style || []).slice(0, 5).forEach((x, i) => { meta[`style_${i + 1}`] = clip(`${x.name}|${x.url || ""}`, 480); });
  Object.entries(meta).forEach(([k, v]) => f.append(`metadata[${k}]`, v));

  const r = await fetch("https://api.stripe.com/v1/checkout/sessions", {
    method: "POST", headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/x-www-form-urlencoded" }, body: f,
  });
  const j = await r.json();
  if (!r.ok) return res.status(502).json({ error: "Couldn't open checkout" });
  return res.status(200).json({ url: j.url });
};
