#!/usr/bin/env python3
"""CONTENT SOURCE ONLY: NICHES and demo ad tiles. The live pages are built by tools/build_ss_site.py (design A, Midnight).

  python3 tools/build_static_studio.py                 -> static-studio/ (live site, absolute links)
  python3 tools/build_static_studio.py --preview DIR   -> DIR (relative links, for a private preview)

Pages: index (main), one page per industry, page-studio, start (onboarding), thanks (after Stripe)."""
import html, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREVIEW = "--preview" in sys.argv
OUT = Path(sys.argv[sys.argv.index("--preview") + 1]) if PREVIEW else ROOT / "static-studio"
OUT.mkdir(parents=True, exist_ok=True)
E = html.escape

def link(page):          # page: "" for home, or "agencies", "start" etc.
    if PREVIEW:
        return (page or "index") + ".html"
    return "/static-studio/" + page
def asset(path):         # path inside static-studio/, e.g. "ss.css", "logos/claude.svg"
    return path if PREVIEW else "/static-studio/" + path
def img(path):           # path inside /img/
    return "img/" + path if PREVIEW else "/img/" + path

PRICE = {"static": 69, "pages": 69, "bundle": 99}
REFUND_DAYS = 7
AI = [("claude", "claude.svg"), ("chatgpt", "chatgpt.svg"), ("cursor", "cursor.svg"), ("gemini", "gemini.svg"), ("copilot", "copilot.svg")]
DESIGN = [("paper", "paper.png"), ("canva", "canva.svg"), ("figma", "figma.svg")]
WEB = [("shopify", "shopify.svg"), ("webflow", "webflow.svg"), ("framer", "framer.svg")]

def logos(items, label):
    chips = "".join(f'<span class="chip" title=""><img src="{asset("logos/" + f)}" alt="{n}"></span>' for n, f in items)
    return f'<div class="logos"><span class="lbl">{E(label)}</span>{chips}</div>'

# ---------- example ad tiles (made-up demo brands) ----------
def ad(kind, bg, fg, tag, h="", s="", extra="", cta=""):
    c = f'<div class="ad" style="background:{bg};color:{fg}"><div class="tag">{E(tag)}</div>'
    if kind == "hero":
        c += f'<div class="h">{h}</div><div class="s">{s}</div>' + (f'<div class="cta" style="background:{fg};color:{bg}">{E(cta)}</div>' if cta else "")
    elif kind == "quote":
        c += f'<div class="qcard"><div class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div><div style="margin-top:6px;font-weight:600;line-height:1.35">{h}</div><div style="margin-top:6px;opacity:.6;font-size:10px">{s}</div></div>'
    elif kind == "compare":
        c += f'<div class="h" style="margin-top:12px;font-size:18px">{h}</div><table>{extra}</table>'
    elif kind == "note":
        c += f'<div class="note"><b>{h}</b>{s}</div>'
    elif kind == "search":
        c += f'<div class="search">&#128269;&nbsp; {h}</div><div class="h" style="font-size:19px">{s}</div>'
    elif kind == "big":
        c += f'<div class="big">{h}</div><div class="s">{s}</div>'
    return c + "</div>"

def rows(items):
    return "<tr><td></td><td><b>Us</b></td><td><b>Them</b></td></tr>" + "".join(f"<tr><td>{E(a)}</td><td>&#10003;</td><td>&#10005;</td></tr>" for a in items)

NICHES = {
 "agencies": dict(
   name="Marketing agencies", short="Agencies", card="Fresh creative for every client, without growing the team",
   demo="Ember &amp; Oak", demo_note="a made-up homewares client of a made-up agency",
   title="Static Studio for agencies: 100 researched, editable ads per client",
   h1="100 ads per client. <em>Without</em> another designer.",
   lede="Your clients want fresh creative every week. Static Studio researches each client's competitors and past ads, writes a messaging brief, then builds 100 editable ads in the design tool your team already uses.",
   pains=[("Creative is the bottleneck", "Media buyers wait on designers while every client wants new tests every week."),
          ("Every client starts from zero", "A new brand, a new voice and a new offer. Getting each one right takes hours."),
          ("Designers eat the margin", "Hiring more designers to keep up eats the profit on every retainer.")],
   ads=[ad("hero","#2C2A26","#F5EFE6","Ember & Oak","Slow evenings start here","Hand-poured candles for the home you live in.",cta="Shop the range"),
        ad("quote","#E9E1D4","#2C2A26","Ember & Oak","&ldquo;The only candle my partner hasn&rsquo;t complained about.&rdquo;","Verified buyer"),
        ad("compare","#F5EFE6","#2C2A26","Ember & Oak","Not all candles are made the same","",rows(["Soy and coconut wax","Cotton wick","Refill program"])),
        ad("note","#B9A58C","#2C2A26","Ember & Oak","Things my lounge needed:","1. A rug that isn&rsquo;t grey<br>2. Better lamps<br>3. That candle everyone asks about"),
        ad("search","#3E4A3D","#F5EFE6","Ember & Oak","candles that don't smell fake","Here&rsquo;s the one people keep coming back to."),
        ad("big","#C86B3C","#FFF7EE","Ember & Oak","3 for 2","On every candle this weekend only.")],
   brief=[("Core promise", "A home that feels finished, without the effort.", ""),
          ("Message 1", "Natural wax that burns clean, for people who notice the difference.", "proven"),
          ("Message 2", "The candle guests ask about.", "supported"),
          ("Customer words", "&ldquo;smells expensive&rdquo;, &ldquo;doesn&rsquo;t give me a headache&rdquo;", "")],
   bullets=["A separate brand kit, research and messaging brief for every client", "A messaging brief you can present to the client", "100 ads per client in 4:5 and 9:16", "Editable files your client can change too"],
   faqs=[("Can I use it for every client?", "Agency use is something we're confirming before launch. Ask us at kelsey@cfiveconsulting.com and we'll tell you exactly what's included."),
         ("Do my clients need Paper, Canva or Figma?", "No. Your team builds in your tool and exports the finished ads. You can share the editable files if a client wants them.")]),
 "saas": dict(
   name="SaaS businesses", short="SaaS", card="Ads that explain your product in one image",
   demo="Ledgerly", demo_note="a made-up invoicing app",
   title="Static Studio for SaaS: static ads that make your software make sense",
   h1="Ads that make your <em>software</em> make sense.",
   lede="Most SaaS ads are a screenshot and a slogan. Static Studio studies your competitors and the brands your buyers already love, then builds 100 feature, comparison and problem-solution ads from your real product.",
   pains=[("Hard to show in one image", "Software is abstract. A screenshot alone doesn't sell the outcome."),
          ("Everyone sounds the same", "&ldquo;All-in-one platform&rdquo; ads blur together in the feed."),
          ("No designer on the growth team", "New ads wait in the design queue behind the product roadmap.")],
   ads=[ad("search","#0E2A47","#EAF2FF","Ledgerly","how to stop chasing invoices","Ledgerly sends the reminders for you."),
        ad("compare","#EAF2FF","#0E2A47","Ledgerly","Spreadsheets vs Ledgerly","",rows(["Automatic reminders","Card and bank payments","Live cash view"])),
        ad("hero","#1F6FEB","#FFFFFF","Ledgerly","Get paid without the awkward follow-up","Invoices, reminders and payments in one place.",cta="Start free"),
        ad("note","#DCE7F5","#0E2A47","Ledgerly","Friday admin, before:","Chase 6 invoices<br>Update the spreadsheet<br>Email the accountant"),
        ad("quote","#0E2A47","#EAF2FF","Ledgerly","&ldquo;I stopped dreading the end of the month.&rdquo;","Freelance designer"),
        ad("big","#F4C542","#0E2A47","Ledgerly","0","awkward follow-up emails to write yourself.")],
   brief=[("Core promise", "Get paid on time without chasing anyone.", ""),
          ("Message 1", "Automatic reminders do the awkward part for you.", "proven"),
          ("Message 2", "See your cash at a glance, not in a spreadsheet.", "supported"),
          ("Customer words", "&ldquo;I hate chasing clients&rdquo;, &ldquo;month end used to take a day&rdquo;", "")],
   bullets=["Feature, comparison and problem-solution formats built for software", "Built from your real product screenshots and features", "Angles for each buyer: the founder, ops and finance", "Claims locked to what your site and docs say"],
   faqs=[("Will it use my product screenshots?", "Yes. Add them during setup and the ads are built around them, with editable text on top."),
         ("Can it target different buyers?", "Yes. The messaging brief splits angles by buyer, for example the founder who signs off and the team who uses it.")]),
 "fitness": dict(
   name="Online fitness coaches", short="Fitness coaches", card="Stand out from every other transformation post",
   demo="Forge Coaching", demo_note="a made-up online coaching business",
   title="Static Studio for fitness coaches: ads that sell your coaching",
   h1="Ads that don't look like <em>every other coach's</em>.",
   lede="Every coach runs the same transformation post. Static Studio studies the coaches you compete with and finds the messages already working in your own ad account, then builds 100 ads around your method and your offer, inside Meta's rules.",
   pains=[("Everyone runs the same ad", "Before and after, a discount, a countdown. The feed is full of it."),
          ("Meta's rules are strict", "Body-focused claims and some before and after images get ads rejected."),
          ("No time to design", "You'd rather coach clients than fight with Canva at 10pm.")],
   ads=[ad("hero","#141414","#F2F2F2","Forge Coaching","Training that fits a 40-hour week","Three sessions. Real food. A coach in your pocket.",cta="Apply now"),
        ad("note","#EDEDED","#141414","Forge Coaching","Excuses I used to have:","No time<br>Don't like gyms<br>Hate meal plans"),
        ad("quote","#D9F99D","#141414","Forge Coaching","&ldquo;First program I&rsquo;ve stuck to past week three.&rdquo;","Forge client"),
        ad("compare","#141414","#F2F2F2","Forge Coaching","Generic app vs your coach","",rows(["Plan built for you","Weekly check-ins","Adjusts when life happens"])),
        ad("search","#2D2D2D","#F2F2F2","Forge Coaching","workout plan for busy parents","Start with three sessions a week."),
        ad("big","#D9F99D","#141414","Forge Coaching","3x","sessions a week. That's the plan to start.")],
   brief=[("Core promise", "A plan that fits your week, so you actually stick to it.", ""),
          ("Message 1", "Workouts that fit around work and family.", "proven"),
          ("Message 2", "A coach who changes the plan when life happens.", "supported"),
          ("Customer words", "&ldquo;I always quit by week three&rdquo;, &ldquo;no time&rdquo;", "")],
   bullets=["Your best past ads found and rebuilt, with sale periods kept separate", "Angles from your method, offer and real client wins", "Follows Meta's health and fitness ad rules", "Ads for lead magnets and for applications"],
   faqs=[("Does it use before and after photos?", "Only where Meta's rules allow it and you have the client's permission. Anything that could get an ad rejected is flagged."),
         ("I don't have many photos. Does it still work?", "Yes. Many strong formats are text-led: notes, comparisons and quotes. You can add photos any time.")]),
 "ecommerce": dict(
   name="E-commerce brands", short="E-commerce", card="Never run out of ads to test",
   demo="Ember &amp; Oak", demo_note="a made-up homewares brand",
   title="Static Studio for e-commerce: 100 statics from your products, reviews and offers",
   h1="Never run out of <em>ads to test</em>.",
   lede="Creative fatigue kills good campaigns. Static Studio studies your competitors and your own best ads, then turns your products, reviews and offers into 100 editable statics, ready to test.",
   pains=[("Ads burn out fast", "Your best ad slows down and there's nothing ready to replace it."),
          ("Testing needs volume", "You can't find winners with three new ads a month."),
          ("Designers are slow and expensive", "Every new batch is another invoice and another week.")],
   ads=[ad("hero","#3E4A3D","#F5EFE6","Ember & Oak","Make the lounge your favourite room","Candles, throws and lamps made to be lived with.",cta="Shop now"),
        ad("quote","#F5EFE6","#2C2A26","Ember & Oak","&ldquo;Guests ask about it every single time.&rdquo;","Verified buyer"),
        ad("big","#C86B3C","#FFF7EE","Ember & Oak","Free","shipping on orders over $80."),
        ad("note","#E9E1D4","#2C2A26","Ember & Oak","Cosy season checklist:","Throw on the couch<br>Lamps, not the big light<br>That candle"),
        ad("compare","#F5EFE6","#2C2A26","Ember & Oak","The difference is in the wax","",rows(["Natural soy blend","Clean burn","Small batches"])),
        ad("search","#2C2A26","#F5EFE6","Ember & Oak","gift for someone who has everything","They don't have this yet.")],
   brief=[("Core promise", "Make home feel like the best place to be.", ""),
          ("Message 1", "The candle guests ask about.", "proven"),
          ("Message 2", "Natural wax, clean burn.", "supported"),
          ("Customer words", "&ldquo;smells like a cabin&rdquo;, &ldquo;my go-to gift&rdquo;", "")],
   bullets=["Built from your products, reviews and live offers", "Your best past ads found and rebuilt", "Every format: reviews, offers, comparisons, notes and more", "4:5 and 9:16 for every ad"],
   faqs=[("Does it work with Shopify?", "Yes. It reads your public store, so it works with Shopify, WooCommerce or any site. Nothing is installed on your store."),
         ("Can it make ads for one product or a sale?", "Yes. Point the plan at a product, collection or offer and the batch is built around it.")]),
 "builders": dict(
   name="Builders and trades", short="Builders", card="Professional ads from your own job photos",
   demo="Ridgeline Builders", demo_note="a made-up residential builder",
   title="Static Studio for builders and trades: professional ads from your job photos",
   h1="Professional ads from your <em>own job photos</em>.",
   lede="Most building companies rely on word of mouth and a few home-made posts. Static Studio studies the builders you compete with and turns your projects, reviews and services into 100 professional ads.",
   pains=[("No designer, no time", "You're on site all day. Ads are the last thing on the list."),
          ("Ads look home-made", "A phone photo and a caption don't show the quality of the work."),
          ("Word of mouth is unpredictable", "Some months the phone rings, some months it doesn't.")],
   ads=[ad("hero","#1F2A33","#F3F1EC","Ridgeline Builders","Built properly the first time","New homes and renovations, sketch to handover.",cta="Get a quote"),
        ad("quote","#E8E3D9","#1F2A33","Ridgeline Builders","&ldquo;On time, on budget, and the site was tidy every day.&rdquo;","Renovation client"),
        ad("compare","#F3F1EC","#1F2A33","Ridgeline Builders","What to ask your builder","",rows(["Fixed-price quote","One project manager","Weekly updates"])),
        ad("note","#D7CFC0","#1F2A33","Ridgeline Builders","Before you renovate:","1. Set the budget<br>2. Get a fixed quote<br>3. Ask who's on site"),
        ad("search","#33414C","#F3F1EC","Ridgeline Builders","builders near me who answer the phone","We call back the same day."),
        ad("big","#C9A227","#1F2A33","Ridgeline Builders","Free","site visit and written quote. No pressure.")],
   brief=[("Core promise", "A builder who turns up, keeps you posted and finishes on time.", ""),
          ("Message 1", "Fixed-price quotes, no surprises.", "supported"),
          ("Message 2", "One person to call, start to finish.", "supported"),
          ("Customer words", "&ldquo;they actually answered the phone&rdquo;, &ldquo;tidy site&rdquo;", "")],
   bullets=["Built from your own job photos and reviews", "Ads for new builds, renovations and every service you offer", "Local, quote-focused calls to action", "Change any ad by asking your AI"],
   faqs=[("I only have phone photos. Is that enough?", "Yes. Good phone photos of finished jobs work well. The best ones are picked and the text and layout are built around them."),
         ("Does it work for trades too?", "Yes. Roofers, electricians, plumbers, landscapers and other trades use the same formats.")]),
}
ALL_TILES = [t for n in NICHES.values() for t in n["ads"]]

# ---------- shared parts ----------
def head(title, desc, page_link):
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="/img/og.png"><meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="{img('icon-32.png')}"><link rel="apple-touch-icon" href="{img('icon-180.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600;1,9..144,500&family=Instrument+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{asset('ss.css')}">
</head><body>
<nav><div class="wrap">
  <a class="brand" href="{link('')}"><span class="mark">CFive</span><span class="sub">Static Studio</span></a>
  <a class="link" href="{link('')}#how">How it works</a><a class="link" href="{link('')}#examples">Examples</a><a class="link" href="{link('page-studio')}">Page Studio</a><a class="link" href="{link('')}#pricing">Pricing</a><a class="link" href="{link('')}#faq">FAQ</a>
  <span class="sp"></span><a class="btn sm blue" href="{link('start')}?kit=bundle">Get both, ${PRICE['bundle']}</a>
</div></nav>
"""

def foot():
    niche_links = "".join(f'<a href="{link(k)}">{E(v["short"])}</a>' for k, v in NICHES.items())
    return f"""<footer><div class="wrap">
  <span>Static Studio and Page Studio are made by <a href="/">CFive Consulting</a> · <a href="mailto:kelsey@cfiveconsulting.com">kelsey@cfiveconsulting.com</a> · &copy; 2026</span>
  <span class="niches-l">{niche_links}<a href="{link('page-studio')}">Page Studio</a></span>
</div></footer>
</body></html>
"""

def wall(tiles):
    cols = [tiles[i::3] for i in range(3)]
    return '<div class="wall" aria-hidden="true">' + "".join(f'<div class="col">{"".join(c * 2)}</div>' for c in cols) + "</div>"

STEPS = [("01", "Tell us about your brand", "Your website, 5 competitors and 5 brands whose style you love. Takes about 3 minutes."),
         ("02", "Run it in your AI", "Download your personalised kit and open it in the AI you already use. It does the research and writes your messaging brief."),
         ("03", "Get 100 editable ads", "Approve the brief, and your ads arrive in your design tool with every layer editable, in 4:5 and 9:16.")]
def steps():
    return '<div class="steps">' + "".join(f'<div class="step"><div class="n">{n}</div><h3>{E(a)}</h3><p>{E(b)}</p></div>' for n, a, b in STEPS) + "</div>"

def ai_window(prompt, tiles):
    return f"""<div class="win" role="img" aria-label="An AI chat building 100 ads">
<div class="bar"><i></i><i></i><i></i><span>your AI · static-studio</span></div>
<div class="body"><div class="you">{E(prompt)}</div>
<div class="ln" style="margin-top:12px">Reading your website and your last 90 days of ads <b>done</b></div>
<div class="ln">Studying 5 competitors and 5 style brands in the Meta Ad Library <b>done</b></div>
<div class="ln">Writing your messaging brief: 4 key messages, each with proof <b>done</b></div>
<div class="ln">Building 100 ads in your design tool, every layer editable <b>done</b></div>
<div class="mini">{"".join(tiles[:5])}</div></div></div>"""

def brief_card(n):
    tag = {"": "", "proven": ' <span class="lvl">proven</span>', "supported": ' <span class="lvl sup">supported</span>'}
    rows_ = "".join(f'<dt>{E(a)}</dt><dd>{b}{tag[lv]}</dd>' for a, b, lv in n["brief"])
    return f'<dl class="brief">{rows_}</dl>'

def chain(n):
    return f"""<div class="chain">
<div class="card"><span class="eyebrow">1 · Research</span><h3>10 brands and your own ads, studied</h3>
<ul class="ticks"><li>Your best past ads, grouped by message</li><li>5 competitors' longest-running ads</li><li>5 style brands your customers love</li><li>Sale periods kept separate</li></ul></div>
<div class="card"><span class="eyebrow">2 · Messaging brief</span><h3>Ranked messages, each with proof</h3><div style="margin-top:14px">{brief_card(n)}</div></div>
<div class="card"><span class="eyebrow">3 · The ad</span><h3>Built from the approved brief</h3>{n['ads'][0]}</div>
</div>"""

def before_after():
    return """<div class="ba">
<div class="side before"><span class="lab">Before</span><h3>Hours of tabs, guesswork and blank canvases</h3>
<div class="tabs2"><span>Ad library</span><span>Canva</span><span>Notes app</span><span>Spreadsheets</span><span>Old ads folder</span></div>
<ul><li>Scrolling competitors' ads with no system</li><li>Guessing which message to lead with</li><li>Rebuilding the same layouts by hand</li></ul></div>
<div class="side after"><span class="lab">After</span><h3>One brief, 100 ads, every layer editable</h3>
<ul><li>Your best messages found in your own ad account</li><li>A messaging brief you approve before anything is built</li><li>100 ads in your design tool, in 4:5 and 9:16</li><li>Changes made by asking your AI</li></ul></div></div>"""

def compare():
    rows_ = [("Payment", f"${PRICE['static']} once", "Every month"), ("Runs in the AI you already pay for", "&#10003;", "&#10005;"),
             ("Learns from your own past ads", "&#10003;", "Rarely"), ("A written messaging brief you approve", "&#10003;", "&#10005;"),
             ("Ads editable in your design tool", "&#10003;", "Some"), ("Your files stay on your computer", "&#10003;", "&#10005;")]
    def cell(v):
        cls = "y" if v == "&#10003;" else ("n" if v == "&#10005;" else "")
        return f'<td class="c {cls}">{v}</td>'
    body = "".join(f"<tr><td>{a}</td>{cell(b)}{cell(c)}</tr>" for a, b, c in rows_)
    return f'<div class="tablewrap"><table class="compare"><tr><th></th><th class="c">Static Studio</th><th class="c">Typical monthly ad tools</th></tr>{body}</table></div>'

def pricing(niche=""):
    q = f"&niche={niche}" if niche else ""
    def card(key, name, desc, ticks, feature=False, badge=""):
        t = "".join(f"<li>{E(x)}</li>" for x in ticks)
        return f'''<div class="price{' feature' if feature else ''}">{f'<span class="badge">{E(badge)}</span>' if badge else ''}<span class="eyebrow">{E(name)}</span>
<div class="amt">${PRICE[key]}<small>once</small></div><p class="muted" style="margin-top:6px">{E(desc)}</p><ul class="ticks">{t}</ul>
<a class="btn {'light' if feature else 'blue'}" href="{link('start')}?kit={key}{q}">Get {E(name)}</a></div>'''
    return '<div class="prices">' + card("static", "Static Studio", "100 researched, editable static ads, and more whenever you need them.",
        ["Brand kit from your website", "Insights from your own past ads", "Competitor and style research", "Messaging brief you approve", "100 ads per run, 4:5 and 9:16", "Editable in Paper, Canva or Figma"]) + card(
        "bundle", "Both kits", "Static Studio and Page Studio together. Ads and the pages they send people to.",
        ["Everything in Static Studio", "Everything in Page Studio", "One brand kit shared by both", "Ads and landing pages that say the same thing"], True, f"Save ${PRICE['static'] + PRICE['pages'] - PRICE['bundle']}") + card(
        "pages", "Page Studio", "High-converting landing pages, built by your AI and sent to your site as a draft.",
        ["Research on 10 competitor and style sites", "A section-by-section page plan you approve", "Responsive pages, checked on mobile", "Drafts in Shopify, Webflow or Framer, or plain files"]) + "</div>" + \
        f'<div class="assure"><span>Pay once, no subscription</span><span>{REFUND_DAYS}-day refund</span><span>Runs in the AI you already use</span><span>Your files stay yours</span></div>'

FAQS = [
  ("What do I need to run it?", "A paid plan for one of the AI apps shown above, on a computer (the desktop app, not the browser), plus your design tool: Paper, Canva or Figma. Setup checks everything and explains anything missing in plain words."),
  ("Which AI does it work with?", "The AI apps shown in the logo strip: it runs inside the app on your computer. You keep using the AI plan you already pay for."),
  ("Is it really a one-off payment?", f"Yes. ${PRICE['static']} for one kit or ${PRICE['bundle']} for both. No subscription, no credits, no seats. If it isn't right for you, ask for a refund within {REFUND_DAYS} days."),
  ("Will it copy my competitors' ads?", "No. Research shapes the formats and angles. Their copy, photos and people are never used. Your ads are built from your own brand, products and approved claims."),
  ("Does it make things up?", "No. Every claim and offer comes from your website or what you confirm during setup. If something can't be backed up, it isn't used."),
  ("Does it change my ad account?", "Never. It only reads your past ads and results to find what's working. It can't edit, pause or create ads."),
  ("Can I edit the ads myself?", "Yes. Every ad arrives in your design tool with each headline, button and shape on its own layer. Edit by hand or ask your AI."),
  ("What does it cost to run?", "Your AI plan covers the work. AI-generated product photos are optional and paid to the image provider; you're always shown the cost and asked first. Most brands use their own photos."),
]
def faq(extra=()):
    return "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in list(extra) + FAQS)

def closing(cta_link, tiles):
    return f"""<section class="dark closing"><div class="wrap">
<span class="eyebrow">Ready when you are</span><h2 style="margin-top:12px">Your next 100 ads, built from evidence.</h2>
<p class="lede" style="margin:16px auto 0">Pay once. Run it in your own AI. Edit everything.</p>
<div class="ctas"><a class="btn light" href="{cta_link}">Get started</a><a class="btn ghost" href="{link('')}#pricing">See pricing</a></div>
<div class="row">{"".join(tiles[:6])}</div></div></section>"""

# ---------- main page ----------
def main_page():
    on = ' class="on"'
    tab_btns = "".join(f'<button type="button" data-tab="{k}"{on if i == 0 else ""}>{E(v["short"])}</button>' for i, (k, v) in enumerate(NICHES.items()))
    tab_panels = "".join(f'<div class="tabpanel" data-panel="{k}"{"" if i == 0 else " hidden"}>{"".join(v["ads"])}</div>' for i, (k, v) in enumerate(NICHES.items()))
    niche_cards = "".join(f'<a class="niche" href="{link(k)}"><b>{E(v["short"])}</b><span>{E(v["card"])}</span><i>See examples &rarr;</i></a>' for k, v in NICHES.items())
    return head("Static Studio by CFive: 100 researched, editable ads from your own AI",
                "Static Studio studies your past ads, your competitors and the brands you love, writes a messaging brief, then builds 100 editable static ads in your own AI. Pay once.", "") + f"""
<section class="dark hero"><div class="wrap">
  <div class="copy">
    <span class="pill"><span class="dot"></span>Pay once · ${PRICE['static']}</span>
    <h1>100 ads built from <em>evidence</em>. Yours to edit.</h1>
    <p class="lede">Static Studio reads your website and your best past ads, studies 5 competitors and 5 brands you love, writes a messaging brief, then builds 100 static ads you can edit. It all runs in the AI you already use.</p>
    <div class="ctas"><a class="btn light" href="{link('start')}">Get Static Studio, ${PRICE['static']}</a><a class="btn ghost" href="#examples">See examples</a></div>
    {logos(AI, "Works in")}{logos(DESIGN, "Edit in")}
  </div>
  {wall(ALL_TILES)}
</div></section>

<section id="how"><div class="wrap">
  <div class="head"><span class="eyebrow">How it works</span><h2>From your website to 100 ads in three steps.</h2></div>
  {steps()}
</div></section>

<section class="dark"><div class="wrap split">
  <div><span class="eyebrow">Runs in your own AI</span><h2 style="margin-top:12px">Nothing new to log into. <em>No monthly fee.</em></h2>
  <p class="lede" style="margin-top:16px">Static Studio is a kit your AI follows. It does the research, writes the brief and builds the ads on your computer, using the AI plan you already pay for.</p>
  {logos(AI, "Works in")}</div>
  {ai_window("Make 100 ads for my candle brand. Use our site and our best past ads.", NICHES['ecommerce']['ads'])}
</div></section>

<section><div class="wrap">
  <div class="head"><span class="eyebrow">Evidence you can see</span><h2>Every ad backed by a reason, not a guess.</h2>
  <p class="lede">Before a single ad is made, you get a messaging brief: the messages worth running, ranked, each with the proof behind it. You approve it first.</p></div>
  {chain(NICHES['ecommerce'])}
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="head"><span class="eyebrow">Before and after</span><h2>Stop starting from a blank canvas.</h2></div>
  {before_after()}
</div></section>

<section id="examples" style="background:var(--card);border-block:1px solid var(--line)"><div class="wrap">
  <div class="head"><span class="eyebrow">Examples</span><h2>Built for your kind of business.</h2><p class="lede">Example ads for made-up demo brands. Pick an industry.</p></div>
  <div class="tabs" role="tablist">{tab_btns}</div>{tab_panels}
  <div class="niches" style="margin-top:40px">{niche_cards}</div>
</div></section>

<section><div class="wrap split">
  <div><span class="eyebrow">Editable, not flat</span><h2 style="margin-top:12px">AI ads you can <em>actually edit</em>.</h2>
  <p class="lede" style="margin-top:16px">Every ad arrives in your design tool with each headline, button, badge and photo on its own layer. Canva users get the finished ad and an editable version right below it.</p>
  {logos(DESIGN, "Edit in")}</div>
  <div class="grid2">{NICHES['fitness']['ads'][0]}{NICHES['fitness']['ads'][2]}</div>
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="head"><span class="eyebrow">Pay once</span><h2>Less than a month of most ad tools.</h2></div>
  {compare()}
</div></section>

<section id="pricing" style="background:var(--card);border-block:1px solid var(--line)"><div class="wrap">
  <div class="head center" style="margin-inline:auto"><span class="eyebrow">Pricing</span><h2>One payment. Yours to keep.</h2><p class="lede">You pay once. No credits, no seats, no subscription.</p></div>
  {pricing()}
</div></section>

<section id="faq"><div class="wrap" style="max-width:900px">
  <span class="eyebrow">Questions</span><h2 style="margin:12px 0 24px">Good to know</h2>
  {faq()}
</div></section>
{closing(link('start'), ALL_TILES[6:])}
<script>
document.querySelectorAll('[data-tab]').forEach(function (b) {{ b.addEventListener('click', function () {{
  document.querySelectorAll('[data-tab]').forEach(function (x) {{ x.classList.toggle('on', x === b); }});
  document.querySelectorAll('[data-panel]').forEach(function (p) {{ p.hidden = p.dataset.panel !== b.dataset.tab; }});
}}); }});
</script>
""" + foot()

# ---------- industry pages ----------
def niche_page(key, n):
    pains = "".join(f'<div class="card"><h3>{E(a)}</h3><p>{b}</p></div>' for a, b in n["pains"])
    bullets = "".join(f"<li>{E(b)}</li>" for b in n["bullets"])
    prompt = {"agencies": "Make 100 ads for our new candle client, from their site and their past ads.",
              "saas": "Build 100 ads for our invoicing app from our features and our competitors' gaps.",
              "fitness": "Make 100 ads for my online coaching. Use my method and my best past ads.",
              "ecommerce": "Make 100 ads for our store from our products, reviews and offers.",
              "builders": "Make 100 ads for my building company from my job photos and reviews."}[key]
    return head(n["title"], n["lede"], key) + f"""
<section class="dark hero"><div class="wrap">
  <div class="copy">
    <span class="pill"><span class="dot"></span>Static Studio for {E(n['name'].lower())}</span>
    <h1>{n['h1']}</h1>
    <p class="lede">{E(n['lede'])}</p>
    <div class="ctas"><a class="btn light" href="{link('start')}?niche={key}">Get Static Studio, ${PRICE['static']}</a><a class="btn ghost" href="#examples">See examples</a></div>
    {logos(AI, "Works in")}{logos(DESIGN, "Edit in")}
  </div>
  {wall(n['ads'] + n['ads'][::-1])}
</div></section>

<section><div class="wrap">
  <div class="head"><span class="eyebrow">Sound familiar?</span><h2>The problem with ads for {E(n['name'].lower())}.</h2></div>
  <div class="grid3">{pains}</div>
</div></section>

<section class="dark"><div class="wrap split">
  <div><span class="eyebrow">Runs in your own AI</span><h2 style="margin-top:12px">Ask once. Get 100 ads.</h2>
  <p class="lede" style="margin-top:16px">Your AI does the research, writes the messaging brief and builds the ads on your computer.</p>
  <ul class="ticks">{bullets}</ul></div>
  {ai_window(prompt, n['ads'])}
</div></section>

<section id="how"><div class="wrap">
  <div class="head"><span class="eyebrow">Evidence you can see</span><h2>Your messaging brief comes first.</h2>
  <p class="lede">Here's an extract from the brief for {n['demo']}, {n['demo_note']}. You approve yours before any ad is built.</p></div>
  {chain(n)}
</div></section>

<section id="examples" style="background:var(--card);border-block:1px solid var(--line)"><div class="wrap">
  <div class="head"><span class="eyebrow">Examples</span><h2>Ads for {E(n['short'].lower())}, built the Static Studio way.</h2><p class="lede">Example ads for {n['demo']}, {n['demo_note']}.</p></div>
  <div class="tabpanel">{"".join(n['ads'])}</div>
</div></section>

<section><div class="wrap">
  <div class="head"><span class="eyebrow">How it works</span><h2>Three steps.</h2></div>
  {steps()}
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="head"><span class="eyebrow">Pay once</span><h2>Less than a month of most ad tools.</h2></div>
  {compare()}
</div></section>

<section id="pricing" style="background:var(--card);border-block:1px solid var(--line)"><div class="wrap">
  <div class="head center" style="margin-inline:auto"><span class="eyebrow">Pricing</span><h2>One payment. Yours to keep.</h2></div>
  {pricing(key)}
</div></section>

<section id="faq"><div class="wrap" style="max-width:900px">
  <span class="eyebrow">Questions</span><h2 style="margin:12px 0 24px">Good to know</h2>
  {faq(n['faqs'])}
</div></section>
{closing(link('start') + '?niche=' + key, n['ads'] + n['ads'])}
""" + foot()

# ---------- Page Studio ----------
def page_mock(title, accent, sub):
    return f"""<div class="card" style="padding:0;overflow:hidden">
<div style="background:{accent};color:#fff;padding:26px 24px"><div style="font:500 11px var(--mono);opacity:.8;letter-spacing:.08em;text-transform:uppercase">Landing page · draft</div>
<div style="font:500 28px/1.05 var(--serif);margin-top:12px">{E(title)}</div><div style="margin-top:8px;opacity:.85;font-size:14px">{E(sub)}</div>
<div style="display:inline-block;margin-top:14px;background:#fff;color:{accent};font-weight:700;font-size:13px;padding:8px 14px;border-radius:99px">Shop now</div></div>
<div style="padding:18px 24px;display:grid;grid-template-columns:repeat(3,1fr);gap:10px">{"".join('<div style="height:54px;border-radius:8px;background:#EEF0F4"></div>' for _ in range(3))}</div>
<div style="padding:0 24px 22px;display:grid;gap:8px">{"".join(f'<div style="height:10px;border-radius:9px;background:#EEF0F4;width:{w}%"></div>' for w in (92, 80, 64))}</div></div>"""

def page_studio():
    sections = ["Hero with one clear promise", "Proof: reviews, logos or numbers you can back up", "Benefits in your customer's words", "How it works", "Comparison with the old way", "Objections answered", "Offer and guarantee", "Final call to action"]
    return head("Page Studio by CFive: landing pages built by your own AI",
                "Page Studio researches competitor pages, plans every section from your messaging brief, then builds a responsive landing page and sends it to Shopify, Webflow or Framer as a draft.", "page-studio") + f"""
<section class="dark hero"><div class="wrap">
  <div class="copy">
    <span class="pill"><span class="dot"></span>Page Studio · ${PRICE['pages']} once</span>
    <h1>Landing pages that say <em>what your ads promise</em>.</h1>
    <p class="lede">Page Studio studies competitor pages, plans every section from your messaging brief, then builds a fast, mobile-first landing page and sends it to your site as a draft for you to check.</p>
    <div class="ctas"><a class="btn light" href="{link('start')}?kit=pages">Get Page Studio, ${PRICE['pages']}</a><a class="btn ghost" href="{link('start')}?kit=bundle">Get both, ${PRICE['bundle']}</a></div>
    {logos(AI, "Works in")}{logos(WEB, "Sends to")}
  </div>
  <div class="grid2">{page_mock("Make the lounge your favourite room", "#3E4A3D", "Candles, throws and lamps made to be lived with.")}{page_mock("Training that fits a 40-hour week", "#141414", "Three sessions. Real food. A coach in your pocket.")}</div>
</div></section>

<section><div class="wrap">
  <div class="head"><span class="eyebrow">How it works</span><h2>From research to a draft page in four steps.</h2></div>
  <div class="grid2">
   <div class="card"><span class="eyebrow">01</span><h3 style="margin-top:10px">Research</h3><p>Studies 5 competitor pages and 5 pages from brands your customers love: section order, offers, proof and calls to action.</p></div>
   <div class="card"><span class="eyebrow">02</span><h3 style="margin-top:10px">Page plan</h3><p>A section-by-section plan with real copy from your brand kit and messaging brief. You approve it before anything is built.</p></div>
   <div class="card"><span class="eyebrow">03</span><h3 style="margin-top:10px">Build and check</h3><p>Clean, responsive sections, checked on mobile for readable text, tappable buttons and nothing spilling off the screen.</p></div>
   <div class="card"><span class="eyebrow">04</span><h3 style="margin-top:10px">Send as a draft</h3><p>To your Shopify store through your page builder, to Webflow or Framer, or as plain files for any site. Nothing goes live until you say so.</p></div>
  </div>
</div></section>

<section class="dark"><div class="wrap split">
  <div><span class="eyebrow">Every section with a job</span><h2 style="margin-top:12px">Built from the sections that sell.</h2>
  <p class="lede" style="margin-top:16px">Page Studio plans each page from proven section orders for product pages, lead pages, service pages and offers.</p></div>
  <div class="card"><ol style="padding-left:22px;display:grid;gap:10px;font-size:17px">{"".join(f"<li>{E(s)}</li>" for s in sections)}</ol></div>
</div></section>

<section><div class="wrap split">
  <div><span class="eyebrow">Better together</span><h2 style="margin-top:12px">Ads and pages that say the same thing.</h2>
  <p class="lede" style="margin-top:16px">Page Studio uses the same brand kit and messaging brief as Static Studio, so the page people land on keeps the promise your ad made.</p>
  <div class="ctas" style="margin-top:26px"><a class="btn blue" href="{link('start')}?kit=bundle">Get both kits, ${PRICE['bundle']}</a></div></div>
  <div class="grid2">{NICHES['ecommerce']['ads'][0]}{page_mock("Make the lounge your favourite room", "#3E4A3D", "Candles, throws and lamps made to be lived with.")}</div>
</div></section>

<section id="pricing" style="background:var(--card);border-block:1px solid var(--line)"><div class="wrap">
  <div class="head center" style="margin-inline:auto"><span class="eyebrow">Pricing</span><h2>One payment. Yours to keep.</h2></div>
  {pricing()}
</div></section>
""" + foot()

# ---------- onboarding ----------
def radio_logos(name, items, extra=()):
    out = "".join(f'<label><input type="radio" name="{name}" value="{n}"><img src="{asset("logos/" + f)}" alt=""> {E(n.capitalize() if n not in ("chatgpt",) else "ChatGPT")}</label>' for n, f in items)
    return out + "".join(f'<label><input type="radio" name="{name}" value="{v}"> {E(t)}</label>' for v, t in extra)

def start_page():
    niche_opts = "".join(f'<option value="{k}">{E(v["name"])}</option>' for k, v in NICHES.items()) + '<option value="other">Something else</option>'
    def brand_rows(prefix):
        return "".join(f'<div class="brandrow"><input name="{prefix}_name_{i}" placeholder="Brand name" aria-label="Brand {i} name"><input name="{prefix}_url_{i}" placeholder="Website (optional)" inputmode="url" aria-label="Brand {i} website"></div>' for i in range(1, 6))
    kits = (f'<label><input type="radio" name="kit" value="static" checked><b>Static Studio</b><span>100 researched, editable ads</span><span class="pr">${PRICE["static"]} once</span></label>'
            f'<label><input type="radio" name="kit" value="bundle"><b>Both kits</b><span>Ads and landing pages</span><span class="pr">${PRICE["bundle"]} once</span></label>'
            f'<label><input type="radio" name="kit" value="pages"><b>Page Studio</b><span>Landing pages, sent as drafts</span><span class="pr">${PRICE["pages"]} once</span></label>')
    return head("Get started | Static Studio by CFive", "Tell us about your brand, your competitors and the brands you love. Your kit sets itself up from your answers.", "start") + f"""
<main class="ob">
  <span class="eyebrow">Get started</span>
  <div class="progress" id="progress"><i></i><i></i><i></i><i></i><i></i><i></i></div>
  <form id="ob" novalidate>

  <div class="panel on" data-step="1">
    <h2>Choose your kit and tell us about your business</h2>
    <p>Your kit reads your website to learn your brand, products and offers.</p>
    <div class="fields">
      <div><div class="fl">Which kit?</div><div class="choice kits">{kits}</div></div>
      <label>Business or brand name<input name="brand" required autocomplete="organization"></label>
      <label>Website<input name="website" required inputmode="url" placeholder="yourbrand.com"></label>
      <label>Industry<select name="niche" required><option value="">Choose one</option>{niche_opts}</select></label>
    </div>
  </div>

  <div class="panel" data-step="2">
    <h2>Who are your competitors?</h2>
    <p>Up to 5 brands in your category that sell to the same customers. Add at least 3. Not sure? Add who you can, and your AI will suggest the rest.</p>
    <div class="fields">{brand_rows("comp")}</div>
  </div>

  <div class="panel" data-step="3">
    <h2>Which brands do you love the look of?</h2>
    <p>Up to 5 brands outside your industry that your customers would also like. For a daylight lamp brand, that might be a smart ring, a mattress brand and a premium skincare line.</p>
    <div class="fields">{brand_rows("style")}</div>
  </div>

  <div class="panel" data-step="4">
    <h2>Your customers and your goal</h2>
    <p>A few lines is plenty. Your AI fills in the detail from your website.</p>
    <div class="fields">
      <label>Who is your ideal customer?<textarea name="audience" placeholder="For example: busy parents in their 30s who want to get fit at home"></textarea></label>
      <label>What should the ads and pages do? <small>Your main product, offer or goal</small><textarea name="goal" placeholder="For example: sell our winter bundle, or book discovery calls"></textarea></label>
      <div><div class="fl">Do you have a Meta ad account with past ads? <small>Your kit can read it to find what's already working. It never changes anything.</small></div>
      <div class="choice"><label><input type="radio" name="ad_account" value="yes"> Yes</label><label><input type="radio" name="ad_account" value="no"> No</label><label><input type="radio" name="ad_account" value="not-yet"> Not yet</label></div></div>
    </div>
  </div>

  <div class="panel" data-step="5">
    <h2>Your setup</h2>
    <p>So your kit gives you the right instructions from the start.</p>
    <div class="fields">
      <div><div class="fl">Which AI do you use?</div><div class="choice">{radio_logos("ai", AI, [("not-sure", "Not sure yet")])}</div></div>
      <div data-for="static"><div class="fl">Where do you want to edit your ads?</div><div class="choice">{radio_logos("design", DESIGN, [("files", "Just give me files")])}</div></div>
      <div data-for="pages"><div class="fl">Where does your website live?</div><div class="choice">{radio_logos("platform", WEB, [("other", "Somewhere else")])}</div></div>
      <label class="check"><input type="checkbox" name="ready" value="yes"><span>I have a paid plan for one of these AI apps, on a computer (the desktop app, not the browser). <small>Not sure? Choose it anyway and setup will check for you.</small></span></label>
    </div>
  </div>

  <div class="panel" data-step="6">
    <h2>Check your details</h2>
    <p>Your answers go into your personalised setup file, so research starts straight away.</p>
    <dl class="summary" id="summary"></dl>
    <div class="fields">
      <label>Email for your download and receipt<input name="email" type="email" required autocomplete="email"></label>
    </div>
    <div class="note2">You pay once, with no subscription. If it isn't right for you, ask for a refund within {REFUND_DAYS} days.</div>
  </div>

  <p class="err" id="err" role="alert"></p>
  <div class="obnav"><button type="button" class="btn ghost" id="back" style="color:var(--ink)">Back</button><button type="button" class="btn blue" id="next">Continue</button></div>
  </form>
</main>
<script>window.SS_PRICES = {{static: {PRICE['static']}, pages: {PRICE['pages']}, bundle: {PRICE['bundle']}}}; window.SS_API = "{'' if PREVIEW else '/api/static-studio/checkout'}";</script>
<script src="{asset('onboarding.js')}"></script>
""" + foot()

def thanks_page():
    return head("You're in | Static Studio by CFive", "Your download and setup steps.", "thanks") + f"""
<main class="ob">
  <span class="eyebrow">Payment received</span>
  <h1 style="font-size:clamp(36px,4.6vw,56px);margin-top:12px">You're in. Let's get you set up.</h1>
  <p class="lede" style="margin-top:16px">We've emailed your receipt. Your downloads are below.</p>
  <div class="summary" id="order" style="margin-top:28px"><p class="muted">Loading your order...</p></div>
  <h2 style="font-size:30px;margin-top:48px">Next steps</h2>
  <ol class="ticks" style="list-style:none">
    <li><b>Open your design tool</b> (Paper Desktop, Canva or Figma) and keep it open.</li>
    <li><b>Download your kit</b> and your setup file, and put them in one folder.</li>
    <li><b>Open that folder in your AI</b> and type: <code>set up static studio</code>. It checks everything and connects to your tools.</li>
    <li><b>Run the research.</b> Your competitors and style brands are already in your setup file.</li>
  </ol>
  <p class="muted" style="margin-top:28px">Changed your mind? You can ask for a refund within {REFUND_DAYS} days at kelsey@cfiveconsulting.com.</p>
</main>
<script src="{asset('thanks.js')}"></script>
""" + foot()

pages = {"index.html": main_page(), "start.html": start_page(), "thanks.html": thanks_page(), "page-studio.html": page_studio()}
for k, v in NICHES.items():
    pages[f"{k}.html"] = niche_page(k, v)
for name, doc in pages.items():
    assert "—" not in doc and "–" not in doc, f"dash in {name}"
    (OUT / name).write_text(doc)
if PREVIEW:
    src = ROOT / "static-studio"
    for f in ["ss.css", "onboarding.js", "thanks.js"]:
        shutil.copy(src / f, OUT / f)
    shutil.copytree(src / "logos", OUT / "logos", dirs_exist_ok=True)
    (OUT / "img").mkdir(exist_ok=True)
    for f in ["icon-32.png", "icon-180.png"]:
        shutil.copy(ROOT / "img" / f, OUT / "img" / f)
print("built", sorted(pages), "->", OUT)
