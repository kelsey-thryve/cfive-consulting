#!/usr/bin/env python3
"""Three design directions for the Static Studio main page, modelled on competitor sites.
  v1 Midnight  (dark, glow, product window: Konvert / Foreplay style)
  v2 Daylight  (light gradient, dashboard mock: Motion style)
  v3 Prompt    (interactive example prompt hero: Atria style)
Run: python3 tools/build_ss_variants.py [--preview DIR]  -> static-studio/v1.html, v2.html, v3.html"""
import html, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREVIEW = "--preview" in sys.argv
OUT = Path(sys.argv[sys.argv.index("--preview") + 1]) if PREVIEW else ROOT / "static-studio"
OUT.mkdir(parents=True, exist_ok=True)

# Reuse the demo ad tiles and industry content from the main generator without running it.
src = (ROOT / "tools" / "build_static_studio.py").read_text()
ns = {"__file__": str(ROOT / "tools" / "build_static_studio.py")}
_argv = sys.argv; sys.argv = ["x"]
exec(src[:src.index("# ---------- shared parts")], ns)
sys.argv = _argv
NICHES, E = ns["NICHES"], html.escape
TILES = {k: v["ads"] for k, v in NICHES.items()}
ALL = [t for v in TILES.values() for t in v]

def link(p): return (p or "index") + ".html" if PREVIEW else "/static-studio/" + p
def asset(p): return p if PREVIEW else "/static-studio/" + p
AI = ["claude.svg", "chatgpt.svg", "cursor.svg", "gemini.svg", "copilot.svg"]
DESIGN = ["paper.png", "canva.svg", "figma.svg"]
def logo_row(files): return "".join(f'<span class="lg"><img src="{asset("logos/" + f)}" alt=""></span>' for f in files)

TILE_CSS = """
.ad{aspect-ratio:4/5;border-radius:10px;overflow:hidden;position:relative;padding:14px;display:flex;flex-direction:column;font-size:11.5px;flex:none;font-family:"Instrument Sans",system-ui,sans-serif;text-align:left}
.ad .tag{font-size:8.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;opacity:.75}
.ad .h{font-family:"Fraunces",Georgia,serif;font-size:18px;line-height:1.05;letter-spacing:-.02em;margin-top:auto}
.ad .s{margin-top:6px;opacity:.85;line-height:1.35;font-size:10.5px}
.ad .cta{margin-top:8px;align-self:flex-start;font-weight:700;font-size:9.5px;padding:5px 10px;border-radius:99px}
.ad .qcard{background:#fff;color:#111;border-radius:8px;padding:10px;margin-top:auto;font-size:10.5px}
.ad .stars{color:#E8A317;letter-spacing:2px;font-size:10px}
.ad table{width:100%;border-collapse:collapse;margin-top:auto;font-size:9.5px}
.ad td{padding:4px 3px;border-top:1px solid rgba(0,0,0,.12)}
.ad td:nth-child(2),.ad td:nth-child(3){text-align:center;width:26%}
.ad .note{background:#FFFDF3;color:#222;border-radius:8px;padding:10px;margin-top:auto;font-size:10px;line-height:1.5}
.ad .note b{display:block;margin-bottom:3px}
.ad .search{background:#fff;color:#333;border-radius:99px;padding:7px 10px;font-size:9.5px;margin-top:10px}
.ad .big{font-family:"Fraunces",Georgia,serif;font-size:48px;line-height:.9;margin-top:auto}
"""

# ---------- product UI mocks (shared, themed by CSS variables) ----------
STEPS = [("Brand", "done"), ("Insights", "done"), ("Research", "done"), ("Messaging", "done"), ("Plan", "done"), ("Build", "now")]
def app_window(niche="ecommerce", brand="Ember &amp; Oak"):
    side = "".join(f'<div class="si {s}"><span class="dot"></span>{n}</div>' for n, s in STEPS)
    tiles = "".join(TILES[niche] + TILES[niche][:4])
    return f"""<div class="app"><div class="app-side"><div class="app-brand"><span class="mk"></span>Static Studio</div>
<div class="app-sec">{brand}</div>{side}<div class="app-sec" style="margin-top:18px">Tools</div>
<div class="si"><img src="{asset('logos/claude.svg')}" alt="">Your AI</div><div class="si"><img src="{asset('logos/canva.svg')}" alt="">Design tool</div></div>
<div class="app-main"><div class="app-top"><div><b>100 ads</b><span>Built from your approved messaging brief</span></div><div class="app-btn">Open in your design tool</div></div>
<div class="app-tabs"><span class="on">All 100</span><span>Proven messages</span><span>Supported</span><span>New tests</span><span class="r">4:5 · 9:16</span></div>
<div class="app-grid">{tiles}</div></div></div>"""

def insights_mock():
    rows = [("Stop paying for candles that smell fake", 92, "proven"), ("The candle guests ask about", 78, "proven"), ("Hand-poured in small batches", 54, "supported"), ("3 for 2 weekend", 40, "sale")]
    r = "".join(f'<div class="ir"><div class="it">{E(m)}<span class="pill {t}">{"sale period" if t == "sale" else t}</span></div><div class="bar"><i style="width:{w}%"></i></div></div>' for m, w, t in rows)
    return f'<div class="mock"><div class="mock-h"><b>Your best messages</b><span>From your last 90 days of ads · example data</span></div>{r}</div>'

def brief_mock():
    return """<div class="mock doc"><div class="mock-h"><b>Messaging brief</b><span>Ember &amp; Oak · ready for your approval</span></div>
<div class="dl"><small>Core promise</small><p>Make home feel like the best place to be.</p></div>
<div class="dl"><small>Message 1 · proven</small><p>The candle guests ask about.</p><em>Proof: strongest message in your own ads</em></div>
<div class="dl"><small>Message 2 · supported</small><p>Natural wax, clean burn.</p><em>Proof: 40+ reviews mention it</em></div>
<div class="dl"><small>Words your customers use</small><p>"smells expensive", "my go-to gift"</p></div>
<div class="approve"><span>Approve brief</span><span class="ghost">Request changes</span></div></div>"""

def research_mock():
    comps = [("Competitor A", "Running 94 days", "Comparison"), ("Competitor B", "Running 61 days", "Review card"), ("Style brand C", "Running 120 days", "Notes app"), ("Style brand D", "Running 38 days", "Offer badge")]
    r = "".join(f'<div class="rr"><span class="av"></span><div><b>{a}</b><span>{b} · {c}</span></div></div>' for a, b, c in comps)
    return f'<div class="mock"><div class="mock-h"><b>Research</b><span>5 competitors + 5 style brands · Meta Ad Library</span></div>{r}<div class="rr note2">Gap found: nobody in your category runs comparison ads with real ingredients.</div></div>'

def layers_mock():
    t = TILES["fitness"][0]
    return f"""<div class="mock layers"><div class="lyr-ad">{t}</div><div class="lyr-list"><div class="mock-h" style="margin:0 0 10px"><b>Layers</b></div>
{''.join(f'<div class="ly"><span class="ic">{i}</span>{n}</div>' for i, n in [("T", "Headline"), ("T", "Subhead"), ("&#9634;", "Button"), ("T", "Button text"), ("&#9634;", "Background"), ("T", "Brand name")])}
<div class="lyr-tools">{logo_row(DESIGN)}</div></div></div>"""

FEATURES = [
 ("Learns from your own ads", "Finds the messages already working in your ad account, read-only, with sale periods kept separate.", insights_mock),
 ("Studies 10 brands for you", "Your 5 competitors and 5 brands your customers love, straight from the Meta Ad Library. Longest-running ads first.", research_mock),
 ("Writes the brief before the ads", "Ranked messages, each with its proof. You approve it before a single ad is made.", brief_mock),
 ("Every layer editable", "Ads arrive in Paper, Canva or Figma with each headline, button and shape on its own layer.", layers_mock),
]
WHO = [("E-commerce brands", "Never run out of ads to test.", "ecommerce"), ("Marketing agencies", "100 ads per client, no extra designer.", "agencies"),
       ("SaaS", "Ads that make your software make sense.", "saas"), ("Fitness coaches", "Ads that don't look like every other coach's.", "fitness"),
       ("Builders and trades", "Professional ads from your job photos.", "builders")]
FAQ = [("Which AI do I need?", "A paid plan for one of the AI apps shown, on a computer. You keep using the plan you already pay for."),
       ("Is it a one-off payment?", "Yes. $69 for one kit or $99 for both. No subscription, no credits. 7-day refund."),
       ("Will it copy my competitors?", "No. Research shapes formats and angles only. Your ads use your own brand, products and approved claims."),
       ("Does it touch my ad account?", "Never changes anything. It only reads past ads and results to find what works."),
       ("Can I edit the ads?", "Yes. Every ad arrives in your design tool with each piece on its own layer.")]

def faq_html(): return "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in FAQ)
def who_html(): return "".join(f'<a class="who" href="{link(k)}"><b>{E(n)}</b><span>{E(d)}</span><i>See examples &rarr;</i></a>' for n, d, k in WHO)
def price_html(dark=False):
    return f"""<div class="prices">
<div class="pc"><span class="pk">Static Studio</span><div class="pa">$69<small> once</small></div><p>100 researched ads, editable in your design tool.</p><a class="b2" href="{link('start')}?kit=static">Get Static Studio</a></div>
<div class="pc hot"><span class="badge">Save $39</span><span class="pk">Both kits</span><div class="pa">$99<small> once</small></div><p>Static Studio plus Page Studio. Ads and the pages they send people to.</p><a class="b1" href="{link('start')}?kit=bundle">Get both</a></div>
<div class="pc"><span class="pk">Page Studio</span><div class="pa">$69<small> once</small></div><p>Landing pages built by your AI, sent to your site as drafts.</p><a class="b2" href="{link('start')}?kit=pages">Get Page Studio</a></div></div>
<p class="assure">Pay once &nbsp;·&nbsp; 7-day refund &nbsp;·&nbsp; Runs in your own AI &nbsp;·&nbsp; Your files stay yours</p>"""

def page(title, font_link, css, body):
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title><meta name="robots" content="noindex, nofollow">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{font_link}&family=Fraunces:opsz,wght@9..144,500&family=Instrument+Sans:wght@400;600;700&display=swap">
<style>{BASE}{TILE_CSS}{css}</style></head><body>{body}</body></html>"""
    assert "—" not in doc and "–" not in doc
    return doc

# Shared structural CSS; each variant sets the tokens and its own look.
BASE = """
*{box-sizing:border-box;margin:0;padding:0}html{scroll-behavior:smooth}
body{font-family:var(--font);background:var(--bg);color:var(--fg);-webkit-font-smoothing:antialiased}
img{display:block;max-width:100%}a{color:inherit;text-decoration:none}
.w{max-width:1200px;margin:0 auto;padding-inline:32px}
nav{position:sticky;top:env(safe-area-inset-top,0px);z-index:30;background:var(--navbg);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
nav .w{display:flex;align-items:center;gap:30px;height:68px}
.logo{display:flex;align-items:center;gap:10px;font-weight:700;font-size:18px;letter-spacing:-.01em}
.logo .mk{width:28px;height:28px;border-radius:8px;background:var(--acc);display:grid;place-items:center;color:#fff;font-size:15px;font-weight:800}
nav .ln{font-size:15px;color:var(--muted)}nav .ln:hover{color:var(--fg)}
nav .sp{margin-left:auto}
.b1{display:inline-flex;align-items:center;gap:8px;background:var(--btn);color:var(--btnfg);font-weight:600;font-size:15px;padding:12px 20px;border-radius:var(--r);border:0;cursor:pointer;font-family:inherit;min-height:44px}
.b2{display:inline-flex;align-items:center;gap:8px;background:transparent;color:var(--fg);font-weight:600;font-size:15px;padding:12px 20px;border-radius:var(--r);border:1px solid var(--line2);min-height:44px}
.hero{text-align:center;padding-top:88px}
.badge0{display:inline-flex;align-items:center;gap:10px;border:1px solid var(--line2);border-radius:99px;padding:6px 14px 6px 6px;font-size:14px;color:var(--muted)}
.badge0 .lgs{display:flex}.badge0 .lg{width:24px;height:24px;margin-left:-6px;border:2px solid var(--bg)}.badge0 .lg:first-child{margin-left:0}
.lg{width:36px;height:36px;border-radius:10px;background:#fff;display:inline-grid;place-items:center;box-shadow:0 4px 12px -6px rgba(0,0,0,.4)}
.lg img{width:62%;height:62%;object-fit:contain}
.hero h1{font-size:clamp(42px,6.2vw,78px);line-height:1.02;letter-spacing:-.035em;font-weight:var(--hw);margin:22px auto 0;max-width:15ch;text-wrap:balance}
.hero p.sub{font-size:19px;line-height:1.55;color:var(--muted);max-width:620px;margin:20px auto 0}
.hero .ctas{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:30px}
.trust{display:flex;gap:10px 26px;justify-content:center;flex-wrap:wrap;margin-top:22px;font-size:14px;color:var(--muted)}
.trust span::before{content:"\\2713";margin-right:8px;color:var(--ok);font-weight:700}
.shot{margin:64px auto 0;max-width:1180px;position:relative}
.app{display:grid;grid-template-columns:220px 1fr;background:var(--appbg);border:1px solid var(--line2);border-radius:18px;overflow:hidden;text-align:left;box-shadow:0 50px 100px -40px rgba(0,0,0,.6)}
.app-side{border-right:1px solid var(--line);padding:16px 12px;font-size:13px;background:var(--appside)}
.app-brand{display:flex;align-items:center;gap:8px;font-weight:700;padding:4px 8px 14px}
.app-brand .mk{width:20px;height:20px;border-radius:6px;background:var(--acc)}
.app-sec{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);padding:6px 8px}
.si{display:flex;align-items:center;gap:10px;padding:8px;border-radius:8px;color:var(--fg2)}
.si img{width:16px;height:16px}
.si .dot{width:8px;height:8px;border-radius:50%;background:var(--ok)}
.si.now{background:var(--hl);color:var(--fg)}.si.now .dot{background:var(--acc);box-shadow:0 0 0 4px rgba(59,130,246,.25)}
.app-main{padding:18px 20px;min-width:0}
.app-top{display:flex;justify-content:space-between;align-items:center;gap:12px}
.app-top b{display:block;font-size:17px}.app-top span{font-size:13px;color:var(--muted)}
.app-btn{font-size:13px;font-weight:600;padding:9px 14px;border-radius:8px;background:var(--btn);color:var(--btnfg);white-space:nowrap}
.app-tabs{display:flex;gap:6px;margin:14px 0;font-size:13px;color:var(--muted);flex-wrap:wrap}
.app-tabs span{padding:6px 12px;border-radius:8px;border:1px solid var(--line)}.app-tabs .on{background:var(--hl);color:var(--fg)}.app-tabs .r{margin-left:auto;border:0}
.app-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;max-height:470px;overflow:hidden;mask-image:linear-gradient(180deg,#000 75%,transparent)}
section{padding-block:110px}
.sh{text-align:center;max-width:760px;margin:0 auto 56px}
.sh .kick{display:inline-block;font-size:13px;font-weight:600;color:var(--acc2);border:1px solid var(--line2);border-radius:99px;padding:5px 12px}
.sh h2{font-size:clamp(32px,4.2vw,52px);line-height:1.05;letter-spacing:-.03em;font-weight:var(--hw);margin-top:16px;text-wrap:balance}
.sh p{font-size:18px;color:var(--muted);margin-top:14px;line-height:1.55}
.feat{display:grid;grid-template-columns:1fr 1.1fr;gap:56px;align-items:center;padding:48px;border-radius:24px;background:var(--panel);border:1px solid var(--line);margin-bottom:24px;overflow:hidden;position:relative}
.feat:nth-child(even){grid-template-columns:1.1fr 1fr}.feat:nth-child(even) .ft{order:2}
.feat h3{font-size:clamp(26px,2.8vw,36px);line-height:1.1;letter-spacing:-.025em;font-weight:var(--hw)}
.feat p{font-size:17px;color:var(--muted);margin-top:14px;line-height:1.6}
.feat .num{font-size:13px;font-weight:600;color:var(--acc2)}
.mock{background:var(--appbg);border:1px solid var(--line2);border-radius:16px;padding:20px;text-align:left;font-size:14px;box-shadow:0 30px 60px -30px rgba(0,0,0,.5)}
.mock-h{margin-bottom:16px}.mock-h b{display:block;font-size:15px}.mock-h span{font-size:12.5px;color:var(--muted)}
.ir{margin-top:14px}.it{display:flex;justify-content:space-between;gap:10px;font-size:13.5px}
.pill{font-size:11px;font-weight:600;padding:2px 8px;border-radius:99px;white-space:nowrap}
.pill.proven{background:rgba(30,127,79,.16);color:var(--ok)}.pill.supported{background:rgba(59,130,246,.16);color:var(--acc2)}.pill.sale{background:rgba(234,179,8,.18);color:#B88A00}
.bar{height:8px;border-radius:9px;background:var(--line);margin-top:8px}.bar i{display:block;height:100%;border-radius:9px;background:var(--acc)}
.rr{display:flex;gap:12px;align-items:center;padding:11px 0;border-top:1px solid var(--line);font-size:13.5px}.rr:first-of-type{border-top:0}
.rr b{display:block}.rr span{color:var(--muted);font-size:12.5px}.rr .av{width:32px;height:32px;border-radius:9px;background:var(--hl);flex:none}
.rr.note2{border-radius:10px;background:var(--hl);border:0;padding:12px;margin-top:8px;color:var(--fg)}
.doc .dl{border-top:1px solid var(--line);padding:11px 0}.doc .dl small{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.doc .dl p{margin-top:3px;font-weight:600}.doc .dl em{display:block;font-style:normal;font-size:12px;color:var(--ok);margin-top:3px}
.approve{display:flex;gap:8px;margin-top:10px}.approve span{font-size:13px;font-weight:600;padding:8px 12px;border-radius:8px;background:var(--btn);color:var(--btnfg)}.approve .ghost{background:transparent;color:var(--fg);border:1px solid var(--line2)}
.layers{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start}
.lyr-ad .ad{outline:2px dashed var(--acc);outline-offset:4px}
.ly{display:flex;gap:10px;align-items:center;padding:8px 10px;border-radius:8px;font-size:13px;border:1px solid var(--line);margin-bottom:6px}
.ly .ic{width:20px;height:20px;border-radius:5px;background:var(--hl);display:grid;place-items:center;font-size:11px;font-weight:700}
.lyr-tools{display:flex;gap:8px;margin-top:12px}.lyr-tools .lg{width:30px;height:30px}
.whos{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
.who{border:1px solid var(--line);background:var(--panel);border-radius:16px;padding:22px;transition:border-color .15s,transform .15s}
.who:hover{border-color:var(--acc);transform:translateY(-2px)}
.who b{display:block;font-size:17px}.who span{display:block;font-size:14px;color:var(--muted);margin-top:8px;line-height:1.45}.who i{display:block;font-style:normal;font-size:13px;font-weight:600;color:var(--acc2);margin-top:14px}
.prices{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;align-items:stretch}
.pc{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:30px;display:flex;flex-direction:column;position:relative}
.pc.hot{border:1.5px solid var(--acc);box-shadow:0 0 0 6px var(--hl)}
.pc .badge{position:absolute;top:-12px;left:30px;font-size:12px;font-weight:700;background:var(--acc);color:#fff;padding:4px 10px;border-radius:99px}
.pk{font-size:14px;font-weight:600;color:var(--muted)}.pa{font-size:54px;font-weight:var(--hw);letter-spacing:-.04em;margin-top:8px}.pa small{font-size:16px;font-weight:500;color:var(--muted);letter-spacing:0}
.pc p{color:var(--muted);margin:10px 0 26px;line-height:1.5;flex:1}.pc a{justify-content:center}
.assure{text-align:center;color:var(--muted);margin-top:26px;font-size:15px}
.faqw{display:grid;grid-template-columns:1fr 1.4fr;gap:56px}
.faqw h2{font-size:clamp(30px,3.4vw,44px);letter-spacing:-.03em;font-weight:var(--hw);line-height:1.08}
details{border-bottom:1px solid var(--line);padding:18px 0}summary{cursor:pointer;font-weight:600;font-size:17px;list-style:none;display:flex;justify-content:space-between}
summary::-webkit-details-marker{display:none}summary::after{content:"+";color:var(--acc2);font-size:22px;line-height:1}details[open] summary::after{content:"\\2212"}
details p{color:var(--muted);margin-top:10px;line-height:1.6}
.cta{border-radius:28px;padding:80px 32px;text-align:center;position:relative;overflow:hidden;background:var(--ctabg);border:1px solid var(--line)}
.cta h2{font-size:clamp(34px,4.6vw,58px);letter-spacing:-.035em;font-weight:var(--hw);line-height:1.04}
.cta p{color:var(--muted);margin-top:14px;font-size:18px}.cta .ctas{display:flex;gap:12px;justify-content:center;margin-top:28px;flex-wrap:wrap}
footer{border-top:1px solid var(--line);padding-block:36px;font-size:14px;color:var(--muted)}
footer .w{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
@media (max-width:980px){.feat,.feat:nth-child(even),.faqw{grid-template-columns:1fr}.feat:nth-child(even) .ft{order:0}.whos{grid-template-columns:1fr 1fr}.prices{grid-template-columns:1fr}
 .app{grid-template-columns:1fr}.app-side{display:none}.app-grid{grid-template-columns:repeat(3,1fr)}nav .ln{display:none}}
@media (max-width:640px){.w{padding-inline:16px}section{padding-block:72px}.feat{padding:24px}.whos{grid-template-columns:1fr}.app-grid{grid-template-columns:repeat(2,1fr)}.layers{grid-template-columns:1fr}.hero{padding-top:56px}}
"""

def nav(): return f"""<nav><div class="w"><a class="logo" href="{link('')}"><span class="mk">S</span>Static Studio</a>
<a class="ln" href="#how">How it works</a><a class="ln" href="#who">Who it's for</a><a class="ln" href="{link('page-studio')}">Page Studio</a><a class="ln" href="#pricing">Pricing</a>
<span class="sp"></span><a class="b1" href="{link('start')}?kit=bundle">Get both, $99</a></div></nav>"""
def foot(): return f'<footer><div class="w"><span>Static Studio by CFive Consulting</span><span>Pay once · 7-day refund · kelsey@cfiveconsulting.com</span></div></footer>'
def features(): return "".join(f'<div class="feat"><div class="ft"><span class="num">0{i+1}</span><h3>{E(t)}</h3><p>{E(d)}</p></div><div>{m()}</div></div>' for i, (t, d, m) in enumerate(FEATURES))
def common_sections():
    return f"""<section id="how"><div class="w"><div class="sh"><span class="kick">How it works</span><h2>Research, brief, then 100 ads. In your own AI.</h2><p>Static Studio is a kit your AI follows. Nothing new to log into, nothing to pay monthly.</p></div>{features()}</div></section>
<section id="who" style="padding-top:20px"><div class="w"><div class="sh"><span class="kick">Who it's for</span><h2>Built for your kind of business.</h2></div><div class="whos">{who_html()}</div></div></section>
<section id="pricing"><div class="w"><div class="sh"><span class="kick">Pricing</span><h2>One payment. Yours to keep.</h2><p>No credits, no seats, no subscription.</p></div>{price_html()}</div></section>
<section style="padding-top:20px"><div class="w faqw"><div><h2>Questions, answered.</h2><p style="color:var(--muted);margin-top:14px">Anything else? kelsey@cfiveconsulting.com</p></div><div>{faq_html()}</div></div></section>
<section style="padding-top:0"><div class="w"><div class="cta"><h2>Your next 100 ads,<br>built from evidence.</h2><p>Pay once. Runs in your own AI. Edit everything.</p>
<div class="ctas"><a class="b1" href="{link('start')}">Get Static Studio, $69</a><a class="b2" href="#pricing">See pricing</a></div></div></div></section>"""

# ---------- V1 Midnight ----------
V1_CSS = """:root{--font:"Geist",system-ui,sans-serif;--bg:#07080B;--fg:#F5F6F8;--fg2:#C9CDD6;--muted:#9AA1AE;--line:rgba(255,255,255,.08);--line2:rgba(255,255,255,.14);
--navbg:rgba(7,8,11,.75);--acc:#2F6BFF;--acc2:#8FB0FF;--ok:#3DD68C;--btn:#fff;--btnfg:#07080B;--r:10px;--hw:600;--appbg:#0E1117;--appside:#0B0D12;--hl:rgba(47,107,255,.16);--panel:#0C0E13;--ctabg:#0C0E13;color-scheme:dark}
.hero{position:relative}
.hero::before{content:"";position:absolute;left:50%;top:420px;width:1400px;height:700px;transform:translateX(-50%);background:radial-gradient(ellipse at center,rgba(47,107,255,.45),rgba(110,60,255,.18) 40%,transparent 70%);filter:blur(20px);z-index:-1}
.feat{background:linear-gradient(180deg,#0E1117,#0A0C10)}
.feat::after{content:"";position:absolute;right:-200px;top:-200px;width:500px;height:500px;background:radial-gradient(circle,rgba(47,107,255,.22),transparent 65%)}
.cta{background:radial-gradient(ellipse at 50% 120%,rgba(47,107,255,.5),transparent 60%),#0C0E13}
.strip{display:flex;justify-content:center;align-items:center;gap:14px;flex-wrap:wrap;margin-top:64px;color:var(--muted);font-size:13px;letter-spacing:.12em;text-transform:uppercase}
"""
def v1():
    body = nav() + f"""<header class="hero"><div class="w">
<span class="badge0"><span class="lgs">{logo_row(AI[:4])}</span>Works in the AI you already use</span>
<h1>The complete system for researched ads.</h1>
<p class="sub">Static Studio learns from your best ads and your competitors, writes a messaging brief, then builds 100 static ads you can edit. One payment, no subscription.</p>
<div class="ctas"><a class="b1" href="{link('start')}">Get Static Studio, $69 &rarr;</a><a class="b2" href="#how">See how it works</a></div>
<div class="trust"><span>Pay once</span><span>7-day refund</span><span>Editable layers</span></div>
<div class="shot">{app_window()}</div>
<div class="strip">Works in {logo_row(AI)} &nbsp; Edits in {logo_row(DESIGN)}</div></div></header>""" + common_sections() + foot()
    return page("Static Studio: design A, Midnight", "family=Geist:wght@400;500;600;700", V1_CSS, body)

# ---------- V2 Daylight ----------
V2_CSS = """:root{--font:"Inter",system-ui,sans-serif;--bg:#FBFBFD;--fg:#0B0D12;--fg2:#3A4050;--muted:#5D6473;--line:#E7E8EE;--line2:#D9DBE3;
--navbg:rgba(251,251,253,.82);--acc:#3D5AFE;--acc2:#3D5AFE;--ok:#16A34A;--btn:#3D5AFE;--btnfg:#fff;--r:10px;--hw:700;--appbg:#fff;--appside:#F7F8FB;--hl:#EEF1FF;--panel:#fff;--ctabg:linear-gradient(180deg,#EEF1FF,#fff);color-scheme:light}
.hero{background:linear-gradient(180deg,#F4F5FB 0%,#E3E6FF 55%,#C9CEFF 100%);padding-bottom:0}
.hero h1{letter-spacing:-.04em}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:0;border:1px solid var(--line);border-radius:12px;margin-bottom:14px;background:#fff}
.stats div{padding:14px 16px;border-left:1px solid var(--line)}.stats div:first-child{border-left:0}
.stats small{font-size:12px;color:var(--muted)}.stats b{display:block;font-size:20px;margin-top:4px}.stats em{font-style:normal;font-size:11px;font-weight:600;color:var(--ok);background:#DCFCE7;padding:1px 6px;border-radius:6px;margin-left:6px}
.shot{padding-bottom:0;margin-bottom:-120px}
section#how{padding-top:200px}
.feat{background:#fff;box-shadow:0 1px 0 var(--line)}
.logos2{display:flex;justify-content:center;gap:12px;flex-wrap:wrap;margin-top:26px}
.logos2 .lg{width:40px;height:40px}
"""
def v2():
    stats = '<div class="stats"><div><small>Messages found in your ads</small><b>4<em>proven</em></b></div><div><small>Competitor ads studied</small><b>112</b></div><div><small>Ads built this run</small><b>100</b></div></div>'
    win = app_window("fitness", "Forge Coaching").replace('<div class="app-tabs">', stats + '<div class="app-tabs">', 1)
    body = nav() + f"""<header class="hero"><div class="w">
<h1>Make ads from <span style="color:var(--acc)">evidence</span>, not guesswork.</h1>
<p class="sub">Static Studio reads your best ads and your competitors, tells you what to say, then builds 100 editable ads in the AI you already use.</p>
<div class="ctas"><a class="b1" href="{link('start')}">Get Static Studio, $69</a><a class="b2" href="#how" style="background:#fff">See how it works</a></div>
<div class="trust"><span>One payment, no subscription</span><span>7-day refund</span></div>
<div class="logos2">{logo_row(AI)}<span style="width:1px;background:var(--line2);margin:0 6px"></span>{logo_row(DESIGN)}</div>
<div class="shot">{win}</div></div></header>""" + common_sections() + foot()
    return page("Static Studio: design B, Daylight", "family=Inter:wght@400;500;600;700;800", V2_CSS, body)

# ---------- V3 Prompt ----------
EX = {
 "fitness": ("Online coach", "Make 100 ads for my online coaching business.\n\nWebsite: forgecoaching.example\nCompetitors: 5 coaches I compete with\nStyle I love: premium sleep, wearables, skincare\nGoal: more applications for 1:1 coaching\nUse my best past ads and stay inside Meta's health rules."),
 "ecommerce": ("Candle brand", "Make 100 ads for my homewares store.\n\nWebsite: emberandoak.example\nCompetitors: 5 candle and home brands\nStyle I love: premium skincare, boutique hotels\nGoal: sell the winter bundle\nUse our reviews, best sellers and live offers."),
 "saas": ("SaaS app", "Build 100 ads for our invoicing app.\n\nWebsite: ledgerly.example\nCompetitors: 5 invoicing tools\nStyle I love: design-led productivity apps\nGoal: more free trials\nUse our real features and our competitors' gaps."),
 "builders": ("Builder", "Make 100 ads for my building company.\n\nWebsite: ridgelinebuilders.example\nCompetitors: 5 local builders\nStyle I love: architects and premium kitchens\nGoal: more quote requests\nUse my job photos and Google reviews."),
 "agencies": ("Agency client", "Make 100 ads for our new candle client.\n\nClient site: emberandoak.example\nCompetitors: 5 home fragrance brands\nStyle they love: boutique hotels, premium skincare\nGoal: launch their winter range\nUse their past ads and hand over editable files."),
}
V3_CSS = """:root{--font:"Plus Jakarta Sans",system-ui,sans-serif;--bg:#0A0612;--fg:#F7F5FB;--fg2:#D4CFE0;--muted:#A79FB8;--line:rgba(255,255,255,.08);--line2:rgba(255,255,255,.16);
--navbg:rgba(10,6,18,.8);--acc:#4F7BFF;--acc2:#9DB6FF;--ok:#3DD68C;--btn:#4F7BFF;--btnfg:#fff;--r:999px;--hw:800;--appbg:#130E1F;--appside:#0F0A19;--hl:rgba(79,123,255,.18);--panel:#120D1C;--ctabg:#120D1C;color-scheme:dark}
.hero{background:radial-gradient(ellipse at 50% 0%,rgba(79,123,255,.35),transparent 55%)}
.hero h1{font-style:italic;letter-spacing:-.045em;max-width:16ch}
.proof{display:flex;justify-content:center;gap:28px;flex-wrap:wrap;margin-bottom:8px;font-size:14px;color:var(--muted)}
.proof b{color:var(--fg);display:block;font-size:16px}
.prompt{max-width:880px;margin:34px auto 0;background:rgba(255,255,255,.04);border:1px solid var(--line2);border-radius:22px;padding:16px;text-align:left}
.chips{display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-size:14px;color:var(--muted)}
.chips button{font:inherit;font-size:14px;color:var(--fg2);background:transparent;border:1px solid var(--line2);border-radius:99px;padding:6px 14px;cursor:pointer}
.chips button.on{border-color:var(--acc);color:#fff;background:var(--hl)}
.box{margin-top:12px;border:1.5px solid var(--acc);border-radius:14px;padding:16px 18px;min-height:170px;white-space:pre-line;font-size:15px;line-height:1.6;color:var(--fg2)}
.prow{display:flex;gap:8px;align-items:center;margin-top:12px;flex-wrap:wrap}
.prow .tg{font-size:13px;border:1px solid var(--line2);border-radius:99px;padding:6px 12px;color:var(--fg2);display:inline-flex;gap:6px;align-items:center}
.prow .tg img{width:16px;height:16px}
.prow .b1{margin-left:auto}
.out{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-top:40px}
.ticker{overflow:hidden;margin-top:70px;mask-image:linear-gradient(90deg,transparent,#000 10%,#000 90%,transparent)}
.ticker .row{display:flex;gap:14px;width:max-content;animation:tk 60s linear infinite}
.ticker .ad{width:170px}
@keyframes tk{to{transform:translateX(-50%)}}
@media (prefers-reduced-motion:reduce){.ticker .row{animation:none}}
.feat{background:linear-gradient(135deg,#140E22,#0E0A17)}
.cta{background:radial-gradient(ellipse at 50% 0%,rgba(79,123,255,.4),transparent 60%),#120D1C}
@media (max-width:980px){.out{grid-template-columns:repeat(3,1fr)}}
"""
def v3():
    ON = ' class="on"'
    chips = "".join(f'<button type="button" data-k="{k}"{ON if i == 0 else ""}>{E(v[0])}</button>' for i, (k, v) in enumerate(EX.items()))
    panels = "".join(f'<div class="out" data-o="{k}"{"" if i == 0 else " hidden"}>{"".join(TILES[k])}</div>' for i, k in enumerate(EX))
    tick = "".join(ALL) * 2
    first = next(iter(EX))
    import json; data = json.dumps({k: v[1] for k, v in EX.items()})
    body = nav() + f"""<header class="hero"><div class="w">
<div class="proof"><div><b>$69 once</b>no subscription</div><div><b>100 ads</b>per run</div><div><b>7-day</b>refund</div><div><b>Read-only</b>on your ad account</div></div>
<h1>Get researched, editable ads.</h1>
<p class="sub">Built from your best ads and your competitors. Static Studio runs in your own AI and tells you what's working before it makes a single ad.</p>
<div class="prompt"><div class="chips">Try an example {chips}</div>
<div class="box" id="box">{E(EX[first][1])}</div>
<div class="prow"><span class="tg"><img src="{asset('logos/claude.svg')}" alt="">Your AI</span><span class="tg"><img src="{asset('logos/canva.svg')}" alt="">Design tool</span><span class="tg">4:5 + 9:16</span><span class="tg">100 ads</span><a class="b1" href="{link('start')}">Start for $69 &rarr;</a></div></div>
{panels}
<div class="trust"><span>No subscription</span><span>Editable in Paper, Canva or Figma</span><span>Your files stay on your computer</span></div>
</div><div class="ticker"><div class="row">{tick}</div></div></header>""" + common_sections() + foot() + f"""
<script>var EX={data};document.querySelectorAll('[data-k]').forEach(function(b){{b.onclick=function(){{
document.querySelectorAll('[data-k]').forEach(function(x){{x.classList.toggle('on',x===b)}});document.getElementById('box').textContent=EX[b.dataset.k];
document.querySelectorAll('[data-o]').forEach(function(o){{o.hidden=o.dataset.o!==b.dataset.k}});}}}});</script>"""
    return page("Static Studio: design C, Prompt", "family=Plus+Jakarta+Sans:ital,wght@0,400;0,600;0,700;0,800;1,800", V3_CSS, body)

for name, fn in [("v1.html", v1), ("v2.html", v2), ("v3.html", v3)]:
    (OUT / name).write_text(fn())
print("built v1 v2 v3 ->", OUT)
