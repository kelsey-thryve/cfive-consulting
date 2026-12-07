#!/usr/bin/env python3
"""Demo of the Static Studio viewer, using Static Studio's own launch campaign as the example brand.
Shows a finished run: research on 4 competitors, the messaging brief and all 50 launch ads.
Run: python3 tools/build_ss_studio.py [--preview DIR]  -> static-studio/studio.html (noindex)"""
import html, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREVIEW = "--preview" in sys.argv
OUT = Path(sys.argv[sys.argv.index("--preview") + 1]) if PREVIEW else ROOT / "static-studio"
E = html.escape
def asset(p): return p if PREVIEW else "/static-studio/" + p
def link(p): return (p or "index") + ".html" if PREVIEW else "/static-studio/" + p

NICHE = {"agencies": "Marketing agencies", "saas": "SaaS", "fitness": "Fitness coaches", "ecommerce": "E-commerce", "builders": "Builders and trades"}
X = {
 "agencies": dict(hero='Unlimited ads per client, without hiring another designer.', metric="client cost per result", deserve="Agencies deserve better ad tools.", notify="New ads ready for your new client. Brief attached."),
 "saas": dict(hero='Ads that make your software make sense.', metric="cost per trial", deserve="SaaS teams deserve better ad tools.", notify="New ads ready. 4 strongest messages found in your account."),
 "fitness": dict(hero="Ads that don't look like every other coach's.", metric="cost per lead", deserve="Coaches deserve better ad tools.", notify="New ads ready. Your best messages, rebuilt."),
 "ecommerce": dict(hero='Never run out of ads to test.', metric="cost per purchase", deserve="Online stores deserve better ad tools.", notify="New ads ready to test. Built from your best sellers."),
 "builders": dict(hero='Professional ads from your own job photos.', metric="cost per quote", deserve="Builders deserve better ad tools.", notify="New ads ready. Built from your job photos."),
}

# The five messages in the brief. Each one is a gap: something none of the four competitors say.
MSGS = [
 ("M1", "Pay once. Keep it.", "Every competitor ad we reviewed pushes a free trial, credits or a monthly plan. None offer a one-off price.",
  "Konvert and Foreplay lead with free trials; Atria leads with credits. Every offer ends in a subscription."),
 ("M2", "Built from your brand, not someone else's.", "Konvert and Foreplay sell other brands' winning ads to copy (\"Stealing = Scaling\", \"spy on my competitors\").",
  "Buyers still have to turn a borrowed ad into their own. Static Studio starts from their site, products and reviews."),
 ("M3", "Starts with what already works in your ads.", "Konvert and Foreplay sell other brands' ads and never mention yours. Atria and Motion lead with analysis and reports.",
  "Static Studio reads past ads first, then writes new ones from the winners."),
 ("M4", "Research and finished ads in one run.", "Foreplay and Konvert stop at inspiration and templates. Motion sells reports and guides.",
  "The output here is 100 finished ads plus the brief that explains them."),
 ("M5", "Edit in the tools you already use.", "Foreplay, Atria and Motion work inside their own apps. Konvert opens in Canva, but the layouts are still other brands'.",
  "Static Studio runs in the buyer's own AI and sends layered files to Paper, Canva or Figma."),
]

# 10 formats, each rebuilt from a competitor format, mapped to the message it carries.
ADS = [
 ("01", "Open letter", "Atria", "M1", lambda x: "You shouldn't have to rent your ad tools."),
 ("02", "Before and after", "Konvert", "M4", lambda x: "Before and after Static Studio"),
 ("03", "Us versus them", "Konvert", "M2", lambda x: "Stop buying ad templates"),
 ("04", "Chat prompt", "Konvert", "M5", lambda x: "Give your AI your website. It makes the ads."),
 ("05", "Phone notification", "Atria", "M4", lambda x: "Wake up to a fresh batch of ads."),
 ("06", "Bold hook", "Konvert", "M1", lambda x: "Stop paying monthly for ad tools"),
 ("07", "Hey ___ pill", "Konvert", "M2", lambda x: x["hero"]),
 ("08", "Founder statement", "Atria", "M2", lambda x: x["deserve"]),
 ("09", "Cost chart", "Konvert", "M3", lambda x: f"Your ads might be why your {x['metric']} is so high."),
 ("10", "Road signs", "Foreplay", "M1", lambda x: "Paying monthly, or paying once?"),
]

COMPS = [
 ("Konvert", "Static ad templates, plus an AI connection for Claude", "Monthly plan, free trial",
  ["Review card over a reaction photo", "Versus table: \"Stop buying static ad templates\"", "Bold hook: \"Stop wasting money on ads that don't convert\"",
   "\"Hey Marketers\" pill with fanned ad cards", "Cost-per-click chart", "Before and after", "Logo wall of big brands", "\"Give Claude your website\" chat"],
  "Copy what top brands run. Proven templates. Speed."),
 ("Foreplay", "Ad library, swipe file and competitor tracking", "Monthly plan, 7-day trial",
  ["Highway sign meme", "Close-up photo hook", "Product screenshot", "Competitor tracker screenshot", "LinkedIn post testimonial", "Quote plus photo", "Review card with G2 rating"],
  "Spy on competitors. Launch ads already proven to work."),
 ("Atria", "AI ad analysis and creative research", "Credits, then a monthly plan",
  ["Open letter / formal apology", "Phone lock-screen notification", "Founder manifesto: \"Marketers deserve better tools\"", "\"We're sorry\" text post"],
  "Smarter analysis of your account. Alerts before problems cost you."),
 ("Motion", "Creative analytics and reporting", "Monthly plan",
  ["\"You thought you were targeting\" split", "Report and guide covers", "Funnel diagram", "Benchmark tables by industry"],
  "Education. Which formats work for your industry."),
]

ads = []
for k, nname in NICHE.items():
    for num, fmt, src, m, hl in ADS:
        ads.append({"id": f"{k}-{num}", "n": k, "nn": nname, "fmt": fmt, "src": src, "m": m, "h": hl(X[k]),
                    "img": {r: asset(f"launch-ads/{k}/{k}-{num}-{r}.png") for r in ("4x5", "9x16")}})
for a in ads:
    for p in a["img"].values():
        assert (ROOT / "static-studio" / p.replace("/static-studio/", "")).exists(), p

def comp_html():
    out = []
    for name, what, price, fmts, msg in COMPS:
        out.append(f"""<article class="comp"><header><span class="av">{name[0]}</span><div><b>{E(name)}</b><small>{E(what)}</small></div><span class="price">{E(price)}</span></header>
<div class="lbl">Formats we saw them run</div><ul class="fl">{''.join(f'<li>{E(f)}</li>' for f in fmts)}</ul>
<div class="lbl">What they say</div><p>{E(msg)}</p></article>""")
    return "".join(out)

def brief_html():
    rows = "".join(f"""<div class="msg"><span class="mid">{m}</span><div><h4>{E(h)}</h4><p><b>Gap:</b> {E(g)}</p><p class="muted">{E(w)}</p>
<span class="use">{sum(1 for a in ADS if a[3] == m) * 5} ads</span></div></div>""" for m, h, g, w in MSGS)
    return rows

def main():
    msg_opts = "".join(f'<option value="{m}">{m}: {E(h)}</option>' for m, h, *_ in MSGS)
    niche_opts = "".join(f'<option value="{k}">{E(v)}</option>' for k, v in NICHE.items())
    fmt_opts = "".join(f'<option>{E(f)}</option>' for f in sorted({a[1] for a in ADS}))
    gaps = "".join(f'<li><b>{m}</b> {E(h)}</li>' for m, h, *_ in MSGS)
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Static Studio demo</title><meta name="robots" content="noindex, nofollow">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=swap">
<style>
:root{{--bg:#F6F7F9;--panel:#fff;--side:#0C0E13;--sidefg:#C9CDD6;--fg:#0C0E13;--muted:#5F6675;--line:#E4E6EB;--acc:#2F6BFF;--hl:#EEF3FF;--ok:#14804A}}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{height:100%}}
body{{font-family:Geist,system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--fg);-webkit-font-smoothing:antialiased;font-size:14px}}
.shell{{display:grid;grid-template-columns:240px 1fr;min-height:100%}}
aside{{background:var(--side);color:var(--sidefg);padding:18px 14px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column;gap:4px}}
.brand{{display:flex;align-items:center;gap:10px;color:#fff;font-weight:700;font-size:15px;padding:4px 8px 18px}}
.brand i{{width:24px;height:24px;border-radius:7px;background:var(--acc);display:grid;place-items:center;font-style:normal;font-size:13px}}
.proj{{border:1px solid rgba(255,255,255,.12);border-radius:10px;padding:10px 12px;margin-bottom:16px}}
.proj small{{display:block;font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:#8A91A0}}.proj b{{color:#fff;font-weight:600}}
.sec{{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:#8A91A0;padding:10px 10px 6px}}
.nav{{display:flex;align-items:center;gap:10px;padding:9px 10px;border-radius:8px;cursor:pointer;border:0;background:none;color:inherit;font:inherit;text-align:left;width:100%}}
.nav:hover{{background:rgba(255,255,255,.06)}}.nav.on{{background:rgba(47,107,255,.2);color:#fff}}
.nav .d{{width:8px;height:8px;border-radius:50%;background:#3DD68C;flex:none}}.nav .c{{margin-left:auto;font-size:12px;color:#8A91A0}}
.foot{{margin-top:auto;font-size:12px;color:#8A91A0;padding:10px;line-height:1.5}}
.foot a{{color:#fff}}
main{{min-width:0}}
.top{{position:sticky;top:0;z-index:5;background:rgba(246,247,249,.9);backdrop-filter:blur(10px);border-bottom:1px solid var(--line);padding:14px 28px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}}
.top h1{{font-size:18px;font-weight:600;margin-right:auto}}.top h1 small{{font-weight:400;color:var(--muted);font-size:13px;margin-left:8px}}
.badge{{font-size:12px;font-weight:600;color:#8A5A00;background:#FFF4D6;border-radius:99px;padding:4px 10px}}
.btn{{font:inherit;font-weight:600;font-size:13px;border-radius:8px;padding:9px 14px;border:1px solid var(--line);background:#fff;color:var(--fg);cursor:pointer}}
.btn.p{{background:var(--fg);color:#fff;border-color:var(--fg)}}
.view{{padding:28px}}[hidden]{{display:none!important}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}}
.stat{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px}}.stat small{{color:var(--muted)}}.stat b{{display:block;font-size:26px;font-weight:600;margin-top:6px;letter-spacing:-.02em}}
h2{{font-size:20px;font-weight:600;letter-spacing:-.01em}}h2+p{{color:var(--muted);margin-top:4px;max-width:70ch;line-height:1.5}}
.block{{margin-top:28px}}
.runlog{{background:var(--panel);border:1px solid var(--line);border-radius:12px;margin-top:14px}}
.runlog div{{display:flex;gap:12px;align-items:baseline;padding:12px 16px;border-top:1px solid var(--line)}}.runlog div:first-child{{border-top:0}}
.runlog b{{min-width:110px}}.runlog span{{color:var(--muted)}}.runlog .ok{{margin-left:auto;color:var(--ok);font-weight:600;font-size:12px}}
.gapsum{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:6px 16px;margin-top:14px;list-style:none}}
.gapsum li{{padding:10px 0;border-top:1px solid var(--line)}}.gapsum li:first-child{{border-top:0}}.gapsum b{{display:inline-block;width:34px;color:var(--acc)}}
.comps{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:16px}}
.comp{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}}
.comp header{{display:flex;gap:12px;align-items:center}}.comp header div{{flex:1}}.comp header b{{display:block;font-size:16px}}.comp header small{{color:var(--muted)}}
.av{{width:36px;height:36px;border-radius:9px;background:var(--hl);color:var(--acc);display:grid;place-items:center;font-weight:700}}
.price{{font-size:12px;font-weight:600;background:#F1F2F5;border-radius:99px;padding:4px 10px;white-space:nowrap}}
.lbl{{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin-top:16px}}
.fl{{list-style:none;display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}}.fl li{{font-size:12.5px;border:1px solid var(--line);border-radius:99px;padding:4px 10px}}
.comp p{{margin-top:6px;line-height:1.5}}
.style{{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}}.style span{{background:var(--panel);border:1px solid var(--line);border-radius:99px;padding:6px 12px}}
.doc{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:24px;margin-top:16px;max-width:860px}}
.doc .core{{font-size:22px;font-weight:600;letter-spacing:-.01em;margin-top:6px}}
.msg{{display:flex;gap:16px;padding:18px 0;border-top:1px solid var(--line)}}.msg:first-of-type{{border-top:0}}
.mid{{width:40px;height:40px;border-radius:10px;background:var(--hl);color:var(--acc);font-weight:700;display:grid;place-items:center;flex:none}}
.msg h4{{font-size:17px;font-weight:600}}.msg p{{margin-top:6px;line-height:1.5}}.muted{{color:var(--muted)}}
.use{{display:inline-block;margin-top:8px;font-size:12px;font-weight:600;color:var(--ok);background:#E5F5EC;border-radius:99px;padding:3px 9px}}
.approve{{display:flex;gap:8px;margin-top:18px;padding-top:18px;border-top:1px solid var(--line)}}
.filters{{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:18px}}
select{{font:inherit;font-size:13px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--fg);max-width:100%}}
.seg{{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}}.seg button{{font:inherit;font-size:13px;border:0;background:none;padding:8px 12px;cursor:pointer;color:var(--fg)}}.seg button.on{{background:var(--fg);color:#fff}}
.count{{color:var(--muted);margin-left:auto}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:12px;overflow:hidden}}
.card img{{display:block;width:100%;height:auto;background:#E9EBEF;cursor:zoom-in;aspect-ratio:4/5;object-fit:cover}}
.card.tall img{{aspect-ratio:9/16}}
.card .m{{padding:10px 12px}}.card .m b{{display:block;font-size:13px;line-height:1.35;font-weight:600}}.card .m small{{display:block;color:var(--muted);margin-top:4px;font-size:12px}}
.tags{{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}}.tags span{{font-size:11px;font-weight:600;border-radius:99px;padding:2px 8px;background:var(--hl);color:var(--acc)}}
.tools{{display:flex;gap:6px;margin-top:10px}}.tools a{{width:28px;height:28px;border:1px solid var(--line);border-radius:7px;display:grid;place-items:center;background:#fff}}.tools img{{width:16px;height:16px;object-fit:contain}}
dialog{{border:0;border-radius:14px;padding:0;background:transparent;max-width:min(94vw,560px)}}dialog::backdrop{{background:rgba(12,14,19,.82)}}
dialog img{{display:block;max-width:100%;max-height:86vh;border-radius:12px}}dialog p{{color:#fff;margin-top:10px;font-size:13px}}
@media (max-width:900px){{.shell{{grid-template-columns:1fr}}aside{{position:static;height:auto;flex-direction:row;flex-wrap:wrap;padding:12px 16px}}.proj,.sec,.foot{{display:none}}.brand{{padding:4px 8px;width:100%}}.nav{{width:auto}}
 .stats{{grid-template-columns:1fr 1fr}}.comps{{grid-template-columns:1fr}}.view{{padding:20px 16px}}.top{{padding:12px 16px}}.grid{{grid-template-columns:repeat(2,1fr);gap:12px}}}}
</style></head><body><div class="shell">
<aside><div class="brand"><i>S</i>Static Studio</div>
<div class="proj"><small>Brand</small><b>Static Studio launch</b></div>
<div class="sec">This run</div>
<button class="nav on" data-v="overview"><span class="d"></span>Overview</button>
<button class="nav" data-v="research"><span class="d"></span>Research<span class="c">4</span></button>
<button class="nav" data-v="brief"><span class="d"></span>Messaging brief<span class="c">5</span></button>
<button class="nav" data-v="ads"><span class="d"></span>Ads<span class="c">{len(ads)}</span></button>
<div class="foot">Demo. This is the viewer every buyer gets with their ads. It is read-only; editing happens in Paper, Canva or Figma.<br><br><a href="{link('')}">Back to the sales page</a></div></aside>
<main>
<div class="top"><h1 id="title">Overview<small>Static Studio launch · 5 industries</small></h1><span class="badge">Example run</span><button class="btn" data-go="brief">View brief</button><button class="btn p" data-go="ads">View all ads</button></div>

<section class="view" id="v-overview">
<div class="stats"><div class="stat"><small>Competitors studied</small><b>4</b></div><div class="stat"><small>Competitor ads reviewed</small><b>29</b></div><div class="stat"><small>Messages in the brief</small><b>5</b></div><div class="stat"><small>Ads built</small><b>{len(ads)}</b></div></div>
<div class="block"><h2>The gaps we found</h2><p>Things none of the four competitors say in their ads. Each one became a message in the brief, and every ad carries one of them.</p><ul class="gapsum">{gaps}</ul></div>
<div class="block"><h2>What happened in this run</h2><p>The same steps every buyer's AI follows.</p>
<div class="runlog">
<div><b>Brand</b><span>Read cfiveconsulting.com/static-studio: product, price, audience, claims allowed.</span><em class="ok">Done</em></div>
<div><b>Insights</b><span>Skipped. New ad account, no past ads to learn from yet.</span><em class="ok">Skipped</em></div>
<div><b>Research</b><span>Studied the static ads Konvert, Foreplay, Atria and Motion run. 29 ads reviewed.</span><em class="ok">Done</em></div>
<div><b>Messaging</b><span>5 messages, each built on a gap in what competitors say. Approved before any ads were made.</span><em class="ok">Approved</em></div>
<div><b>Plan</b><span>10 formats rebuilt from competitor formats, 5 industries, 2 sizes.</span><em class="ok">Done</em></div>
<div><b>Build</b><span>{len(ads)} ads, each in 4:5 and 9:16, every element on its own layer.</span><em class="ok">Done</em></div>
</div></div></section>

<section class="view" id="v-research" hidden>
<h2>Competitors</h2><p>What each competitor sells, how they charge, and the static ad formats we saw them run. We reuse formats, never their words or designs.</p>
<div class="comps">{comp_html()}</div>
</section>

<section class="view" id="v-brief" hidden>
<h2>Messaging brief</h2><p>Approved before a single ad was built. Each message is backed by a gap in what competitors say.</p>
<div class="doc"><div class="lbl" style="margin-top:0">Core promise</div><div class="core">Researched ads, built by your own AI, for one payment.</div>
<div class="lbl" style="margin-top:22px">Messages</div>{brief_html()}
<div class="lbl">Words to avoid</div><p style="margin-top:6px">"Guaranteed results", "10x", any number we can't prove, competitor names in ads.</p>
<div class="approve"><button class="btn p" type="button">Approved</button><button class="btn" type="button">Request changes</button></div></div>
</section>

<section class="view" id="v-ads" hidden>
<div class="filters"><div class="seg" id="ratio"><button data-r="4x5" class="on">4:5 feed</button><button data-r="9x16">9:16 stories</button></div>
<select id="f-n"><option value="">All industries</option>{niche_opts}</select>
<select id="f-m"><option value="">All messages</option>{msg_opts}</select>
<select id="f-f"><option value="">All formats</option>{fmt_opts}</select><span class="count" id="count"></span></div>
<div class="grid" id="grid"></div>
</section>
</main></div>
<dialog id="big"><img alt=""><p></p></dialog>
<script>
var ADS={json.dumps(ads)};var MS={json.dumps({m: h for m, h, *_ in MSGS})};
var LOGO={json.dumps({k: asset('logos/' + f) for k, f in [('Paper', 'paper.png'), ('Canva', 'canva.svg'), ('Figma', 'figma.svg')]})};
var ratio="4x5",$=function(id){{return document.getElementById(id)}};
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return{{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]}})}}
function show(v){{document.querySelectorAll(".view").forEach(function(s){{s.hidden=s.id!=="v-"+v}});
document.querySelectorAll(".nav").forEach(function(b){{b.classList.toggle("on",b.dataset.v===v)}});
var t={{overview:"Overview",research:"Research",brief:"Messaging brief",ads:"Ads"}}[v];$("title").firstChild.nodeValue=t;window.scrollTo(0,0);if(v==="ads")draw();}}
document.querySelectorAll("[data-v]").forEach(function(b){{b.onclick=function(){{show(b.dataset.v)}}}});
document.querySelectorAll("[data-go]").forEach(function(b){{b.onclick=function(){{show(b.dataset.go)}}}});
function draw(){{var n=$("f-n").value,m=$("f-m").value,f=$("f-f").value;
var list=ADS.filter(function(a){{return(!n||a.n===n)&&(!m||a.m===m)&&(!f||a.fmt===f)}});
$("count").textContent=list.length+" ads";
$("grid").innerHTML=list.map(function(a){{var tools=Object.keys(LOGO).map(function(k){{return'<a href="#" title="Open in '+k+'" onclick="return false"><img src="'+LOGO[k]+'" alt="'+k+'"></a>'}}).join("");
return'<div class="card'+(ratio==="9x16"?" tall":"")+'"><img loading="lazy" src="'+a.img[ratio]+'" alt="'+esc(a.h)+'" data-id="'+a.id+'"><div class="m"><b>'+esc(a.h)+'</b><small>'+esc(a.nn)+' · '+esc(a.fmt)+' (from '+esc(a.src)+')</small><div class="tags"><span title="'+esc(MS[a.m])+'">'+a.m+': '+esc(MS[a.m])+'</span></div><div class="tools">'+tools+'</div></div></div>'}}).join("");}}
["f-n","f-m","f-f"].forEach(function(id){{$(id).onchange=draw}});
$("ratio").querySelectorAll("button").forEach(function(b){{b.onclick=function(){{ratio=b.dataset.r;$("ratio").querySelectorAll("button").forEach(function(x){{x.classList.toggle("on",x===b)}});draw()}}}});
$("grid").onclick=function(e){{var id=e.target.dataset&&e.target.dataset.id;if(!id)return;var a=ADS.find(function(x){{return x.id===id}});
$("big").querySelector("img").src=a.img[ratio];$("big").querySelector("p").textContent=a.h;$("big").showModal()}};
$("big").onclick=function(){{$("big").close()}};
if(location.hash.length>1&&$("v-"+location.hash.slice(1)))show(location.hash.slice(1));
</script></body></html>"""
    assert "—" not in doc and "–" not in doc
    (OUT / "studio.html").write_text(doc)
    print("built studio.html with", len(ads), "ads")

main()
