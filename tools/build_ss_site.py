#!/usr/bin/env python3
"""Static Studio site, design A (Midnight). Builds every page from the content below.

  python3 tools/build_ss_site.py                 -> static-studio/ (site paths)
  python3 tools/build_ss_site.py --preview DIR   -> DIR (relative links, for a private preview)

Pages: index (main), agencies, saas, fitness, ecommerce, builders, website-studio,
page-studio (redirect), start (onboarding), thanks (after Stripe).
Industry content and demo ad tiles come from tools/build_static_studio.py (NICHES)."""
import html, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREVIEW = "--preview" in sys.argv
OUT = Path(sys.argv[sys.argv.index("--preview") + 1]) if PREVIEW else ROOT / "static-studio"
OUT.mkdir(parents=True, exist_ok=True)
E = html.escape

src = (ROOT / "tools" / "build_static_studio.py").read_text()
ns = {"__file__": str(ROOT / "tools" / "build_static_studio.py")}
_argv = sys.argv; sys.argv = ["x"]
exec(src[:src.index("# ---------- shared parts")], ns)
sys.argv = _argv
NICHES = ns["NICHES"]

def link(p): return ((p or "index") + ".html") if PREVIEW else "/static-studio/" + p
def asset(p): return p if PREVIEW else "/static-studio/" + p
def img(p): return "img/" + p if PREVIEW else "/img/" + p

PRICE = {"static": 69, "pages": 69, "bundle": 99}
REFUND_DAYS = 7
AI = ["claude.svg", "chatgpt.svg", "cursor.svg", "gemini.svg", "copilot.svg"]
DESIGN = ["paper.png", "canva.svg", "figma.svg"]
WEB = ["shopify.svg", "webflow.svg", "framer.svg"]
def logo_row(files): return "".join(f'<span class="lg"><img src="{asset("logos/" + f)}" alt=""></span>' for f in files)

# Launch ads used for the live layers demo (the 4:5 HTML source of each ad, with data-layer names).
LAYER_ADS = {k: [f"{k}-07-4x5", f"{k}-05-4x5", f"{k}-09-4x5"] for k in NICHES}

# Image suggestions shown in onboarding, per industry.
IMAGE_GUIDE = {
 "builders": [("Completed projects", "Finished homes, extensions and renovations, inside and out. Your best 10 to 20."),
              ("Before and after", "Pairs taken from the same spot and angle, so the change is obvious."),
              ("Work in progress", "Framing, foundations and fit-out. Shows the quality nobody sees later."),
              ("You and your team", "On site, in uniform, with the van or signage if you have them."),
              ("Details and finishes", "Close-ups of joinery, tiling, cladding and kitchens."),
              ("Reviews", "Screenshots of Google or Facebook reviews you're happy to quote.")],
 "ecommerce": [("Products on a plain background", "Every hero product, front-on, with plenty of space around it."),
               ("Products in use", "Lifestyle photos of the product in a real home, hand or setting."),
               ("Close-ups", "Texture, materials, labels and the details that justify the price."),
               ("Packaging and bundles", "Unboxing, gift sets and bundles you sell."),
               ("Customer photos", "Photos customers have shared, with their permission."),
               ("Reviews", "Screenshots of your best reviews.")],
 "saas": [("Product screens", "The 5 to 10 screens that show what your product does best."),
          ("Mobile app screens", "If you have an app, its main screens."),
          ("Results inside the product", "Dashboards or reports that show the outcome, with real data hidden."),
          ("Your team", "Founders and the team, for trust and founder-led ads."),
          ("Customer logos", "Only customers who've agreed to be shown."),
          ("Reviews", "Screenshots from G2, Capterra, app stores or emails.")],
 "fitness": [("You coaching", "Training clients, filming content, at the gym or at home."),
             ("Training photos", "Workouts, equipment and the places your clients train."),
             ("Your app or program", "Screens from your app, plans or check-in forms."),
             ("Food and nutrition", "Meals from your plans, if nutrition is part of your offer."),
             ("Client wins", "Only with written permission. Before and after photos stay out of paid ads unless Meta's rules allow them."),
             ("Reviews", "Screenshots of messages and reviews you're allowed to share.")],
 "agencies": [("Your client work", "Ads and campaigns you've made that clients have agreed to show."),
              ("Results", "Screenshots of results, with client names hidden unless you have permission."),
              ("You and your team", "Headshots and the team at work."),
              ("Client logos", "Only clients who've agreed to be shown."),
              ("Reviews", "Testimonials and review screenshots."),
              ("Each client's brand files", "For client campaigns, add their photos in their own run.")],
 "other": [("Your products or services", "Clear photos of what you sell."),
           ("Your work in action", "Photos of the product being used or the service being done."),
           ("You and your team", "People buy from people."),
           ("Before and after", "If what you do changes something visibly."),
           ("Details", "Close-ups that show quality."),
           ("Reviews", "Screenshots of reviews you're happy to quote.")],
}

COUNTRIES = [("GB", "United Kingdom", "GBP", "British English"), ("US", "United States", "USD", "American English"),
             ("AU", "Australia", "AUD", "Australian English"), ("NZ", "New Zealand", "NZD", "New Zealand English"),
             ("CA", "Canada", "CAD", "Canadian English"), ("IE", "Ireland", "EUR", "Irish English"),
             ("ZA", "South Africa", "ZAR", "South African English"), ("SG", "Singapore", "SGD", "British English"),
             ("OTHER", "Somewhere else", "", "")]

# ---------- demo ad tiles ----------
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

# ---------- product mocks ----------
SIDE = [("Brand", "done"), ("Insights", "done"), ("Research", "done"), ("Key messaging", "done"), ("Plan", "done"), ("Build", "now")]
def app_window(key="ecommerce"):
    n = NICHES[key]
    side = "".join(f'<div class="si {s}"><span class="dot"></span>{x}</div>' for x, s in SIDE)
    tiles = "".join(n["ads"] + n["ads"][:4])
    return f"""<div class="app"><div class="app-side"><div class="app-brand"><svg class="sslogo" style="height:16px" viewBox="-2 -10 305 72" role="img" aria-label="Static Studio"><text x="0" y="48" style="font-family:'Geist',system-ui,sans-serif;font-weight:700;font-size:52px;letter-spacing:-0.035em;fill:currentColor">statıc studıo</text><rect x="96.27" y="6.94" width="9.5" height="9.5" rx="0.8" fill="#8b7cff"/><rect x="255.21" y="6.94" width="9.5" height="9.5" rx="0.8" fill="#8b7cff"/></svg></div>
<div class="app-sec">{n['demo']}</div>{side}<div class="app-sec" style="margin-top:18px">Tools</div>
<div class="si"><img src="{asset('logos/claude.svg')}" alt="">Your AI</div><div class="si"><img src="{asset('logos/canva.svg')}" alt="">Design tool</div></div>
<div class="app-main"><div class="app-top"><div><b>100 ads</b><span>Built from your approved key messaging brief</span></div><div class="app-btn">Edit in your design tool</div></div>
<div class="app-tabs"><span class="on">All 100</span><span>Proven messages</span><span>Supported</span><span>New tests</span><span class="r">4:5 · 9:16</span></div>
<div class="app-grid">{tiles}</div></div></div>"""

def insights_mock():
    rows = [("The candle guests ask about", 88, "proven"), ("Natural wax, clean burn", 71, "proven"), ("Hand-poured in small batches", 52, "supported"), ("3 for 2 weekend", 38, "sale")]
    r = "".join(f'<div class="ir"><div class="it">{E(m)}<span class="pill {t}">{"sale period" if t == "sale" else t}</span></div><div class="bar"><i style="width:{w}%"></i></div></div>' for m, w, t in rows)
    return f'<div class="mock"><div class="mock-h"><b>Your best messages</b><span>From your last 90 days of ads · example</span></div>{r}</div>'

def research_mock():
    comps = [("Competitor", "5 brands you compete with", "Formats, offers and angles"), ("Inspiration", "5 brands you love", "Layouts, tone and style")]
    r = "".join(f'<div class="rr"><span class="av"></span><div><b>{a}</b><span>{b} · {c}</span></div></div>' for a, b, c in comps)
    return f'<div class="mock"><div class="mock-h"><b>Research</b><span>10 brands from the Meta Ad Library</span></div>{r}<div class="rr note2">Gap found: nobody in your category runs comparison ads.</div></div>'

def brief_mock():
    return """<div class="mock doc"><div class="mock-h"><b>Key messaging brief</b><span>Ember &amp; Oak · ready for your approval</span></div>
<div class="dl"><small>Message 1 · proven</small><p>The candle guests ask about.</p><em>Proof: strongest message in your own ads</em></div>
<div class="approve"><span>Approve key messaging brief</span><span class="ghost">Request changes</span></div></div>"""

FEATURES = [
 ("Learns from your own ads", "Finds the messages already working in your ad account. Read-only, with sale periods kept separate.", insights_mock),
 ("Studies 10 brands", "5 of your competitors and 5 brands you love, for inspiration. Straight from the Meta Ad Library.", research_mock),
 ("Key messaging brief", "Ranked messages, each with its proof. Approve the key messaging brief before a single ad is made.", brief_mock),
]
def how_section(sub="Static Studio is a kit your AI follows. Nothing new to log into, nothing to pay monthly."):
    cards = "".join(f'<div class="hw"><span class="num">0{i+1}</span><h3>{E(t)}</h3><p>{E(d)}</p><div class="hwm">{m()}</div></div>' for i, (t, d, m) in enumerate(FEATURES))
    return f"""<section id="how"><div class="w"><div class="sh"><span class="kick">How it works</span><h2>Research, key messaging, then 100 ads. In your own AI.</h2><p>{E(sub)}</p></div>
<div class="hws">{cards}</div></div></section>"""

def layers_section(key="ecommerce", title="Every layer editable.", sub="Every ad arrives in Paper, Canva or Figma with the headline, button, logo and image each on their own layer. Click a layer to see it."):
    ads = LAYER_ADS[key]
    tabs = "".join(f'<button type="button" data-ad="{a}"{" class=on" if i == 0 else ""}>Ad {i+1}</button>' for i, a in enumerate(ads))
    return f"""<section id="layers"><div class="w"><div class="sh"><span class="kick">04 · Every layer editable</span><h2>{E(title)}</h2><p>{E(sub)}</p></div>
<div class="lyr" data-base="{asset('launch-ads/' + key + '/')}" data-first="{ads[0]}">
 <div class="lyr-panel"><div class="lp-top"><span>Layers</span><span class="lp-tabs">{tabs}</span></div><div class="lp-tree" id="lptree"></div>
  <div class="lp-foot">Opens in {logo_row(DESIGN)}</div></div>
 <div class="lyr-stage"><div class="lyr-frame"><iframe title="Example ad with editable layers" loading="lazy" scrolling="no"></iframe></div>
  <div class="lyr-key"><span><i class="solid"></i>The ad</span><span><i class="dash"></i>Each editable element</span></div></div>
</div></div></section>"""

LAYERS_JS = r"""
(function(){var box=document.querySelector('.lyr');if(!box)return;var fr=box.querySelector('iframe'),wrap=box.querySelector('.lyr-frame'),tree=box.querySelector('#lptree');
var NAMES={frame:'Ad',headline:'Headline',subhead:'Subhead',cta:'Button',url:'Web address',logo:'Logo',eyebrow:'Eyebrow',photo:'Image',image:'Image',badge:'Badge'};
function nice(n){return NAMES[n]||n.replace(/[-_]/g,' ').replace(/^./,function(c){return c.toUpperCase()})}
function kind(el){if(el.tagName==='IMG'||/photo|image|img|logo-/.test(el.dataset.layer))return 'img';var t=el.children.length===0&&el.textContent.trim();return t?'txt':'box'}
var ICON={txt:'<svg viewBox="0 0 16 16"><path d="M3 3.5h10M8 3.5v9" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round"/></svg>',
box:'<svg viewBox="0 0 16 16"><rect x="2.5" y="2.5" width="11" height="11" rx="2" stroke="currentColor" stroke-width="1.4" fill="none"/></svg>',
img:'<svg viewBox="0 0 16 16"><rect x="2" y="3" width="12" height="10" rx="1.5" stroke="currentColor" stroke-width="1.3" fill="none"/><path d="M3.5 11.5l3-3 2 2 2-2 2 2" stroke="currentColor" stroke-width="1.3" fill="none"/></svg>',
frame:'<svg viewBox="0 0 16 16"><path d="M5 1.5v13M11 1.5v13M1.5 5h13M1.5 11h13" stroke="currentColor" stroke-width="1.3"/></svg>'};
function fit(){var s=wrap.clientWidth/1080;fr.style.transform='scale('+s+')';wrap.style.height=(1350*s)+'px'}
window.addEventListener('resize',fit);
function load(id){fr.src=box.dataset.base+id+'.html';box.querySelectorAll('[data-ad]').forEach(function(b){b.classList.toggle('on',b.dataset.ad===id)})}
box.querySelectorAll('[data-ad]').forEach(function(b){b.onclick=function(){load(b.dataset.ad)}});
fr.addEventListener('load',function(){fit();var d;try{d=fr.contentDocument}catch(e){return}if(!d)return;
var st=d.createElement('style');st.textContent='#ad{outline:6px solid #8B7CFF;outline-offset:-6px}#ad [data-layer]{outline:4px dashed rgba(139,124,255,.95);outline-offset:8px;cursor:pointer;transition:outline-color .15s}#ad [data-layer].on{outline:5px solid #fff;outline-offset:8px}#ad [data-layer].hv{outline-color:#fff}';d.head.appendChild(st);
var root=d.getElementById('ad'),els=[].slice.call(d.querySelectorAll('#ad [data-layer]'));
function depth(el){var n=0,p=el.parentElement;while(p&&p!==root){if(p.dataset&&p.dataset.layer)n++;p=p.parentElement}return n}
var rows='<div class="lr fr" data-i="-1"><span class="car">&#9662;</span>'+ICON.frame+'<b>Ad · 4:5</b></div>';
els.forEach(function(el,i){var k=kind(el),txt=k==='txt'?el.textContent.trim():'';rows+='<div class="lr" data-i="'+i+'" style="padding-left:'+(30+depth(el)*16)+'px">'+ICON[k]+'<b>'+nice(el.dataset.layer)+'</b>'+(txt?'<i>'+txt.replace(/</g,'&lt;').slice(0,34)+'</i>':'')+'</div>'});
tree.innerHTML=rows;
function sel(i){els.forEach(function(e,j){e.classList.toggle('on',j===i)});tree.querySelectorAll('.lr').forEach(function(r){r.classList.toggle('on',+r.dataset.i===i)})}
tree.querySelectorAll('.lr').forEach(function(r){var i=+r.dataset.i;r.onclick=function(){sel(i)};r.onmouseenter=function(){if(els[i])els[i].classList.add('hv')};r.onmouseleave=function(){if(els[i])els[i].classList.remove('hv')}});
els.forEach(function(el,i){el.addEventListener('click',function(ev){ev.stopPropagation();sel(i)})});
var h=els.findIndex(function(e){return e.dataset.layer==='headline'});sel(h<0?0:h)});
load(box.dataset.first);
})();
"""

# ---------- Website Studio ----------
def site_mock(title, sub, accent="#1F2A33", fg="#F3F1EC", btn="Get a quote"):
    return f"""<div class="sitem"><div class="sm-bar"><i></i><i></i><i></i><span>yourbrand.com/offer · draft</span></div>
<div class="sm-hero" style="background:{accent};color:{fg}"><small>Landing page</small><b>{title}</b><p>{sub}</p><span style="background:{fg};color:{accent}">{btn}</span></div>
<div class="sm-row">{''.join('<i></i>' for _ in range(3))}</div><div class="sm-lines"><i style="width:90%"></i><i style="width:76%"></i><i style="width:60%"></i></div></div>"""

ROUTES = [("Shopify with a page builder", "Replo, Instant or PageFly", "Your AI creates the page in your page builder as an unpublished draft, using the builder's own blocks so you can edit it there."),
          ("Shopify theme", "No page builder needed", "Your AI works on an unpublished copy of your theme, never the live one, and gives you a preview link."),
          ("Framer or Webflow", "Their official connections", "The page is added to your project as an unpublished page, built with Framer or Webflow's own elements."),
          ("Any other website", "WordPress, Wix, Squarespace and more", "You get the finished page as files, plus each section ready to paste into a custom HTML block.")]

def website_section(compact=True):
    routes = "".join(f'<div class="rt"><b>{E(a)}</b><small>{E(b)}</small><p>{E(c)}</p></div>' for a, b, c in ROUTES)
    more = f'<div class="ctas" style="justify-content:flex-start;margin-top:26px"><a class="b1" href="{link("website-studio")}">See Website Studio &rarr;</a></div>' if compact else ""
    return f"""<section id="website"><div class="w"><div class="ws">
<div class="ws-copy"><span class="kick">Website Studio</span><h2>One campaign. Ads and website pages with the same key messaging.</h2>
<p>Website Studio uses the same research and key messaging brief to build the page your ads send people to. Build fast, test faster, and keep every promise consistent from the ad to the checkout.</p>
<ul class="ticks"><li>Studies 10 websites: 5 competitors and 5 brands you love</li><li>A section-by-section page plan you approve</li><li>Built and checked on mobile</li><li>Sent to your site as a draft. Nothing goes live until you publish it.</li></ul>{more}</div>
<div class="ws-vis"><div class="pair"><div class="pa1">{NICHES['builders']['ads'][0]}<span>Ad</span></div><div class="pa2">{site_mock('Built properly the first time', 'New homes and renovations, sketch to handover.')}<span>Landing page</span></div></div>
<div class="same">Same key message, from ad to page</div></div></div>
<div class="routes"><div class="rh"><b>How pages get to your site</b><span>Always as a draft you check first</span></div>{routes}</div>
</div></section>"""

# ---------- pricing, FAQ, CTA ----------
def price_html(q=""):
    return f"""<div class="prices">
<div class="pc"><span class="pk">Static Studio</span><div class="pa">${PRICE['static']}<small> one-time</small></div><p>100 researched ads at a time, editable in your design tool.</p><a class="b2" href="{link('start')}?kit=static{q}">Get Static Studio</a></div>
<div class="pc hot"><span class="badge">Save ${PRICE['static'] + PRICE['pages'] - PRICE['bundle']}</span><span class="pk">Static Studio + Website Studio</span><div class="pa">${PRICE['bundle']}<small> one-time</small></div><p>Ads and the website pages they send people to, from one key messaging brief.</p><a class="b1" href="{link('start')}?kit=bundle{q}">Get both</a></div>
<div class="pc"><span class="pk">Website Studio</span><div class="pa">${PRICE['pages']}<small> one-time</small></div><p>Website pages built by your AI and sent to your site as drafts.</p><a class="b2" href="{link('start')}?kit=pages{q}">Get Website Studio</a></div></div>
<p class="assure">One-time payment &nbsp;·&nbsp; {REFUND_DAYS}-day refund &nbsp;·&nbsp; Runs in your own AI &nbsp;·&nbsp; Your files stay yours</p>"""

FAQ = [("Is it really a one-time payment?", f"Yes. ${PRICE['static']} for one kit or ${PRICE['bundle']} for both. No subscription, no credits, no seats. Ask for a refund within {REFUND_DAYS} days if it isn't right for you."),
       ("Which AI do I need?", "A paid plan for one of the AI apps shown, on a computer. You keep using the plan you already pay for, and setup checks everything for you."),
       ("How do the ads get into my design tool?", "You connect your design tool to your AI once, in your AI's settings (Paper, Canva and Figma each have an official connection). Your AI then builds each ad straight into your account, layer by layer."),
       ("Will it use the right spelling and currency for my country?", "Yes. You choose your country during setup. Ads and pages use your local spelling, currency and wording, and research starts with competitors in your market."),
       ("What if I don't have many photos?", "Upload what you have. Your AI can also look for free stock photos whose licence allows use in ads (Pexels, or public domain images), and create images if you approve the cost. It records the licence for every photo and never uses competitors' images. Always check a photo suits your ad before you publish it."),
       ("Will it copy my competitors?", "No. Research shapes formats and angles only. Your ads use your own brand, products and approved claims."),
       ("Does it change my ad account?", "Never. It only reads past ads and results to find what works.")]
def faq_html(extra=()): return "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in list(extra) + FAQ)

WHO = [("E-commerce brands", "Never run out of ads to test.", "ecommerce"), ("Marketing agencies", "100 ads per client, no extra designer.", "agencies"),
       ("SaaS", "Ads that make your software make sense.", "saas"), ("Fitness coaches", "Ads that don't look like every other coach's.", "fitness"),
       ("Builders and trades", "Professional ads from your job photos.", "builders")]
def who_html(): return "".join(f'<a class="who" href="{link(k)}"><b>{E(n)}</b><span>{E(d)}</span><i>See examples &rarr;</i></a>' for n, d, k in WHO)

def cta(q=""):
    return f"""<section style="padding-top:0"><div class="w"><div class="cta"><h2>Your next 100 ads,<br>built from evidence.</h2><p>One-time payment. Runs in your own AI. Edit everything.</p>
<div class="ctas"><a class="b1" href="{link('start')}?kit=bundle{q}">Get both, ${PRICE['bundle']}</a><a class="b2" href="{link('start')}?kit=static{q}">Static Studio only, ${PRICE['static']}</a></div></div></div></section>"""

# ---------- page shell ----------
BASE = """
*{box-sizing:border-box;margin:0;padding:0}html{scroll-behavior:smooth}[hidden]{display:none!important}
:root{--font:"Geist",system-ui,sans-serif;--bg:#07080B;--fg:#F5F6F8;--fg2:#C9CDD6;--muted:#9AA1AE;--line:rgba(255,255,255,.08);--line2:rgba(255,255,255,.14);
--navbg:rgba(7,8,11,.75);--acc:#2F6BFF;--acc2:#8FB0FF;--vio:#8B7CFF;--ok:#3DD68C;--btn:#fff;--btnfg:#07080B;--r:10px;--hw:600;--appbg:#0E1117;--appside:#0B0D12;--hl:rgba(47,107,255,.16);--panel:#0C0E13;color-scheme:dark}
body{font-family:var(--font);background:var(--bg);color:var(--fg);-webkit-font-smoothing:antialiased;font-size:16px}
img{display:block;max-width:100%}a{color:inherit;text-decoration:none}
.w{max-width:1200px;margin:0 auto;padding-inline:32px}
nav{position:sticky;top:env(safe-area-inset-top,0px);z-index:30;background:var(--navbg);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
nav .w{display:flex;align-items:center;gap:28px;height:68px}
.logo{display:flex;align-items:center;gap:10px;font-weight:700;font-size:18px;letter-spacing:-.01em}
.sslogo{height:30px;width:auto;display:block}.logo .mk{width:28px;height:28px;border-radius:8px;background:var(--acc);display:grid;place-items:center;color:#fff;font-size:15px;font-weight:800}
nav .ln{font-size:15px;color:var(--muted)}nav .ln:hover,nav .ln.on{color:var(--fg)}
nav .sp{margin-left:auto}
.b1{display:inline-flex;align-items:center;gap:8px;background:var(--btn);color:var(--btnfg);font-weight:600;font-size:15px;padding:12px 20px;border-radius:var(--r);border:0;cursor:pointer;font-family:inherit;min-height:44px}
.b2{display:inline-flex;align-items:center;gap:8px;background:transparent;color:var(--fg);font-weight:600;font-size:15px;padding:12px 20px;border-radius:var(--r);border:1px solid var(--line2);min-height:44px;cursor:pointer;font-family:inherit}
.hero{text-align:center;padding-top:88px;position:relative}
.hero::before{content:"";position:absolute;left:50%;top:420px;width:1400px;max-width:100vw;height:700px;transform:translateX(-50%);background:radial-gradient(ellipse at center,rgba(47,107,255,.45),rgba(110,60,255,.18) 40%,transparent 70%);filter:blur(20px);z-index:-1}
.badge0{display:inline-flex;align-items:center;gap:10px;border:1px solid var(--line2);border-radius:99px;padding:6px 14px 6px 6px;font-size:14px;color:var(--muted)}
.badge0 .lg{width:24px;height:24px;margin-left:-6px;border:2px solid var(--bg)}.badge0 .lg:first-child{margin-left:0}.badge0 .lgs{display:flex}
.lg{width:36px;height:36px;border-radius:10px;background:#fff;display:inline-grid;place-items:center;box-shadow:0 4px 12px -6px rgba(0,0,0,.4)}
.lg img{width:62%;height:62%;object-fit:contain}
.hero h1{font-size:clamp(40px,6vw,76px);line-height:1.02;letter-spacing:-.035em;font-weight:var(--hw);margin:22px auto 0;max-width:16ch;text-wrap:balance}
.hero p.sub{font-size:19px;line-height:1.55;color:var(--muted);max-width:640px;margin:20px auto 0}
.ctas{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:30px}
.trust{display:flex;gap:10px 26px;justify-content:center;flex-wrap:wrap;margin-top:22px;font-size:14px;color:var(--muted)}
.trust span::before{content:"\\2713";margin-right:8px;color:var(--ok);font-weight:700}
.shot{margin:64px auto 0;max-width:1180px}
.app{display:grid;grid-template-columns:220px 1fr;background:var(--appbg);border:1px solid var(--line2);border-radius:18px;overflow:hidden;text-align:left;box-shadow:0 50px 100px -40px rgba(0,0,0,.6)}
.app-side{border-right:1px solid var(--line);padding:16px 12px;font-size:13px;background:var(--appside)}
.app-brand{display:flex;align-items:center;gap:8px;font-weight:700;padding:4px 8px 14px}.app-brand .mk{width:20px;height:20px;border-radius:6px;background:var(--acc)}
.app-sec{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);padding:6px 8px}
.si{display:flex;align-items:center;gap:10px;padding:8px;border-radius:8px;color:var(--fg2)}.si img{width:16px;height:16px}
.si .dot{width:8px;height:8px;border-radius:50%;background:var(--ok)}.si.now{background:var(--hl);color:var(--fg)}.si.now .dot{background:var(--acc);box-shadow:0 0 0 4px rgba(59,130,246,.25)}
.app-main{padding:18px 20px;min-width:0}.app-top{display:flex;justify-content:space-between;align-items:center;gap:12px}
.app-top b{display:block;font-size:17px}.app-top span{font-size:13px;color:var(--muted)}
.app-btn{font-size:13px;font-weight:600;padding:9px 14px;border-radius:8px;background:var(--btn);color:var(--btnfg);white-space:nowrap}
.app-tabs{display:flex;gap:6px;margin:14px 0;font-size:13px;color:var(--muted);flex-wrap:wrap}
.app-tabs span{padding:6px 12px;border-radius:8px;border:1px solid var(--line)}.app-tabs .on{background:var(--hl);color:var(--fg)}.app-tabs .r{margin-left:auto;border:0}
.app-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;max-height:470px;overflow:hidden;mask-image:linear-gradient(180deg,#000 75%,transparent)}
.strip{display:flex;justify-content:center;align-items:center;gap:12px;flex-wrap:wrap;margin-top:56px;color:var(--muted);font-size:13px;letter-spacing:.12em;text-transform:uppercase}
.strip .sep{width:18px}
section{padding-block:100px}
.sh{text-align:center;max-width:780px;margin:0 auto 48px}
.kick{display:inline-block;font-size:13px;font-weight:600;color:var(--acc2);border:1px solid var(--line2);border-radius:99px;padding:5px 12px}
.sh h2,.ws h2{font-size:clamp(30px,4vw,50px);line-height:1.06;letter-spacing:-.03em;font-weight:var(--hw);margin-top:16px;text-wrap:balance}
.sh p{font-size:18px;color:var(--muted);margin-top:14px;line-height:1.55}
.hws{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.hw{background:linear-gradient(180deg,#0E1117,#0A0C10);border:1px solid var(--line);border-radius:20px;padding:26px;display:flex;flex-direction:column}
.hw .num{font-size:13px;font-weight:600;color:var(--acc2)}.hw h3{font-size:22px;letter-spacing:-.02em;font-weight:600;margin-top:8px}
.hw p{font-size:15px;color:var(--muted);margin-top:8px;line-height:1.55}.hwm{margin-top:20px}.hwm .mock{width:100%}
.mock{background:var(--appbg);border:1px solid var(--line2);border-radius:14px;padding:16px;text-align:left;font-size:13px}
.mock-h{margin-bottom:12px}.mock-h b{display:block;font-size:14px}.mock-h span{font-size:12px;color:var(--muted)}
.ir{margin-top:11px}.it{display:flex;justify-content:space-between;gap:10px;font-size:12.5px}
.pill{font-size:10.5px;font-weight:600;padding:2px 8px;border-radius:99px;white-space:nowrap}
.pill.proven{background:rgba(30,127,79,.16);color:var(--ok)}.pill.supported{background:rgba(59,130,246,.16);color:var(--acc2)}.pill.sale{background:rgba(234,179,8,.18);color:#D9A400}
.bar{height:7px;border-radius:9px;background:var(--line);margin-top:6px}.bar i{display:block;height:100%;border-radius:9px;background:var(--acc)}
.rr{display:flex;gap:12px;align-items:center;padding:10px 0;border-top:1px solid var(--line);font-size:13px}.rr:first-of-type{border-top:0}
.rr b{display:block}.rr span{color:var(--muted);font-size:12px}.rr .av{width:30px;height:30px;border-radius:9px;background:var(--hl);flex:none}
.rr.note2{border-radius:10px;background:var(--hl);border:0;padding:11px;margin-top:6px;color:var(--fg)}
.doc .dl{border-top:1px solid var(--line);padding:9px 0}.doc .dl small{font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.doc .dl p{margin-top:3px;font-weight:600}.doc .dl em{display:block;font-style:normal;font-size:11.5px;color:var(--ok);margin-top:3px}
.approve{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}.approve span{font-size:12px;font-weight:600;padding:8px 11px;border-radius:8px;background:var(--btn);color:var(--btnfg)}.approve .ghost{background:transparent;color:var(--fg);border:1px solid var(--line2)}
/* layers demo, styled after a design tool's layers panel */
.lyr{display:grid;grid-template-columns:300px 1fr;border:1px solid var(--line2);border-radius:20px;overflow:hidden;background:#101114}
.lyr-panel{background:#17181C;border-right:1px solid var(--line);display:flex;flex-direction:column;font-size:13px}
.lp-top{display:flex;justify-content:space-between;align-items:center;padding:14px 14px 10px;font-weight:600;font-size:12.5px;color:var(--fg2)}
.lp-tabs{display:flex;gap:4px}.lp-tabs button{font:inherit;font-size:11.5px;font-weight:500;color:var(--muted);background:transparent;border:1px solid transparent;border-radius:6px;padding:3px 8px;cursor:pointer}
.lp-tabs button.on{background:rgba(255,255,255,.07);border-color:var(--line2);color:var(--fg)}
.lp-tree{padding:4px 8px 12px;flex:1;min-height:300px}
.lr{display:flex;align-items:center;gap:8px;height:30px;border-radius:6px;padding-right:8px;color:var(--fg2);cursor:pointer;white-space:nowrap;overflow:hidden}
.lr svg{width:15px;height:15px;flex:none;color:var(--muted)}.lr b{font-weight:500}.lr i{font-style:normal;color:var(--muted);overflow:hidden;text-overflow:ellipsis;font-size:12px}
.lr:hover{background:rgba(255,255,255,.05)}.lr.on{background:rgba(139,124,255,.22);color:#fff}.lr.on svg{color:#C9C1FF}
.lr.fr{padding-left:8px;color:var(--fg)}.lr .car{font-size:10px;color:var(--muted);width:10px}
.lp-foot{border-top:1px solid var(--line);padding:12px 14px;display:flex;align-items:center;gap:8px;color:var(--muted);font-size:12.5px}.lp-foot .lg{width:26px;height:26px;border-radius:7px}
.lyr-stage{padding:36px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;background:radial-gradient(circle at 50% 40%,rgba(139,124,255,.12),transparent 60%),repeating-conic-gradient(#121318 0 25%,#0F1014 0 50%) 0 0/24px 24px}
.lyr-frame{width:min(420px,100%);position:relative;overflow:hidden;border-radius:4px;box-shadow:0 40px 80px -30px rgba(0,0,0,.8)}
.lyr-frame iframe{width:1080px;height:1350px;border:0;transform-origin:0 0;position:absolute;left:0;top:0;background:#0B1220}
.lyr-key{display:flex;gap:20px;font-size:13px;color:var(--muted)}.lyr-key i{display:inline-block;width:22px;height:12px;margin-right:8px;vertical-align:-1px;border-radius:2px}
.lyr-key .solid{border:2px solid var(--vio)}.lyr-key .dash{border:2px dashed var(--vio)}
/* website studio */
.ws{display:grid;grid-template-columns:1fr 1.05fr;gap:56px;align-items:center;padding:48px;border-radius:24px;border:1px solid var(--line);background:radial-gradient(ellipse at 90% 0%,rgba(139,124,255,.18),transparent 55%),linear-gradient(180deg,#0E1117,#0A0C10)}
.ws-copy p{font-size:17px;color:var(--muted);margin-top:14px;line-height:1.6}
.ticks{list-style:none;margin-top:20px;display:grid;gap:10px}.ticks li{padding-left:28px;position:relative;color:var(--fg2);line-height:1.5}.ticks li::before{content:"\\2713";position:absolute;left:0;color:var(--ok);font-weight:700}
.pair{display:grid;grid-template-columns:.7fr 1fr;gap:16px;align-items:end}.pair span{display:block;font-size:12px;color:var(--muted);margin-top:8px;text-align:center}
.same{margin-top:16px;text-align:center;font-size:13px;color:var(--acc2);border:1px dashed rgba(143,176,255,.4);border-radius:99px;padding:7px 12px}
.sitem{background:#fff;border-radius:12px;overflow:hidden;color:#111;box-shadow:0 30px 60px -30px rgba(0,0,0,.7)}
.sm-bar{display:flex;gap:5px;align-items:center;padding:8px 10px;background:#ECEEF2;font-size:10px;color:#666}.sm-bar i{width:7px;height:7px;border-radius:50%;background:#C9CDD6}.sm-bar span{margin-left:6px}
.sm-hero{padding:20px 18px}.sm-hero small{font-size:9px;letter-spacing:.1em;text-transform:uppercase;opacity:.7}.sm-hero b{display:block;font:500 22px/1.05 Fraunces,Georgia,serif;margin-top:8px}
.sm-hero p{font-size:11.5px;opacity:.85;margin-top:6px}.sm-hero span{display:inline-block;margin-top:10px;font-size:11px;font-weight:700;padding:6px 12px;border-radius:99px}
.sm-row{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:14px 18px 8px}.sm-row i{height:40px;border-radius:6px;background:#EEF0F4}
.sm-lines{padding:4px 18px 16px;display:grid;gap:6px}.sm-lines i{height:7px;border-radius:9px;background:#EEF0F4}
.routes{margin-top:18px;display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.routes .rh{grid-column:1/-1;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:22px}.routes .rh span{color:var(--muted);font-size:14px}
.rt{border:1px solid var(--line);background:var(--panel);border-radius:16px;padding:18px}.rt b{display:block;font-size:15px}.rt small{display:block;color:var(--acc2);font-size:12.5px;margin-top:4px}.rt p{color:var(--muted);font-size:13.5px;line-height:1.5;margin-top:10px}
.connect{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.cn{border:1px solid var(--line);background:var(--panel);border-radius:18px;padding:24px}.cn .n{font-size:13px;color:var(--acc2);font-weight:600}.cn h3{font-size:20px;margin-top:8px;letter-spacing:-.01em}.cn p{color:var(--muted);margin-top:8px;line-height:1.55;font-size:15px}.cn .lgs{display:flex;gap:6px;margin-top:16px}.cn .lg{width:30px;height:30px}
.pains{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.pain{border:1px solid var(--line);border-radius:18px;padding:24px;background:var(--panel)}.pain h3{font-size:19px}.pain p{color:var(--muted);margin-top:8px;line-height:1.55}
.whos{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
.who{border:1px solid var(--line);background:var(--panel);border-radius:16px;padding:22px;transition:border-color .15s,transform .15s}.who:hover{border-color:var(--acc);transform:translateY(-2px)}
.who b{display:block;font-size:17px}.who span{display:block;font-size:14px;color:var(--muted);margin-top:8px;line-height:1.45}.who i{display:block;font-style:normal;font-size:13px;font-weight:600;color:var(--acc2);margin-top:14px}
.prices{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;align-items:stretch}
.pc{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:30px;display:flex;flex-direction:column;position:relative}
.pc.hot{border:1.5px solid var(--acc);box-shadow:0 0 0 6px var(--hl)}
.pc .badge{position:absolute;top:-12px;left:30px;font-size:12px;font-weight:700;background:var(--acc);color:#fff;padding:4px 10px;border-radius:99px}
.pk{font-size:14px;font-weight:600;color:var(--muted)}.pa{font-size:54px;font-weight:var(--hw);letter-spacing:-.04em;margin-top:8px}.pa small{font-size:16px;font-weight:500;color:var(--muted);letter-spacing:0}
.pc p{color:var(--muted);margin:10px 0 26px;line-height:1.5;flex:1}.pc a{justify-content:center}
.assure{text-align:center;color:var(--muted);margin-top:26px;font-size:15px}
.faqw{display:grid;grid-template-columns:1fr 1.4fr;gap:56px}.faqw h2{font-size:clamp(30px,3.4vw,44px);letter-spacing:-.03em;font-weight:var(--hw);line-height:1.08}
details{border-bottom:1px solid var(--line);padding:18px 0}summary{cursor:pointer;font-weight:600;font-size:17px;list-style:none;display:flex;justify-content:space-between;gap:16px}
summary::-webkit-details-marker{display:none}summary::after{content:"+";color:var(--acc2);font-size:22px;line-height:1}details[open] summary::after{content:"\\2212"}
details p{color:var(--muted);margin-top:10px;line-height:1.6}
.cta{border-radius:28px;padding:80px 32px;text-align:center;border:1px solid var(--line);background:radial-gradient(ellipse at 50% 120%,rgba(47,107,255,.5),transparent 60%),#0C0E13}
.cta h2{font-size:clamp(34px,4.6vw,58px);letter-spacing:-.035em;font-weight:var(--hw);line-height:1.04}.cta p{color:var(--muted);margin-top:14px;font-size:18px}
.exgrid{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
footer{border-top:1px solid var(--line);padding-block:36px;font-size:14px;color:var(--muted)}
footer .w{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}footer .fl{display:flex;gap:16px;flex-wrap:wrap}footer a:hover{color:var(--fg)}
@media (max-width:980px){.hws,.connect,.pains{grid-template-columns:1fr}.ws,.faqw,.lyr{grid-template-columns:1fr}.whos{grid-template-columns:1fr 1fr}.prices{grid-template-columns:1fr}.routes{grid-template-columns:1fr 1fr}
 .app{grid-template-columns:1fr}.app-side{display:none}.app-grid{grid-template-columns:repeat(3,1fr)}nav .ln{display:none}.lyr-panel{border-right:0;border-top:1px solid var(--line);order:2}.lp-tree{min-height:0}.exgrid{grid-template-columns:repeat(3,1fr)}}
@media (max-width:640px){.w{padding-inline:16px}section{padding-block:68px}.ws{padding:24px}.whos,.routes{grid-template-columns:1fr}.app-grid{grid-template-columns:repeat(2,1fr)}.hero{padding-top:56px}.lyr-stage{padding:18px}.exgrid{grid-template-columns:repeat(2,1fr)}nav .b1{padding:10px 14px;font-size:14px}.pair{grid-template-columns:1fr 1fr}}
"""

def page(title, desc, body, extra_css="", scripts=""):
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta name="robots" content="noindex, nofollow">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="/img/og.png">
<link rel="icon" type="image/png" sizes="32x32" href="{asset('icon-32.png')}"><link rel="apple-touch-icon" href="{asset('icon-180.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,500&family=Instrument+Sans:wght@400;600;700&display=swap">
<style>{BASE}{TILE_CSS}{extra_css}</style></head><body>{body}{scripts}</body></html>"""
    assert "—" not in doc and "–" not in doc, title
    return doc

def nav(home=True):
    h = "" if home else link("")
    return f"""<nav><div class="w"><a class="logo" href="{link('')}"><svg class="sslogo" viewBox="-2 -10 305 72" role="img" aria-label="Static Studio"><text x="0" y="48" style="font-family:'Geist',system-ui,sans-serif;font-weight:700;font-size:52px;letter-spacing:-0.035em;fill:currentColor">statıc studıo</text><rect x="96.27" y="6.94" width="9.5" height="9.5" rx="0.8" fill="#8b7cff"/><rect x="255.21" y="6.94" width="9.5" height="9.5" rx="0.8" fill="#8b7cff"/></svg></a>
<a class="ln" href="{h}#how">How it works</a><a class="ln" href="{link('website-studio')}">Website Studio</a><a class="ln" href="{h}#pricing">Pricing</a><a class="ln" href="{h}#faq">FAQ</a>
<span class="sp"></span><a class="b1" href="{link('start')}?kit=bundle">Get both, ${PRICE['bundle']}</a></div></nav>"""

def foot():
    nl = "".join(f'<a href="{link(k)}">{E(v["short"])}</a>' for k, v in NICHES.items())
    return f'<footer><div class="w"><span>Static Studio and Website Studio by CFive Consulting · One-time payment · {REFUND_DAYS}-day refund</span><span class="fl">{nl}<a href="{link("website-studio")}">Website Studio</a><a href="{link("install")}">Install guide</a><a href="{link("terms")}">Terms</a></span></div></footer>'

def connect_section():
    return f"""<section id="connect" style="padding-top:0"><div class="w"><div class="sh"><span class="kick">From your AI to your design tool</span><h2>Download once. Connect once. Then just ask.</h2>
<p>Static Studio runs on your computer, inside the AI you already use. Your AI builds the ads straight into your design tool, so you're editing them there in minutes.</p></div>
<div class="connect">
<div class="cn"><span class="n">1</span><h3>Add the kit to your AI</h3><p>Download your kit after checkout and add it to your AI app. The setup guide shows the exact clicks for your app.</p><div class="lgs">{logo_row(AI)}</div></div>
<div class="cn"><span class="n">2</span><h3>Connect your design tool</h3><p>Turn on Paper, Canva or Figma in your AI's connections and sign in. Setup checks it's working before you start.</p><div class="lgs">{logo_row(DESIGN)}</div></div>
<div class="cn"><span class="n">3</span><h3>Ask for your ads</h3><p>Type <b>set up static studio</b>. Your AI reads your setup file, runs the research and builds your ads in your design tool.</p><div class="lgs">{logo_row(WEB)}</div></div>
</div></div></section>"""

# ---------- main page ----------
def main_page():
    body = nav() + f"""<header class="hero"><div class="w">
<span class="badge0"><span class="lgs">{logo_row(AI[:4])}</span>Works in the AI you already use</span>
<h1>The complete system for researched ads and websites.</h1>
<p class="sub">Static Studio learns from your best ads and your competitors, writes a key messaging brief, then builds 100 static ads you can edit. Website Studio turns the same messaging into website pages. One-time payment, no subscription.</p>
<div class="ctas"><a class="b1" href="{link('start')}?kit=bundle">Get both, ${PRICE['bundle']} &rarr;</a><a class="b2" href="#how">See how it works</a></div>
<div class="trust"><span>One-time payment</span><span>{REFUND_DAYS}-day refund</span><span>Every layer editable</span></div>
<div class="shot">{app_window()}</div>
<div class="strip">Works in {logo_row(AI)}<span class="sep"></span>Edit in {logo_row(DESIGN)}<span class="sep"></span>Publish to {logo_row(WEB)}</div></div></header>
{how_section()}
{layers_section()}
{website_section()}
{connect_section()}
<section id="who" style="padding-top:0"><div class="w"><div class="sh"><span class="kick">Who it's for</span><h2>Built for your kind of business.</h2></div><div class="whos">{who_html()}</div></div></section>
<section id="pricing"><div class="w"><div class="sh"><span class="kick">Pricing</span><h2>One-time payment. Yours to keep.</h2><p>No credits, no seats, no subscription.</p></div>{price_html()}</div></section>
<section id="faq" style="padding-top:20px"><div class="w faqw"><div><h2>Questions, answered.</h2><p style="color:var(--muted);margin-top:14px">Anything else? kelsey@cfiveconsulting.com</p></div><div>{faq_html()}</div></div></section>
{cta()}""" + foot()
    return page("Static Studio: researched ads and websites, built by your own AI",
                "Static Studio learns from your best ads and your competitors, writes a key messaging brief, then builds 100 editable static ads. Website Studio builds the pages. One-time payment.",
                body, scripts=f"<script>{LAYERS_JS}</script>")

# ---------- industry pages (personalised, no "who it's for") ----------
PROMPT_DEMO = {"agencies": "agencies", "saas": "saas", "fitness": "fitness", "ecommerce": "ecommerce", "builders": "builders"}
def niche_page(key):
    n = NICHES[key]
    pains = "".join(f'<div class="pain"><h3>{E(a)}</h3><p>{b}</p></div>' for a, b in n["pains"])
    bullets = "".join(f"<li>{E(b)}</li>" for b in n["bullets"])
    q = f"&niche={key}"
    body = nav(False) + f"""<header class="hero"><div class="w">
<span class="badge0"><span class="lgs">{logo_row(AI[:4])}</span>Static Studio for {E(n['name'].lower())}</span>
<h1>{n['h1'].replace('<em>', '').replace('</em>', '')}</h1>
<p class="sub">{E(n['lede'])}</p>
<div class="ctas"><a class="b1" href="{link('start')}?kit=bundle{q}">Get both, ${PRICE['bundle']} &rarr;</a><a class="b2" href="{link('start')}?kit=static{q}">Static Studio, ${PRICE['static']}</a></div>
<div class="trust"><span>One-time payment</span><span>{REFUND_DAYS}-day refund</span><span>Every layer editable</span></div>
<div class="shot">{app_window(key)}</div>
<div class="strip">Works in {logo_row(AI)}<span class="sep"></span>Edit in {logo_row(DESIGN)}</div></div></header>
<section><div class="w"><div class="sh"><span class="kick">Sound familiar?</span><h2>Ads are hard when you're busy running the business.</h2></div><div class="pains">{pains}</div>
<ul class="ticks" style="max-width:720px;margin:40px auto 0">{bullets}</ul></div></section>
{how_section("Your AI does the research, writes the key messaging brief and builds the ads on your computer.")}
{layers_section(key)}
<section style="padding-top:0"><div class="w"><div class="sh"><span class="kick">Examples</span><h2>Ads like these, built from your own brand.</h2></div><div class="exgrid">{"".join(n['ads'])}</div></div></section>
{website_section()}
{connect_section()}
<section id="pricing"><div class="w"><div class="sh"><span class="kick">Pricing</span><h2>One-time payment. Yours to keep.</h2></div>{price_html(q)}</div></section>
<section id="faq" style="padding-top:20px"><div class="w faqw"><div><h2>Questions, answered.</h2></div><div>{faq_html(n['faqs'])}</div></div></section>
{cta(q)}""" + foot()
    return page(n["title"].replace("Static Studio for", "Static Studio:"), n["lede"], body, scripts=f"<script>{LAYERS_JS}</script>")

# ---------- Website Studio page ----------
PAGE_TYPES = [("Landing pages for ads", "One offer, one goal, matched to the ad that sent people there."),
              ("Product pages", "For a hero product or bundle, with reviews, comparisons and objections answered."),
              ("Lead and quote pages", "For services and trades: what you do, proof, and a short form."),
              ("Offer and sale pages", "For a launch, a sale or a seasonal push."),
              ("Home and service pages", "A refresh of the pages people see first, in your key messaging.")]
def website_page():
    steps = [("Research", "Studies 10 websites: 5 competitors and 5 brands you love. Section order, offers, proof and calls to action."),
             ("Page plan", "A section-by-section plan with real copy from your brand and key messaging brief. You approve it first."),
             ("Build and check", "Responsive sections in your fonts and colours, checked on a phone for readable text and tappable buttons."),
             ("Sent as a draft", "To your page builder, theme, Framer, Webflow or as files. Nothing goes live until you publish it.")]
    st = "".join(f'<div class="hw"><span class="num">0{i+1}</span><h3>{E(a)}</h3><p>{E(b)}</p></div>' for i, (a, b) in enumerate(steps))
    types = "".join(f'<div class="rt"><b>{E(a)}</b><p>{E(b)}</p></div>' for a, b in PAGE_TYPES)
    routes = "".join(f'<div class="rt"><b>{E(a)}</b><small>{E(b)}</small><p>{E(c)}</p></div>' for a, b, c in ROUTES)
    faqs = [("Will it change my live website?", "No. Every page arrives as a draft or an unpublished copy. You check it on your own site and press publish yourself."),
            ("Do I need a page builder?", "No. Shopify stores can use Replo, Instant or PageFly if they have one, or an unpublished copy of the theme. Framer and Webflow sites connect directly, and any other site gets the page as files."),
            ("Does it match my ads?", "Yes. Website Studio uses the same research and key messaging brief as Static Studio, so the page keeps the promise the ad made."),
            ("Can it write in my local spelling and currency?", "Yes. You pick your country during setup and every page uses it.")]
    body = nav(False) + f"""<header class="hero"><div class="w">
<span class="badge0"><span class="lgs">{logo_row(WEB)}</span>Website Studio · ${PRICE['pages']} one-time</span>
<h1>Website pages built from the same key messaging as your ads.</h1>
<p class="sub">Website Studio researches 10 websites, plans every section from your key messaging brief, then builds a fast, mobile-first page and sends it to your site as a draft for you to check.</p>
<div class="ctas"><a class="b1" href="{link('start')}?kit=bundle">Get both, ${PRICE['bundle']} &rarr;</a><a class="b2" href="{link('start')}?kit=pages">Website Studio only, ${PRICE['pages']}</a></div>
<div class="trust"><span>One-time payment</span><span>Drafts only, you publish</span><span>Edit in your own builder</span></div>
<div class="shot" style="max-width:900px"><div class="pair">{''.join(['<div class="pa1">' + NICHES['ecommerce']['ads'][0] + '<span>Your ad</span></div>', '<div class="pa2">' + site_mock('Make the lounge your favourite room', 'Candles, throws and lamps made to be lived with.', '#3E4A3D', '#F5EFE6', 'Shop the range') + '<span>The page it sends people to</span></div>'])}</div></div>
</div></header>
<section id="how"><div class="w"><div class="sh"><span class="kick">How it works</span><h2>From research to a draft page in four steps.</h2><p>Build fast, test faster. One campaign with the same message from the ad to the page.</p></div><div class="hws" style="grid-template-columns:repeat(4,1fr)">{st}</div></div></section>
<section style="padding-top:0"><div class="w"><div class="sh"><span class="kick">Sent to your site as a draft</span><h2>Your page arrives where your website already lives.</h2>
<p>You connect your website platform to your AI once. Your AI then builds the page there, section by section, using your platform's own blocks so you can edit it like any other page.</p></div>
<div class="routes" style="margin-top:0">{routes}</div></div></section>
<section style="padding-top:0"><div class="w"><div class="sh"><span class="kick">What it builds</span><h2>The pages that do the selling.</h2></div><div class="routes" style="grid-template-columns:repeat(5,1fr);margin-top:0">{types}</div></div></section>
<section id="pricing"><div class="w"><div class="sh"><span class="kick">Pricing</span><h2>One-time payment. Yours to keep.</h2></div>{price_html()}</div></section>
<section id="faq" style="padding-top:20px"><div class="w faqw"><div><h2>Questions, answered.</h2></div><div>{"".join(f"<details><summary>{E(a)}</summary><p>{E(b)}</p></details>" for a, b in faqs)}</div></div></section>
{cta()}""" + foot()
    css = "@media (max-width:980px){.hws[style]{grid-template-columns:1fr!important}.routes[style]{grid-template-columns:1fr 1fr!important}}@media (max-width:640px){.routes[style]{grid-template-columns:1fr!important}}"
    return page("Website Studio: website pages built by your own AI", "Website Studio researches 10 websites, plans each section from your key messaging brief and sends the page to your site as a draft. One-time payment.", body, css)

# ---------- onboarding ----------
OB_CSS = """
.ob{max-width:760px;margin:0 auto;padding:56px 32px 80px}
.ob .eb{font-size:13px;font-weight:600;color:var(--acc2)}
.progress{display:flex;gap:6px;margin:16px 0 34px}.progress i{flex:1;height:4px;border-radius:9px;background:var(--line2)}.progress i.on{background:var(--acc)}
.panel{display:none}.panel.on{display:block}
.panel h2{font-size:clamp(26px,3.4vw,36px);letter-spacing:-.025em;font-weight:600;line-height:1.12}
.panel>p{color:var(--muted);margin-top:10px;line-height:1.55;font-size:16px}
.fields{display:grid;gap:18px;margin-top:26px}
.fields label,.fl{display:grid;gap:8px;font-weight:600;font-size:15px}.fields small,.fl small{font-weight:400;color:var(--muted);font-size:13.5px;line-height:1.45}
input,select,textarea{font:inherit;font-size:16px;color:var(--fg);background:#0E1117;border:1px solid var(--line2);border-radius:10px;padding:12px 14px;width:100%;min-height:46px}
textarea{min-height:90px;resize:vertical}input:focus,select:focus,textarea:focus{outline:2px solid var(--acc);outline-offset:1px}
.choice{display:flex;flex-wrap:wrap;gap:10px}.choice label{display:flex;align-items:center;gap:10px;border:1px solid var(--line2);border-radius:10px;padding:10px 14px;font-weight:500;cursor:pointer;background:#0E1117}
.choice label:has(input:checked){border-color:var(--acc);background:var(--hl)}.choice input{width:auto;min-height:0}.choice img{width:18px;height:18px;background:#fff;border-radius:4px;padding:2px}
.kits label{flex:1 1 200px;display:grid;gap:2px;grid-template-columns:auto 1fr;align-items:start}.kits label input{grid-row:span 3;margin-top:4px}.kits span{color:var(--muted);font-size:13.5px}.kits .pr{color:var(--fg)}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.drop{border:1.5px dashed var(--line2);border-radius:14px;padding:20px;display:grid;gap:6px;text-align:center;cursor:pointer;background:#0B0D12;transition:border-color .15s}
.drop:hover,.drop.over{border-color:var(--vio)}.drop b{font-size:15px}.drop span{color:var(--muted);font-size:13.5px;font-weight:400}.drop input{display:none}
.found{border-radius:12px;padding:12px 14px;font-size:14px;line-height:1.5;background:rgba(61,214,140,.1);color:#B6F2D3;border:1px solid rgba(61,214,140,.3)}.found.warn{background:rgba(234,179,8,.1);color:#F5DC8B;border-color:rgba(234,179,8,.3)}
.swatches{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.sw{display:flex;align-items:center;gap:8px;border:1px solid var(--line2);border-radius:10px;padding:6px;background:#0E1117}
.sw input[type=color]{width:34px;height:34px;min-height:0;padding:0;border:0;border-radius:7px;background:none;cursor:pointer;flex:none}.sw input[type=text]{border:0;padding:4px;min-height:0;font-size:14px;background:transparent}
.logo-prev{display:flex;align-items:center;gap:12px}.logo-prev img{max-height:56px;max-width:160px;background:#fff;border-radius:8px;padding:6px}
.guide{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:22px}.gi{border:1px solid var(--line);border-radius:14px;padding:14px;background:#0B0D12;display:grid;gap:4px;align-content:start}
.gi b{font-size:14.5px}.gi p{color:var(--muted);font-size:13px;line-height:1.45}.gi .drop{padding:10px;margin-top:6px}.gi .drop b{font-size:13px}
.thumbs{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.thumbs span{position:relative}.thumbs img{width:44px;height:44px;object-fit:cover;border-radius:6px}
.thumbs button{position:absolute;top:-6px;right:-6px;width:18px;height:18px;border-radius:50%;border:0;background:#fff;color:#000;font-size:11px;line-height:18px;cursor:pointer;padding:0}
.check{display:flex!important;grid-template-columns:none!important;gap:12px!important;align-items:flex-start;font-weight:500!important}.check input{width:auto;min-height:0;margin-top:4px}
.brandrow{display:grid;grid-template-columns:1fr 1fr;gap:10px}.sub2{font-size:14px;font-weight:600;color:var(--fg2);margin-top:10px}
.summary{display:grid;grid-template-columns:150px 1fr;gap:10px 18px;margin-top:24px;font-size:15px}.summary dt{color:var(--muted)}.summary .chips{display:flex;flex-wrap:wrap;gap:6px}.summary .chips span{border:1px solid var(--line2);border-radius:99px;padding:2px 10px;font-size:13px}
.note2{margin-top:18px;border-radius:12px;padding:14px;background:var(--hl);color:var(--fg2);font-size:14px;line-height:1.5}
.err{color:#FF8A8A;min-height:22px;margin-top:18px}.obnav{display:flex;justify-content:space-between;gap:12px;margin-top:8px}
.locnote{font-size:13.5px;color:var(--acc2);font-weight:500}
@media (max-width:640px){.ob{padding:36px 16px 64px}.row2,.brandrow,.guide{grid-template-columns:1fr}.swatches{grid-template-columns:1fr 1fr}.summary{grid-template-columns:1fr}.summary dt{margin-top:6px}}
"""

def radio_logos(name, items, extra=()):
    label = {"claude": "Claude", "chatgpt": "ChatGPT", "cursor": "Cursor", "gemini": "Gemini", "copilot": "Copilot", "paper": "Paper", "canva": "Canva", "figma": "Figma",
             "shopify": "Shopify", "webflow": "Webflow", "framer": "Framer"}
    out = "".join(f'<label><input type="radio" name="{name}" value="{f.split(".")[0]}"><img src="{asset("logos/" + f)}" alt=""> {label[f.split(".")[0]]}</label>' for f in items)
    return out + "".join(f'<label><input type="radio" name="{name}" value="{v}"> {E(t)}</label>' for v, t in extra)

def start_page():
    niche_opts = "".join(f'<option value="{k}">{E(v["name"])}</option>' for k, v in NICHES.items()) + '<option value="other">Something else</option>'
    country_opts = "".join(f'<option value="{c}" data-cur="{cur}" data-lang="{lang}">{E(n)}</option>' for c, n, cur, lang in COUNTRIES)
    def brand_rows(prefix, label):
        return "".join(f'<div class="brandrow"><input name="{prefix}_name_{i}" placeholder="{label} {i}" aria-label="{label} {i} name"><input name="{prefix}_url_{i}" placeholder="Website (optional)" inputmode="url" aria-label="{label} {i} website"></div>' for i in range(1, 6))
    kits = (f'<label><input type="radio" name="kit" value="static" checked><b>Static Studio</b><span>100 researched, editable ads</span><span class="pr">${PRICE["static"]} one-time</span></label>'
            f'<label><input type="radio" name="kit" value="bundle"><b>Both kits</b><span>Ads and website pages</span><span class="pr">${PRICE["bundle"]} one-time</span></label>'
            f'<label><input type="radio" name="kit" value="pages"><b>Website Studio</b><span>Website pages, sent as drafts</span><span class="pr">${PRICE["pages"]} one-time</span></label>')
    swatches = "".join(f'<div class="sw"><input type="color" data-sw="{i}" value="#000000" aria-label="Colour {i}"><input type="text" name="colour_{i}" placeholder="#hex" maxlength="7" aria-label="Colour {i} hex"></div>' for i in range(1, 5))
    body = nav(False) + f"""<main class="ob">
<span class="eb">Get started</span>
<div class="progress" id="progress">{"<i></i>" * 8}</div>
<form id="ob" novalidate>

<div class="panel on" data-step="1">
 <h2>Choose your kit and tell us about your business</h2>
 <p>Your AI reads your website to learn your products, services and offers.</p>
 <div class="fields">
  <div><div class="fl">Which kit?</div><div class="choice kits">{kits}</div></div>
  <label>Business or brand name<input name="brand" required autocomplete="organization"></label>
  <label>Website<input name="website" required inputmode="url" placeholder="yourbrand.co.uk"></label>
  <label>Industry<select name="niche" required><option value="">Choose one</option>{niche_opts}</select></label>
 </div>
</div>

<div class="panel" data-step="2">
 <h2>Where are you based?</h2>
 <p>So every ad and page uses your local spelling, currency and wording, and research starts with competitors in your market.</p>
 <div class="fields">
  <p class="locnote" id="locnote" hidden></p>
  <div class="row2"><label>Country<select name="country" required><option value="">Choose one</option>{country_opts}</select></label>
  <label>Town, city or region <small>Optional. Useful if you serve a local area.</small><input name="region" placeholder="For example: Manchester"></label></div>
  <label data-other-country hidden>Which country?<input name="country_other"></label>
  <div class="row2"><label>Currency<input name="currency" placeholder="GBP" maxlength="3"></label>
  <label>Spelling<select name="spelling"><option value="">Choose one</option><option>British English</option><option>American English</option><option>Australian English</option><option>New Zealand English</option><option>Canadian English</option><option>Irish English</option><option>South African English</option></select></label></div>
  <div><div class="fl">Who do you sell to?</div><div class="choice"><label><input type="radio" name="reach" value="local"> A local area</label><label><input type="radio" name="reach" value="national"> The whole country</label><label><input type="radio" name="reach" value="international"> Several countries</label></div></div>
 </div>
</div>

<div class="panel" data-step="3">
 <h2>Your brand</h2>
 <p>Upload your brand guidelines and we'll fill in your colours and fonts for you. No guidelines? Add your logo and fill in what you know. Your AI fills any gaps from your website.</p>
 <div class="fields">
  <label class="drop" id="gdrop"><b>Upload brand guidelines</b><span>PDF, PNG or JPG. We'll read your colours and fonts from it.</span><input type="file" id="guidelines" accept=".pdf,image/*"></label>
  <div class="found" id="gfound" hidden></div>
  <div><div class="fl">Logo <small>SVG or PNG with a transparent background is best.</small></div>
  <div class="logo-prev"><label class="drop" style="flex:1"><b>Upload logo</b><span>We'll also pick up its colours.</span><input type="file" id="logo" accept="image/*,.svg"></label><img id="logoprev" alt="" hidden></div></div>
  <div><div class="fl">Brand colours <small>Main colour first.</small></div><div class="swatches">{swatches}</div></div>
  <div class="row2"><label>Headline font<input name="font_head" placeholder="For example: Montserrat"></label><label>Body font<input name="font_body" placeholder="For example: Inter"></label></div>
 </div>
</div>

<div class="panel" data-step="4">
 <h2>Your photos</h2>
 <p>Every static ad needs a strong image. Upload what you have under each heading. The more real photos you add, the better your ads look.</p>
 <div class="guide" id="guide"></div>
 <div class="fields">
  <div><div class="fl">If you need more images</div>
  <label class="check"><input type="checkbox" name="web_images" value="yes" checked><span>Find extra photos on the web for me. <small>Your AI looks on your own website first, then free photo libraries that allow use in ads. It never uses competitors' images.</small></span></label>
  <label class="check"><input type="checkbox" name="ai_images" value="yes"><span>Create AI images when nothing fits. <small>Optional, from an image service you connect. You see the cost and approve it first, every time.</small></span></label></div>
 </div>
</div>

<div class="panel" data-step="5">
 <h2>Your competitors and brands you love</h2>
 <p>Your AI studies 10 brands: 5 competitors that sell to the same customers, and 5 brands you love, for inspiration. Add at least 3 competitors. Not sure? Add who you can and your AI will suggest the rest, starting with businesses in your country.</p>
 <div class="fields"><div class="sub2">Competitors</div>{brand_rows("comp", "Competitor")}<div class="sub2">Brands you love</div>{brand_rows("style", "Brand")}</div>
</div>

<div class="panel" data-step="6">
 <h2>Your customers and your goal</h2>
 <p>A few lines is plenty. Your AI fills in the detail from your website.</p>
 <div class="fields">
  <label>Who is your ideal customer?<textarea name="audience" placeholder="For example: homeowners in their 40s planning a kitchen extension"></textarea></label>
  <label>What should the ads and pages do? <small>Your main product, offer or goal</small><textarea name="goal" placeholder="For example: more quote requests for extensions"></textarea></label>
  <div><div class="fl">Do you have a Meta ad account with past ads? <small>Your AI can read it to find what's already working. It never changes anything.</small></div>
  <div class="choice"><label><input type="radio" name="ad_account" value="yes"> Yes</label><label><input type="radio" name="ad_account" value="no"> No</label><label><input type="radio" name="ad_account" value="not-yet"> Not yet</label></div></div>
 </div>
</div>

<div class="panel" data-step="7">
 <h2>Your setup</h2>
 <p>So your kit gives you the right instructions from the start.</p>
 <div class="fields">
  <div><div class="fl">Which AI do you use?</div><div class="choice">{radio_logos("ai", AI, [("not-sure", "Not sure yet")])}</div></div>
  <div data-for="static"><div class="fl">Where do you want to edit your ads?</div><div class="choice">{radio_logos("design", DESIGN, [("files", "Just give me files")])}</div></div>
  <div data-for="pages"><div class="fl">Where does your website live?</div><div class="choice">{radio_logos("platform", WEB, [("wordpress", "WordPress"), ("other", "Somewhere else")])}</div></div>
  <label class="check"><input type="checkbox" name="ready" value="yes"><span>I have a paid plan for one of these AI apps, on a computer. <small>Not sure? Tick it anyway and setup will check for you.</small></span></label>
 </div>
</div>

<div class="panel" data-step="8">
 <h2>Check your details</h2>
 <p>Your answers and uploads go into your brand pack, so research starts straight away.</p>
 <dl class="summary" id="summary"></dl>
 <div class="fields"><label>Email for your download and receipt<input name="email" type="email" required autocomplete="email"></label>
  <label class="check" data-consent><input type="checkbox" name="agree_terms" value="yes"><span>I agree to the <a href="{link('terms')}" target="_blank" rel="noopener" style="text-decoration:underline">terms of sale and licence</a>.</span></label>
  <label class="check" data-consent><input type="checkbox" name="digital_consent" value="yes"><span>I want my download straight away. I understand that once I've downloaded it, I lose any 14-day cancellation right under consumer law where I live (for example in the UK or EU). <small>The 7-day refund in the terms still applies.</small></span></label></div>
 <div class="note2">One-time payment, no subscription. Your photos stay in this browser until you download your brand pack after checkout. If it isn't right for you, ask for a refund within {REFUND_DAYS} days.</div>
</div>

<p class="err" id="err" role="alert"></p>
<div class="obnav"><button type="button" class="b2" id="back">Back</button><button type="button" class="b1" id="next">Continue</button></div>
</form></main>"""
    scripts = f"""<script>window.SS_PRICES={{static:{PRICE['static']},pages:{PRICE['pages']},bundle:{PRICE['bundle']}}};window.SS_API="{'' if PREVIEW else '/api/static-studio/checkout'}";window.SS_GUIDE={json.dumps(IMAGE_GUIDE)};window.SS_TERMS="{TERMS_VERSION}";</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js" defer></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js" defer></script>
<script src="{asset('brandpack.js')}" defer></script>
<script src="{asset('onboarding.js')}" defer></script>"""
    return page("Get started | Static Studio", "Tell us about your brand, your location, your photos and your competitors. Your kit sets itself up from your answers.", body, OB_CSS, scripts)

def thanks_page():
    body = nav(False) + f"""<main class="ob">
<span class="eb">Payment received</span>
<h2 style="font-size:clamp(34px,4.6vw,52px);margin-top:12px;letter-spacing:-.03em">You're in. Let's get you set up.</h2>
<p style="color:var(--muted);margin-top:14px;font-size:17px">We've emailed your receipt. Your downloads are below.</p>
<div id="order" data-install="{link('install')}" data-start="{link('start')}" style="margin-top:28px"><p style="color:var(--muted)">Loading your order...</p></div>
<h3 style="font-size:24px;margin-top:44px">Next steps</h3>
<ol class="ticks" style="list-style:none">
<li><b>Download your kit and your brand pack</b> into one folder on your computer.</li>
<li><b>Follow the install guide</b> for your AI app. It takes about 5 minutes.</li>
<li><b>Type <code>set up static studio</code></b> in your AI. Everything is built in your own AI and your own design tool, using your own AI plan.</li>
</ol>
<p style="color:var(--muted);margin-top:28px">Changed your mind? Ask for a refund within {REFUND_DAYS} days at kelsey@cfiveconsulting.com.</p>
</main>"""
    scripts = f"""<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js" defer></script><script src="{asset('brandpack.js')}" defer></script><script src="{asset('thanks.js')}" defer></script>"""
    return page("You're in | Static Studio", "Your downloads and setup steps.", body, OB_CSS, scripts)

INSTALL_APPS = [
 ("claude", "Claude app", "Easiest. Mac or Windows, any paid Claude plan.", [
   "Open the Claude app. Go to <b>Settings</b>, then <b>Capabilities</b>, and turn on <b>Code execution and file creation</b>.",
   "Go to <b>Customize</b>, then <b>Plugins</b>, and upload <b>static-studio.zip</b>. Do the same with <b>website-studio.zip</b> if you bought it.",
   "Go to <b>Customize</b>, then <b>Connectors</b>, and add your design tool: <b>Canva</b> or <b>Figma</b> (for Paper, see the note below). Sign in when asked.",
   "Start a new chat, attach your <b>brand pack</b> zip and type <code>set up static studio</code>."]),
 ("claudecode", "Claude Code", "Best if you're comfortable with a terminal.", [
   "Unzip the kit and your brand pack into one folder, then open Claude Code in that folder.",
   "Type <code>/plugin marketplace add ./static-studio</code>, then <code>/plugin install static-studio@cfive</code>. For Website Studio: <code>/plugin marketplace add ./website-studio</code>, then <code>/plugin install website-studio@cfive-website</code>.",
   "Connect your design tool: type <code>/mcp</code> and follow the steps for Canva, Figma or Paper.",
   "Type <code>set up static studio</code>."]),
 ("codex", "ChatGPT Codex", "For ChatGPT plans. Uses Codex, not the normal chat.", [
   "Open Codex (in the ChatGPT desktop app, or the Codex app).",
   "Unzip the kit and copy the <b>static-studio</b> folder into the <b>.codex/plugins</b> folder in your home folder. Restart Codex, open <b>Plugins</b> and install Static Studio.",
   "Add your design tool under <b>Connectors</b> or <b>MCP servers</b> and sign in.",
   "Open the folder with your brand pack and type <code>set up static studio</code>."]),
 ("grok", "Grok Build", "xAI's agent. Reads the same kit format as Claude Code.", [
   "Install Grok Build from x.ai and sign in.",
   "Unzip the kit and copy the <b>static-studio</b> folder into the <b>.grok/skills</b> folder in your home folder. Do the same with <b>website-studio</b> if you bought it.",
   "Add your design tool with <code>grok mcp add</code> (Canva, Figma or Paper) and sign in.",
   "Open the folder with your brand pack in Grok Build and type <code>set up static studio</code>."]),
 ("copilot", "GitHub Copilot", "In VS Code, with a paid Copilot plan.", [
   "In VS Code settings, turn on <b>chat.plugins.enabled</b>.",
   "Unzip the kit and copy the <b>skills</b> folder into the <b>.copilot/skills</b> folder in your home folder.",
   "Add your design tool in the <b>MCP servers</b> view and sign in.",
   "Open the folder with your brand pack, open Copilot Chat in agent mode and type <code>set up static studio</code>."]),
 ("cursor", "Cursor", "If you already use Cursor.", [
   "Copy the <b>skills</b> folder from the kit into the <b>.cursor/skills</b> folder in your home folder.",
   "Add your design tool in <b>Settings</b>, then <b>MCP</b>.",
   "Open the folder with your brand pack and type <code>set up static studio</code>."]),
]
INSTALL_CSS = """
.ins{max-width:820px;margin:0 auto;padding:56px 32px 80px}.ins h1{font-size:clamp(34px,4.6vw,52px);letter-spacing:-.03em;font-weight:600;line-height:1.05}
.ins>p{color:var(--muted);margin-top:14px;font-size:17px;line-height:1.55}
.apps{display:flex;flex-wrap:wrap;gap:8px;margin-top:30px}.apps button{font:inherit;font-size:15px;font-weight:600;color:var(--fg2);background:#0E1117;border:1px solid var(--line2);border-radius:10px;padding:10px 16px;cursor:pointer}
.apps button.on{border-color:var(--acc);background:var(--hl);color:#fff}
.app-steps{margin-top:22px;border:1px solid var(--line);border-radius:20px;background:var(--panel);padding:28px}.app-steps .sub3{color:var(--muted);font-size:14.5px}
.app-steps ol{list-style:none;counter-reset:s;display:grid;gap:16px;margin-top:20px}.app-steps li{counter-increment:s;display:grid;grid-template-columns:38px 1fr;gap:14px;line-height:1.55;font-size:16px;color:var(--fg2)}
.app-steps li::before{content:counter(s);width:32px;height:32px;border-radius:50%;background:var(--hl);color:var(--acc2);display:grid;place-items:center;font-weight:700}
code{font-family:ui-monospace,Menlo,monospace;font-size:.92em;background:rgba(255,255,255,.08);border:1px solid var(--line2);border-radius:6px;padding:1px 6px;color:#fff}
.tips{display:grid;gap:12px;margin-top:30px}.tip{border:1px solid var(--line);border-radius:16px;padding:18px 20px}.tip b{display:block}.tip p{color:var(--muted);margin-top:6px;line-height:1.55;font-size:15px}
"""
def install_page():
    btns = "".join(f'<button type="button" data-app="{k}"{" class=on" if i == 0 else ""}>{E(n)}</button>' for i, (k, n, _, _) in enumerate(INSTALL_APPS))
    panes = "".join(f'<div class="app-steps" data-pane="{k}"{"" if i == 0 else " hidden"}><b style="font-size:20px">{E(n)}</b><p class="sub3">{E(sub)}</p><ol>{"".join(f"<li><span>{st}</span></li>" for st in steps)}</ol></div>' for i, (k, n, sub, steps) in enumerate(INSTALL_APPS))
    tips = [("Paper", "Install Paper Desktop and keep a file open while you build. Then add Paper's connection to your AI (Paper's help page has the one-line setup for each AI app)."),
            ("Canva", "Editable copies use Canva's Magic Layers, which needs Canva Pro. Without it you still get the finished ads."),
            ("Figma", "Writing to the canvas needs a paid Figma plan with a Full seat."),
            ("Your own usage", "Everything is built by your AI on your plan, so a full run of 100 ads uses your AI plan's normal usage. Nothing is charged by us."),
            ("Stuck?", "Type <code>set up static studio</code> again: it checks each step and tells you exactly what's missing. Or email kelsey@cfiveconsulting.com.")]
    tip = "".join(f'<div class="tip"><b>{E(a)}</b><p>{b}</p></div>' for a, b in tips)
    body = nav(False) + f"""<main class="ins"><span class="kick">Install guide</span>
<h1 style="margin-top:14px">Set up in about 5 minutes.</h1>
<p>You need three things: the kit you downloaded, your brand pack, and a paid plan for one AI app on your computer. Pick your AI app.</p>
<div class="apps">{btns}</div>{panes}
<div class="tips">{tip}</div></main>"""
    js = "<script>document.querySelectorAll('[data-app]').forEach(function(b){b.onclick=function(){document.querySelectorAll('[data-app]').forEach(function(x){x.classList.toggle('on',x===b)});document.querySelectorAll('[data-pane]').forEach(function(p){p.hidden=p.dataset.pane!==b.dataset.app})}});</script>"
    return page("Install guide | Static Studio", "How to add Static Studio and Website Studio to your AI app in about 5 minutes.", body, INSTALL_CSS, js)

TERMS_VERSION = "2026-11-draft"
TERMS_CSS = """
.terms{max-width:780px;margin:0 auto;padding:56px 32px 80px;color:var(--fg2);line-height:1.65;font-size:16px}
.terms h1{font-size:clamp(34px,4.6vw,50px);letter-spacing:-.03em;font-weight:600;color:var(--fg);line-height:1.05}
.terms h2{font-size:22px;color:var(--fg);margin-top:38px;letter-spacing:-.01em}.terms h3{font-size:17px;color:var(--fg);margin-top:22px}
.terms p,.terms ul{margin-top:12px}.terms ul{padding-left:22px}.terms li{margin-top:6px}.terms strong{color:var(--fg)}
.terms .upd{color:var(--muted);font-size:14px}.terms .draft{border:1px solid rgba(234,179,8,.35);background:rgba(234,179,8,.08);color:#F5DC8B;border-radius:12px;padding:12px 14px;font-size:14px;margin-top:18px}
"""
def terms_page():
    frag = (ROOT / "tools" / "ss_terms.html").read_text()
    body = nav(False) + f"""<main class="terms"><span class="kick">Terms</span><h1 style="margin-top:14px">Terms of sale and licence</h1>
<p class="draft">Draft for legal review. Not yet in force.</p>{frag}</main>"""
    return page("Terms | Static Studio", "Terms of sale and licence for Static Studio and Website Studio.", body, TERMS_CSS)

REDIRECT = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>Website Studio</title>
<meta http-equiv="refresh" content="0; url=__U__"><link rel="canonical" href="__U__"></head><body><a href="__U__">Website Studio</a></body></html>"""

pages = {"terms.html": terms_page(), "install.html": install_page(), "index.html": main_page(), "website-studio.html": website_page(), "start.html": start_page(), "thanks.html": thanks_page(),
         "page-studio.html": REDIRECT.replace("__U__", link("website-studio"))}
for k in NICHES:
    pages[f"{k}.html"] = niche_page(k)
for name, doc in pages.items():
    assert "—" not in doc and "–" not in doc, f"dash in {name}"
    (OUT / name).write_text(doc)
if PREVIEW:
    s = ROOT / "static-studio"
    for f in ["onboarding.js", "thanks.js", "brandpack.js"]:
        shutil.copy(s / f, OUT / f)
    for d in ["logos", "launch-ads"]:
        shutil.copytree(s / d, OUT / d, dirs_exist_ok=True)
    (OUT / "img").mkdir(exist_ok=True)
    for f in ["icon-32.png", "icon-180.png"]:
        shutil.copy(ROOT / "img" / f, OUT / "img" / f)
print("built", sorted(pages), "->", OUT)
