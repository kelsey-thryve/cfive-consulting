#!/usr/bin/env python3
"""Builds the Static Studio pages under /static-studio/ from the content below.
Run from the repo root: python3 tools/build_static_studio.py
Pages: index (main), one page per niche, start (onboarding), thanks (after Stripe checkout)."""
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static-studio"
OUT.mkdir(exist_ok=True)
E = html.escape

# Prices are placeholders until Kelsey sets them. Shown with a "TBC" tag in the preview.
PRICES = {"brand": "TBC", "agency": "TBC"}
AIS = ["Claude", "ChatGPT", "Codex", "Cursor", "Gemini", "GitHub Copilot"]

# ---------- example ad tiles (demo brands are made up) ----------
def ad(kind, bg, fg, tag, h="", s="", extra="", cta=""):
    c = f'<div class="ad" style="background:{bg};color:{fg}"><div class="tag">{E(tag)}</div>'
    if kind == "hero":
        c += f'<div class="h">{h}</div><div class="s">{s}</div>' + (f'<div class="cta" style="color:{fg}"><span>{E(cta)}</span></div>' if cta else "")
    elif kind == "quote":
        c += f'<div class="card"><div class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div><div style="margin-top:6px;font-weight:600;line-height:1.35">{h}</div><div style="margin-top:6px;opacity:.6;font-size:11px">{s}</div></div>'
    elif kind == "compare":
        c += f'<div class="h" style="margin-top:14px;font-size:20px">{h}</div><table>{extra}</table>'
    elif kind == "note":
        c += f'<div class="note"><b>{h}</b>{s}</div>'
    elif kind == "search":
        c += f'<div class="search">&#128269;&nbsp; {h}</div><div class="h" style="font-size:21px">{s}</div>'
    elif kind == "big":
        c += f'<div class="big">{h}</div><div class="s">{s}</div>'
    return c + "</div>"

def rows(items):
    return "<tr><td></td><td><b>Us</b></td><td><b>Them</b></td></tr>" + "".join(
        f"<tr><td>{E(a)}</td><td>&#10003;</td><td>&#10005;</td></tr>" for a in items)

NICHES = {
 "agencies": dict(
   name="Marketing agencies", short="Agencies", card="Fresh creative for every client, without growing the team",
   demo="Northbound Media", demo_note="a made-up agency, making ads for its made-up client Ember &amp; Oak",
   title="Static ads for marketing agencies | Static Studio by CFive",
   h1="100 on-brand static ads per client. Every layer editable.",
   lede="Your clients want new creative every week. Static Studio researches each client's competitors, plans 100 ads from their brand and builds them in Paper, so your team edits and ships instead of starting from a blank canvas.",
   pains=[("Creative is the bottleneck", "Media buyers are waiting on designers, and every client wants fresh tests every week."),
          ("Every client is different", "New brand, new voice, new offer. Getting each one right takes hours of setup."),
          ("Designers cost more than the retainer allows", "Hiring more designers eats the margin on every account.")],
   ads=[ad("hero","#2C2A26","#F5EFE6","Ember & Oak","Slow evenings start here","Hand-poured candles for the home you actually live in.",cta="Shop the range"),
        ad("quote","#E9E1D4","#2C2A26","Ember & Oak","&ldquo;The only candle my partner hasn&rsquo;t complained about.&rdquo;","Verified buyer"),
        ad("compare","#F5EFE6","#2C2A26","Ember & Oak","Not all candles are made the same","",rows(["Soy and coconut wax","Cotton wick","Refill program"])),
        ad("note","#B9A58C","#2C2A26","Ember & Oak","Things my lounge needed:","1. A rug that isn&rsquo;t grey<br>2. Better lamps<br>3. That candle everyone asks about"),
        ad("search","#3E4A3D","#F5EFE6","Ember & Oak","candles that don't smell fake","Here&rsquo;s the one people keep coming back to."),
        ad("big","#C86B3C","#FFF7EE","Ember & Oak","3 for 2","On every candle this weekend only.")],
   bullets=["Agency licence: use it across all your clients", "A separate brand kit and research file for each client", "Hand over editable Paper files your client can change", "Turn winning ads into new variations in minutes"],
   faqs=[("Can I use it for every client?", "Yes. The agency licence covers your agency and all of its clients. You can't resell or share the system itself."),
         ("Do my clients need Paper?", "No. Your team builds and edits in Paper, then exports finished ads. You can share Paper files with clients if they want to edit too.")]),
 "saas": dict(
   name="SaaS businesses", short="SaaS", card="Ads that explain your product in one image",
   demo="Ledgerly", demo_note="a made-up invoicing app",
   title="Static ads for SaaS | Static Studio by CFive",
   h1="Static ads that make your software make sense.",
   lede="Most SaaS ads are a screenshot and a slogan. Static Studio studies your competitors and the brands your buyers already love, then builds 100 feature, comparison and problem-solution ads from your real product.",
   pains=[("Hard to show in one image", "Software is abstract. A screenshot alone doesn't sell the outcome."),
          ("Every competitor sounds the same", "&ldquo;All-in-one platform&rdquo; ads blur together in the feed."),
          ("No designer on the growth team", "Ads wait in the design queue behind the product roadmap.")],
   ads=[ad("search","#0E2A47","#EAF2FF","Ledgerly","how to stop chasing invoices","Ledgerly sends the reminders for you."),
        ad("compare","#EAF2FF","#0E2A47","Ledgerly","Spreadsheets vs Ledgerly","",rows(["Automatic reminders","Card and bank payments","Live cash view"])),
        ad("hero","#1F6FEB","#FFFFFF","Ledgerly","Get paid without the awkward follow-up","Invoices, reminders and payments in one place.",cta="Start free"),
        ad("note","#DCE7F5","#0E2A47","Ledgerly","Friday admin, before:","Chase 6 invoices<br>Update the spreadsheet<br>Email the accountant<br><br><b>After: done.</b>"),
        ad("quote","#0E2A47","#EAF2FF","Ledgerly","&ldquo;I stopped dreading the end of the month.&rdquo;","Freelance designer"),
        ad("big","#F4C542","#0E2A47","Ledgerly","0","awkward follow-up emails to write yourself.")],
   bullets=["Feature, comparison and problem-solution formats built for software", "Uses your real product screenshots and features", "Separate angles for each buyer (founder, ops, finance)", "Claims locked to what your site and docs actually say"],
   faqs=[("Will it use my product screenshots?", "Yes. Add screenshots during setup and the system builds them into the ads, with editable text on top."),
         ("Can it target different buyers?", "Yes. The plan splits angles by buyer type, for example the founder who signs off and the team who uses it.")]),
 "fitness": dict(
   name="Online fitness coaches", short="Fitness coaches", card="Stand out from every other transformation post",
   demo="Forge Coaching", demo_note="a made-up online coaching business",
   title="Static ads for online fitness coaches | Static Studio by CFive",
   h1="Ads that sell your coaching, not just a before and after.",
   lede="Every coach runs the same transformation post. Static Studio studies the coaches you compete with and the brands your clients love, then builds 100 ads around your method, your offer and your real client wins, inside Meta's rules.",
   pains=[("Everyone runs the same ad", "Before and after, a discount, a countdown. The feed is full of it."),
          ("Meta's rules are strict", "Body-focused claims and some before and after images get ads rejected or accounts restricted."),
          ("No time to design", "You'd rather coach clients than fight with Canva at 10pm.")],
   ads=[ad("hero","#141414","#F2F2F2","Forge Coaching","Training that fits a 40-hour week","Three sessions. Real food. A coach in your pocket.",cta="Apply now"),
        ad("note","#EDEDED","#141414","Forge Coaching","Excuses I used to have:","No time<br>Don't like gyms<br>Hate meal plans<br><br><b>Turns out I needed a plan, not motivation.</b>"),
        ad("quote","#D9F99D","#141414","Forge Coaching","&ldquo;First program I&rsquo;ve actually stuck to past week three.&rdquo;","Forge client"),
        ad("compare","#141414","#F2F2F2","Forge Coaching","Generic app vs your coach","",rows(["Plan built for you","Weekly check-ins","Adjusts when life happens"])),
        ad("search","#2D2D2D","#F2F2F2","Forge Coaching","workout plan for busy parents","Start with three sessions a week."),
        ad("big","#D9F99D","#141414","Forge Coaching","3x","sessions a week. That's the whole plan to start.")],
   bullets=["Angles built from your method, offer and real client stories", "Follows Meta's health and fitness ad rules", "Works for 1:1, group and app-based coaching", "Ads for both lead magnets and direct applications"],
   faqs=[("Does it use before and after photos?", "Only where Meta's rules allow it and you have the client's permission. The system flags anything that could get an ad rejected."),
         ("I don't have many photos. Does it still work?", "Yes. Many of the best formats are text-led, like notes, comparisons and quotes. You can add photos any time.")]),
 "ecommerce": dict(
   name="E-commerce brands", short="E-commerce", card="Enough new creative to keep testing",
   demo="Ember &amp; Oak", demo_note="a made-up homewares brand",
   title="Static ads for e-commerce brands | Static Studio by CFive",
   h1="100 static ads from your products, reviews and offers.",
   lede="Creative fatigue kills good campaigns. Static Studio studies your competitors and the brands your customers love, then turns your products, reviews and offers into 100 editable statics, ready to test.",
   pains=[("Ads burn out fast", "Your best ad slows down and there's nothing ready to replace it."),
          ("Testing needs volume", "You can't find winners with three ads a month."),
          ("Agencies and designers are slow and expensive", "Every new batch is another invoice and another week.")],
   ads=[ad("hero","#3E4A3D","#F5EFE6","Ember & Oak","Make the lounge the best room in the house","Candles, throws and lamps made to be lived with.",cta="Shop now"),
        ad("quote","#F5EFE6","#2C2A26","Ember & Oak","&ldquo;Guests ask about it every single time.&rdquo;","Verified buyer"),
        ad("big","#C86B3C","#FFF7EE","Ember & Oak","Free","shipping on orders over $80."),
        ad("note","#E9E1D4","#2C2A26","Ember & Oak","Cosy season checklist:","Throw on the couch<br>Lamps, not the big light<br>That candle that smells like a cabin"),
        ad("compare","#F5EFE6","#2C2A26","Ember & Oak","The difference is in the wax","",rows(["Natural soy blend","Clean burn","Made in small batches"])),
        ad("search","#2C2A26","#F5EFE6","Ember & Oak","gift for someone who has everything","They don't have this yet.")],
   bullets=["Built from your products, reviews and live offers", "Every format: reviews, comparisons, offers, UGC-style notes and more", "4:5 and 9:16 for every ad", "Plan your next batch from what's winning"],
   faqs=[("Does it work with Shopify?", "It reads your public website, so it works with Shopify, WooCommerce or any store. Nothing needs to be installed on your store."),
         ("Can it make ads for one product or a sale?", "Yes. Point the plan at a product, collection or offer and it builds the batch around it.")]),
 "builders": dict(
   name="Building industry", short="Builders", card="Professional ads from your own job photos",
   demo="Ridgeline Builders", demo_note="a made-up residential builder",
   title="Static ads for builders and trades | Static Studio by CFive",
   h1="Professional ads from your own job photos.",
   lede="Most building companies rely on word of mouth and a few home-made posts. Static Studio studies the builders you compete with and the brands your clients trust, then turns your projects, reviews and services into 100 professional ads.",
   pains=[("No designer, no time", "You're on site all day. Ads are the last thing on the list."),
          ("Ads look home-made", "A phone photo and some text doesn't show the quality of the work."),
          ("Word of mouth is unpredictable", "Some months the phone rings, some months it doesn't.")],
   ads=[ad("hero","#1F2A33","#F3F1EC","Ridgeline Builders","Built properly the first time","New homes and renovations, from first sketch to handover.",cta="Get a quote"),
        ad("quote","#E8E3D9","#1F2A33","Ridgeline Builders","&ldquo;On time, on budget, and the site was tidy every day.&rdquo;","Renovation client"),
        ad("compare","#F3F1EC","#1F2A33","Ridgeline Builders","What to ask your builder","",rows(["Fixed-price quote","One project manager","Weekly updates"])),
        ad("note","#D7CFC0","#1F2A33","Ridgeline Builders","Before you renovate:","1. Set the budget<br>2. Get a fixed quote<br>3. Ask who's on site each day"),
        ad("search","#33414C","#F3F1EC","Ridgeline Builders","builders near me who answer the phone","We call back the same day."),
        ad("big","#C9A227","#1F2A33","Ridgeline Builders","Free","site visit and written quote. No pressure.")],
   bullets=["Built from your own project photos and reviews", "Ads for new builds, renovations and each service you offer", "Local, quote-focused calls to action", "No design skills needed: change ads by asking your AI"],
   faqs=[("I only have phone photos. Is that enough?", "Yes. Good phone photos of finished jobs work well. The system picks the best ones and builds the text and layout around them."),
         ("Does it work for trades too?", "Yes. Roofers, electricians, plumbers, landscapers and other trades use the same formats.")]),
}

# ---------- shared parts ----------
def head(title, desc):
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="/img/og.png"><meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="/img/icon-32.png"><link rel="apple-touch-icon" href="/img/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Instrument+Sans:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/static-studio/ss.css">
</head><body>
<nav><div class="wrap">
  <a class="brand" href="/static-studio/"><img src="/img/cfive-logo-horizontal.png" alt="CFive Consulting"><span class="sub">Static Studio</span></a>
  <a class="link" href="/static-studio/#how">How it works</a><a class="link" href="/static-studio/#research">Research</a><a class="link" href="/static-studio/#pricing">Pricing</a><a class="link" href="/static-studio/#faq">FAQ</a>
  <span class="sp"></span><a class="btn sm blue" href="/static-studio/start">Get started</a>
</div></nav>
"""

def foot():
    links = "".join(f'<a href="/static-studio/{k}">{E(v["short"])}</a>' for k, v in NICHES.items())
    return f"""<footer><div class="wrap">
  <span>Static Studio is made by <a href="/">CFive Consulting</a> · <a href="mailto:kelsey@cfiveconsulting.com">kelsey@cfiveconsulting.com</a> · &copy; 2026</span>
  <span class="niches">{links}</span>
</div></footer>
</body></html>
"""

STEPS = [("Tell us about your brand", "Add your website, 5 competitors and 5 brands whose style you love. Takes 3 minutes."),
         ("Install it in your AI", "Download your personalised pack and add it to Claude, ChatGPT, Codex, Cursor or another AI."),
         ("Research runs itself", "Your AI studies all 10 brands' ads and builds your messaging map and style board."),
         ("Approve the plan", "100 ad ideas with real copy: 10 angles by 10 formats. Change anything before it's built."),
         ("Edit and ship", "Ads arrive in Paper with every layer editable. Ask your AI for changes, then export.")]

def steps_html():
    return '<div class="steps">' + "".join(f'<div class="step"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in STEPS) + "</div>"

def ai_html():
    return '<div class="ai">' + "".join(f"<span>{E(a)}</span>" for a in AIS) + "</div>"

def pricing_html(feature="brand", niche=""):
    q = f"&niche={niche}" if niche else ""
    def card(key, name, who, ticks):
        t = "".join(f"<li>{E(x)}</li>" for x in ticks)
        cls = "price feature" if key == feature else "price"
        amt = PRICES[key]
        amt_html = f'{E(amt)} <span class="tbc">Price to confirm</span>' if amt == "TBC" else E(amt)
        return f'''<div class="{cls}"><span class="eyebrow">{E(name)}</span><div class="amt">{amt_html}</div>
<p class="muted">{E(who)}</p><ul class="ticks">{t}</ul>
<a class="btn {'blue' if key == feature else ''}" href="/static-studio/start?plan={key}{q}">Get started</a></div>'''
    return '<div class="prices">' + card("brand", "Brand licence", "One-off payment, for one business and its own brands.",
        ["The full Static Studio system", "Personalised setup from your onboarding answers", "Unlimited ads for your own brands", "Works with the major AI tools", "Updates for 12 months"]) + card(
        "agency", "Agency licence", "One-off payment, for agencies making ads for clients.",
        ["Everything in the brand licence", "Use it for all your clients", "A separate brand kit for each client", "Hand editable Paper files to clients", "Priority email support"]) + "</div>"

FAQS = [
  ("What do I need to run it?", "A paid AI plan (Claude, ChatGPT, Cursor or similar) on a computer, plus Paper Desktop, the free design app the ads are built in. Setup checks everything for you and explains anything missing."),
  ("Does it work with ChatGPT, or only Claude?", "Static Studio works with the major AI tools that can connect to Paper on your computer: Claude, ChatGPT and Codex, Cursor, Gemini and GitHub Copilot. You need the desktop app, not the browser version."),
  ("Will it copy my competitors' ads?", "No. Competitor and style research shapes the formats and angles. Their copy, photos and people are never used. Your ads are built from your own brand, products and claims."),
  ("Does it make things up?", "No. Every claim and offer in your ads comes from your website or what you confirm in setup. If something can't be backed up, it isn't used."),
  ("What does it cost to run?", "Your own AI plan covers the work. If you want AI-generated product photos, that's paid separately to the image provider, and the system always shows the cost and asks first. Most brands use their own photos."),
  ("Can I edit the ads myself?", "Yes. Every ad is built in Paper with each piece of text, button and shape on its own layer. Edit by hand, or ask your AI to change it."),
]

def faq_html(extra=()):
    return "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in list(extra) + FAQS)

# ---------- main page ----------
def main_page():
    niche_cards = "".join(f'<a class="niche" href="/static-studio/{k}"><b>{E(v["short"])}</b><span>{E(v["card"])}</span></a>' for k, v in NICHES.items())
    return head("Static Studio by CFive: 100 editable static ads from your AI",
                "Static Studio researches your competitors and the brands you love, then builds 100 on-brand static ads in Paper with every layer editable. Works with Claude, ChatGPT, Cursor and more.") + f"""
<section class="hero"><div class="wrap">
  <div>
    <span class="pill"><span class="dot"></span>By CFive Consulting</span>
    <h1>Your competitors' research. Your brand. 100 editable static ads.</h1>
    <p class="lede">Static Studio studies 5 competitors and 5 brands you love, finds the angles that work, and builds 100 on-brand static ads in Paper with every layer editable. It runs inside the AI you already use.</p>
    <div class="ctas"><a class="btn blue" href="/static-studio/start">Get started</a><a class="btn ghost" href="#how">See how it works</a></div>
    <p class="small">One-off payment. Works with Claude, ChatGPT, Codex, Cursor, Gemini and GitHub Copilot.</p>
  </div>
  <div><div class="ads">{''.join(NICHES['ecommerce']['ads'])}</div><p class="adcap">Example ads for Ember &amp; Oak, a made-up brand.</p></div>
</div></section>

<section id="how" style="background:var(--card);border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="wrap">
  <span class="eyebrow">How it works</span>
  <h2 style="margin-top:12px;max-width:760px">From your website to 100 ads, in five steps.</h2>
  {steps_html()}
</div></section>

<section id="research"><div class="wrap split">
  <div>
    <span class="eyebrow">The research</span>
    <h2 style="margin-top:12px">Ten brands studied before a single ad is made.</h2>
    <p class="lede" style="margin-top:16px">Most AI ad tools start from a blank prompt. Static Studio starts from what's already working for brands your customers see every day.</p>
    <ul class="ticks">
      <li>Pulls each brand's live ads from the Meta Ad Library and notes which have run the longest</li>
      <li>Maps their angles, offers, hooks and formats</li>
      <li>Finds the gaps nobody in your category is using</li>
      <li>Turns it all into a messaging map and style board for your brand</li>
    </ul>
  </div>
  <div class="groups">
    <div class="group"><h3>5 direct competitors</h3><p class="muted" style="margin-top:6px;font-size:15px">Same category, same customer.</p>
      <ul><li>The angles your customers already see</li><li>The offers you're up against</li><li>The formats they keep running</li></ul></div>
    <div class="group"><h3>5 style peers</h3><p class="muted" style="margin-top:6px;font-size:15px">Different category, same customer.</p>
      <ul><li>How your customer likes to be spoken to</li><li>What looks premium to them</li><li>Fresh formats your category isn't using</li></ul></div>
  </div>
</div></section>

<section class="dark"><div class="wrap split">
  <div>
    <span class="eyebrow">Built in Paper</span>
    <h2 style="margin-top:12px">Real design files, not flat images.</h2>
    <p class="lede" style="margin-top:16px">Every ad is built in Paper with each headline, button, badge and photo on its own layer, in 4:5 for the feed and 9:16 for Stories and Reels. Edit by hand, or just ask your AI.</p>
    <ul class="ticks"><li>Checked for mobile safe zones and readable text sizes</li><li>Only uses claims and offers from your own brand</li><li>Make variations of a winner in minutes</li></ul>
  </div>
  <div>
    <h3>Works with the AI you already use</h3>
    <p style="margin-top:10px;color:#C9CFDB">Static Studio runs in any of these AI tools on your computer, connected to Paper Desktop.</p>
    {ai_html()}
  </div>
</div></section>

<section><div class="wrap">
  <span class="eyebrow">Made for your industry</span>
  <h2 style="margin-top:12px">See it for your business.</h2>
  <div class="niches-grid">{niche_cards}</div>
</div></section>

<section id="pricing" style="background:var(--card);border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="wrap">
  <span class="eyebrow">Pricing</span>
  <h2 style="margin-top:12px">One payment. Unlimited ads.</h2>
  {pricing_html()}
</div></section>

<section id="faq"><div class="wrap" style="max-width:900px">
  <span class="eyebrow">Questions</span><h2 style="margin:12px 0 24px">Good to know</h2>
  {faq_html()}
</div></section>
""" + foot()

# ---------- niche pages ----------
def niche_page(key, n):
    pains = "".join(f'<div class="card"><h3>{E(a)}</h3><p>{b}</p></div>' for a, b in n["pains"])
    bullets = "".join(f"<li>{E(b)}</li>" for b in n["bullets"])
    feature = "agency" if key == "agencies" else "brand"
    return head(n["title"], n["lede"]) + f"""
<section class="hero"><div class="wrap">
  <div>
    <span class="pill"><span class="dot"></span>Static Studio for {E(n['name'].lower())}</span>
    <h1>{E(n['h1'])}</h1>
    <p class="lede">{E(n['lede'])}</p>
    <div class="ctas"><a class="btn blue" href="/static-studio/start?niche={key}&plan={feature}">Get started</a><a class="btn ghost" href="#how">How it works</a></div>
    <p class="small">One-off payment. Runs in the AI you already use.</p>
  </div>
  <div><div class="ads">{''.join(n['ads'])}</div><p class="adcap">Example ads for {n['demo']}, {n['demo_note']}.</p></div>
</div></section>

<section style="background:var(--card);border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="wrap">
  <span class="eyebrow">Sound familiar?</span>
  <h2 style="margin:12px 0 32px">The problem with ads for {E(n['name'].lower())}</h2>
  <div class="grid3">{pains}</div>
</div></section>

<section id="how"><div class="wrap">
  <span class="eyebrow">How it works</span>
  <h2 style="margin-top:12px;max-width:760px">Ten brands researched. One hundred ads built.</h2>
  {steps_html()}
</div></section>

<section class="dark"><div class="wrap split">
  <div>
    <span class="eyebrow">Made for {E(n['short'].lower())}</span>
    <h2 style="margin-top:12px">What you get</h2>
    <ul class="ticks">{bullets}</ul>
  </div>
  <div><h3>Works with the AI you already use</h3>{ai_html()}</div>
</div></section>

<section id="pricing"><div class="wrap">
  <span class="eyebrow">Pricing</span><h2 style="margin-top:12px">One payment. Unlimited ads.</h2>
  {pricing_html(feature, key)}
</div></section>

<section id="faq" style="background:var(--card);border-top:1px solid var(--line)"><div class="wrap" style="max-width:900px">
  <span class="eyebrow">Questions</span><h2 style="margin:12px 0 24px">Good to know</h2>
  {faq_html(n['faqs'])}
</div></section>
""" + foot()

# ---------- onboarding ----------
def start_page():
    niche_opts = "".join(f'<option value="{k}">{E(v["name"])}</option>' for k, v in NICHES.items()) + '<option value="other">Something else</option>'
    ai_opts = "".join(f'<label><input type="radio" name="ai" value="{E(a)}"> {E(a)}</label>' for a in AIS) + '<label><input type="radio" name="ai" value="Not sure"> Not sure yet</label>'
    def brand_rows(prefix, n):
        return "".join(f'<div class="brandrow"><input name="{prefix}_name_{i}" placeholder="Brand name"><input name="{prefix}_url_{i}" placeholder="Website (optional)" inputmode="url"></div>' for i in range(1, n + 1))
    return head("Get started | Static Studio by CFive", "Tell us about your brand, your competitors and the brands you love. Static Studio sets itself up from your answers.") + f"""
<main class="ob">
  <span class="eyebrow">Get started</span>
  <div class="progress" id="progress"><i></i><i></i><i></i><i></i><i></i></div>
  <form id="ob" novalidate>

  <div class="panel on" data-step="1">
    <h2>Tell us about your business</h2>
    <p>Static Studio reads your website to learn your brand, products and offers.</p>
    <div class="fields">
      <label>Business or brand name<input name="brand" required autocomplete="organization"></label>
      <label>Website<input name="website" required inputmode="url" placeholder="yourbrand.com"></label>
      <label>Industry<select name="niche" required><option value="">Choose one</option>{niche_opts}</select></label>
      <label>Are you buying for your own business or for clients?
        <div class="choice"><label><input type="radio" name="plan" value="brand" checked> My own business</label><label><input type="radio" name="plan" value="agency"> An agency, for clients</label></div></label>
    </div>
  </div>

  <div class="panel" data-step="2">
    <h2>Who are your competitors?</h2>
    <p>Up to 5 brands in your category that sell to the same customers. Add at least 3. Not sure? Add who you can, and your AI will suggest the rest.</p>
    <div class="fields">{brand_rows("comp", 5)}</div>
  </div>

  <div class="panel" data-step="3">
    <h2>Which brands do you love the look of?</h2>
    <p>Up to 5 brands outside your industry that your customers would also like. For a sleep lamp brand, that might be a smart ring, a mattress brand and a premium skincare line.</p>
    <div class="fields">{brand_rows("style", 5)}</div>
  </div>

  <div class="panel" data-step="4">
    <h2>Your customers and goals</h2>
    <p>A few lines is plenty. Your AI fills in the detail from your website.</p>
    <div class="fields">
      <label>Who is your ideal customer?<textarea name="audience" placeholder="For example: busy parents in their 30s who want to get fit at home"></textarea></label>
      <label>What do you want the ads to do? <small>Your main product, offer or goal</small><textarea name="goal" placeholder="For example: sell our winter bundle, or book discovery calls"></textarea></label>
      <label>Which AI do you use?<div class="choice">{ai_opts}</div></label>
    </div>
  </div>

  <div class="panel" data-step="5">
    <h2>Check your details</h2>
    <p>Your answers are saved into your personalised setup file, so research starts straight away.</p>
    <dl class="summary" id="summary"></dl>
    <div class="fields">
      <label>Email for your download and receipt<input name="email" type="email" required autocomplete="email"></label>
    </div>
  </div>

  <p class="err" id="err" role="alert"></p>
  <div class="obnav"><button type="button" class="btn ghost" id="back">Back</button><button type="button" class="btn blue" id="next">Continue</button></div>
  </form>
</main>
<script src="/static-studio/onboarding.js"></script>
""" + foot()

def thanks_page():
    return head("You're in | Static Studio by CFive", "Your Static Studio download and setup steps.") + """
<main class="ob">
  <span class="eyebrow">Payment received</span>
  <h1 style="font-size:clamp(36px,4.6vw,56px);margin-top:12px">You're in. Let's get you set up.</h1>
  <p class="lede" style="margin-top:16px" id="thanks-lede">We've emailed your receipt. Your download is below.</p>
  <div class="summary" id="order" style="margin-top:28px"><p class="muted">Loading your order...</p></div>
  <h2 style="font-size:30px;margin-top:48px">Next steps</h2>
  <ol class="ticks" style="list-style:none">
    <li><b>Install Paper Desktop</b> and open it. It's the free design app your ads are built in.</li>
    <li><b>Download your Static Studio pack</b> and unzip it into a folder.</li>
    <li><b>Open that folder in your AI</b> and type: <code>set up static studio</code>. It checks everything and connects to Paper.</li>
    <li><b>Run the research.</b> Your competitors and style brands are already in your setup file.</li>
  </ol>
</main>
<script src="/static-studio/thanks.js"></script>
""" + foot()

pages = {"index.html": main_page(), "start.html": start_page(), "thanks.html": thanks_page()}
for k, v in NICHES.items():
    pages[f"{k}.html"] = niche_page(k, v)
for name, doc in pages.items():
    assert "—" not in doc and "–" not in doc, f"dash in {name}"
    (OUT / name).write_text(doc)
print("built", sorted(pages))
