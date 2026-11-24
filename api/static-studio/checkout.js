// POST /api/static-studio/checkout
// Creates a Stripe Checkout session with the onboarding answers in its metadata.
// Vercel environment variables (set in Vercel, never in code):
//   STRIPE_SECRET_KEY, STRIPE_PRICE_BRAND, STRIPE_PRICE_AGENCY
const NICHES = ["agencies", "saas", "fitness", "ecommerce", "builders", "other"];
const clip = (s, n) => String(s || "").slice(0, n);

module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ error: "Method not allowed" });
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) return res.status(503).json({ error: "Checkout isn't switched on yet" });
  let b = req.body || {};
  if (typeof b === "string") { try { b = JSON.parse(b); } catch { b = {}; } }

  const plan = b.plan === "agency" ? "agency" : "brand";
  const price = plan === "agency" ? process.env.STRIPE_PRICE_AGENCY : process.env.STRIPE_PRICE_BRAND;
  if (!price) return res.status(503).json({ error: "This licence isn't on sale yet" });
  if (!b.brand || !b.website || !b.email) return res.status(400).json({ error: "Missing brand, website or email" });

  const origin = `https://${req.headers["x-forwarded-host"] || req.headers.host}`;
  const f = new URLSearchParams();
  f.append("mode", "payment");
  f.append("line_items[0][price]", price);
  f.append("line_items[0][quantity]", "1");
  f.append("customer_email", clip(b.email, 200));
  f.append("allow_promotion_codes", "true");
  f.append("success_url", `${origin}/static-studio/thanks?session_id={CHECKOUT_SESSION_ID}`);
  f.append("cancel_url", `${origin}/static-studio/start`);
  const meta = {
    product: "static-studio", plan, brand: clip(b.brand, 200), website: clip(b.website, 300),
    niche: NICHES.includes(b.niche) ? b.niche : "other", ai: clip(b.ai, 60),
    audience: clip(b.audience, 480), goal: clip(b.goal, 480),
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
