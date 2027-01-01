#!/usr/bin/env python3
"""Build the static websites for Gita Shorts, 觀音日課 and Stoa & Tao.

Usage: python3 build.py            -> writes ./dist
       python3 build.py --strict   -> also fails if site.json still has {{placeholders}}

Every link is relative, so dist/ works on any static host (GitHub Pages,
Cloudflare Pages, Netlify) and under any domain or sub-path.

Output per app:  <slug>/  <slug>/privacy/  <slug>/terms/  <slug>/support/
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

import gospel
from home import home

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))

PUB = html.escape(SITE["publisher"])
EMAIL = html.escape(SITE["email"])
MAIL = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'

# --------------------------------------------------------------------------
# Shared page shell
# --------------------------------------------------------------------------

BASE_CSS = """
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:var(--body-size)/1.65 var(--body-font);-webkit-font-smoothing:antialiased}
img{max-width:100%;display:block}
a{color:var(--link);text-underline-offset:.18em;text-decoration-thickness:1px}
a:hover{text-decoration-thickness:2px}
a:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:2px}
.wrap{width:100%;max-width:var(--max);margin:0 auto;padding:0 20px}
.skip{position:absolute;left:-9999px}
.skip:focus{left:16px;top:12px;background:var(--surface);padding:8px 12px;z-index:9}
header.top{padding:22px 0}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--text);font-family:var(--display-font);font-weight:var(--display-weight);font-size:1.05rem}
.brand img{width:32px;height:32px;border-radius:8px}
nav.mini{display:flex;gap:18px;font-size:.92rem}
nav.mini a{color:var(--muted);text-decoration:none}
nav.mini a:hover,nav.mini a[aria-current]{color:var(--text)}
footer.bottom{margin-top:72px;padding:32px 0 48px;border-top:1px solid var(--rule);color:var(--muted);font-size:.9rem}
footer.bottom .wrap{display:flex;flex-wrap:wrap;gap:12px 24px;justify-content:space-between}
footer.bottom nav{display:flex;flex-wrap:wrap;gap:8px 20px}
footer.bottom a{color:var(--muted)}
.prose{max-width:40rem}
.prose h1{font-family:var(--display-font);font-weight:var(--display-weight);font-size:clamp(2rem,6vw,2.6rem);line-height:1.15;margin:24px 0 8px;letter-spacing:var(--display-tracking);text-transform:var(--display-case)}
.prose .meta{color:var(--muted);margin:0 0 32px}
.prose h2{font-family:var(--display-font);font-weight:var(--display-weight);font-size:1.3rem;line-height:1.3;margin:40px 0 8px;letter-spacing:var(--display-tracking);text-transform:var(--display-case)}
.prose h3{font-size:1.02rem;margin:24px 0 4px}
.prose p,.prose li{max-width:65ch}
.prose ul{padding-left:1.2em}
.prose li{margin:6px 0}
.callout{background:var(--surface);border-radius:var(--radius);padding:18px 20px;margin:20px 0}
.callout p{margin:.4em 0}
.callout ul{margin:.4em 0}
.faq details{border-bottom:1px solid var(--rule);padding:14px 0}
.faq summary{cursor:pointer;font-weight:600;list-style:none;display:flex;justify-content:space-between;gap:16px}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";color:var(--muted);font-weight:400}
.faq details[open] summary::after{content:"\\2212"}
.faq details p{margin:10px 0 2px}
@media (prefers-reduced-motion:no-preference){.fade{animation:fade .5s ease-out both}@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}}
"""


def page(app, *, title, desc, body, depth, current=None, extra_css=""):
    up = "../" * depth
    home = up if depth else "./"
    links = [("privacy/", app["t"]["privacy"]), ("terms/", app["t"]["terms"]), ("support/", app["t"]["support"])]

    def nav_link(href, label):
        cur = ' aria-current="page"' if current == href else ""
        return f'<a href="{up}{href}"{cur}>{label}</a>'

    nav = "".join(nav_link(h, l) for h, l in links)
    full_title = html.escape(title)
    return f"""<!doctype html>
<html lang="{app['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{html.escape(desc)}">
<meta name="theme-color" content="{app['theme_color']}">
<link rel="icon" type="image/png" href="{up}../assets/{app['slug']}-favicon.png">
<link rel="apple-touch-icon" href="{up}../assets/{app['slug']}-touch.png">
<style>{app['css']}{BASE_CSS}{extra_css}</style>
</head>
<body class="{app['slug']}">
<a class="skip" href="#main">{app['t']['skip']}</a>
<header class="top"><div class="wrap">
<a class="brand" href="{home}"><img src="{up}../assets/{app['slug']}-icon.jpg" alt="" width="32" height="32">{app['name']}</a>
<nav class="mini" aria-label="{app['t']['legal_nav']}">{nav}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="bottom"><div class="wrap">
<span>© 2026 {PUB}</span>
<nav aria-label="{app['t']['legal_nav']}">{nav}<a href="mailto:{EMAIL}">{EMAIL}</a></nav>
</div></footer>
</body>
</html>
"""


# --------------------------------------------------------------------------
# Themes (colours come from each app's Brand/brand.json)
# --------------------------------------------------------------------------

GITA_CSS = """
:root{--bg:#FFF8EE;--surface:#F4E8D8;--text:#241F32;--muted:#534660;--accent:#85421C;--link:#85421C;--indigo:#333A5D;--rule:#E6D6C2;
--saffron:#E9A15B;--radius:16px;--max:1080px;--body-size:17px;
--body-font:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
--display-font:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;--display-weight:700;--display-tracking:-.01em;--display-case:none}
@media (prefers-color-scheme:dark){:root{--bg:#19182A;--surface:#26243A;--text:#FFF6EC;--muted:#D6C8D6;--accent:#FFBD87;--link:#FFBD87;--rule:#34314C;--indigo:#0F0E1C}}
"""

GUANYIN_CSS = """
:root{--bg:#F6F2E8;--surface:#EBE6D9;--text:#202622;--muted:#515A52;--accent:#255B4B;--link:#255B4B;--seal:#9B392E;--rule:#DAD3C2;
--radius:26px;--max:1040px;--body-size:17px;
--body-font:-apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif;
--display-font:"Songti TC","Noto Serif TC","Source Han Serif TC","PMingLiU",serif;--display-weight:600;--display-tracking:.04em;--display-case:none}
@media (prefers-color-scheme:dark){:root{--bg:#121A18;--surface:#202C28;--text:#F1EFE4;--muted:#C2CCC3;--accent:#A9D6BE;--link:#A9D6BE;--seal:#D8705F;--rule:#2C3A35}}
body{line-height:1.85;letter-spacing:.02em}
"""

STOA_CSS = """
:root{--bg:#151515;--surface:#24221F;--text:#F4EEE5;--muted:#C5B8A8;--accent:#D5A573;--link:#D5A573;--rule:#2F2C28;
--radius:6px;--max:1100px;--body-size:17px;
--body-font:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
--display-font:"Avenir Next Condensed","Roboto Condensed","Arial Narrow","Helvetica Neue",sans-serif;--display-weight:700;--display-tracking:.02em;--display-case:uppercase}
html{color-scheme:dark}
"""

# --------------------------------------------------------------------------
# Landing pages
# --------------------------------------------------------------------------

GITA_LANDING_CSS = """
.hero{position:relative;padding:56px 0 72px;overflow:hidden}
.hero::before{content:"";position:absolute;inset:-30% -10% auto auto;width:640px;height:640px;border-radius:50%;background:radial-gradient(closest-side,rgba(233,161,91,.32),rgba(233,161,91,0));pointer-events:none}
.hero .wrap{position:relative;display:grid;grid-template-columns:1.25fr .75fr;gap:48px;align-items:center}
.eyebrow{font-size:.85rem;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:0 0 14px}
.hero h1{font-family:var(--display-font);font-size:clamp(2.6rem,7vw,4.4rem);line-height:1.04;margin:0 0 20px;letter-spacing:-.02em}
.hero p.lede{font-size:1.2rem;color:var(--muted);max-width:34rem;margin:0 0 28px}
.soon{display:inline-flex;align-items:center;gap:10px;background:var(--indigo);color:#FFF8EE;border-radius:999px;padding:12px 20px;font-weight:600;font-size:.95rem}
.soon::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--saffron)}
.verse{background:var(--indigo);color:#FFF8EE;border-radius:24px;padding:28px;box-shadow:0 30px 60px -30px rgba(36,31,50,.55);transform:rotate(1.5deg)}
.verse img{width:72px;height:72px;border-radius:18px;margin-bottom:22px}
.verse blockquote{margin:0;font-family:var(--display-font);font-size:1.28rem;line-height:1.45}
.verse cite{display:block;margin-top:16px;font-style:normal;font-size:.85rem;opacity:.75}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;padding:8px 0 24px}
.cols h2{font-family:var(--display-font);font-size:1.3rem;margin:0 0 6px}
.cols p{margin:0;color:var(--muted)}
.cols .n{font-family:var(--display-font);color:var(--accent);font-size:1.1rem;display:block;margin-bottom:8px}
.band{background:var(--surface);border-radius:var(--radius);padding:36px;margin-top:48px;display:grid;grid-template-columns:1fr 1fr;gap:36px}
.band h2{font-family:var(--display-font);font-size:1.5rem;margin:0 0 10px}
.band p,.band li{color:var(--muted)}
.band ul{margin:0;padding-left:1.1em}
@media (max-width:760px){.hero{padding:24px 0 40px}.hero .wrap,.band,.cols{grid-template-columns:1fr}.verse{transform:none}.band{padding:24px}}
"""


def gita_landing(app):
    body = f"""
<section class="hero"><div class="wrap">
  <div class="fade">
    <p class="eyebrow">Bhagavad Gita</p>
    <h1>One verse of the Gita, every morning.</h1>
    <p class="lede">Short narrated videos of verses from the Bhagavad Gita, each one linked to the verse it comes from. A few quiet minutes a day, in English.</p>
    <span class="soon">Coming soon to the App Store</span>
  </div>
  <figure class="verse fade" aria-label="Sample verse">
    <img src="../assets/gita-icon.jpg" alt="Gita Shorts app icon" width="72" height="72">
    <blockquote>“Your business is with action alone; not by any means with fruit.”</blockquote>
    <cite>Bhagavad Gita 2.47 · Telang translation</cite>
  </figure>
</div></section>

<section class="wrap" aria-label="What the app does">
  <div class="cols">
    <div><span class="n">i.</span><h2>Watch</h2><p>A vertical feed of short narrated videos, one Gita verse each. The videos and narration are AI-generated.</p></div>
    <div><span class="n">ii.</span><h2>Read the source</h2><p>One tap from any video to the verse behind it, in a public-domain translation.</p></div>
    <div><span class="n">iii.</span><h2>Keep the habit</h2><p>A seven-day starter plan, a daily streak and an optional morning reminder with the day’s verse.</p></div>
  </div>

  <div class="band">
    <div>
      <h2>Faithful to the texts</h2>
      <p>The verses follow Kashinath Trimbak Telang’s 1882 English translation, which is in the public domain. Passages go through AI editorial review that checks them against credible sources and cites them. They have not been reviewed by a human teacher or scholar.</p>
    </div>
    <div>
      <h2>Simple, honest pricing</h2>
      <ul>
        <li>One passage a day is free.</li>
        <li>The full feed is $39.99 a year after a 7-day free trial, or $7.99 a month.</li>
        <li>Cancel any time in your Apple ID settings. Prices in your country are shown before you subscribe.</li>
      </ul>
    </div>
  </div>
</section>
"""
    return page(app, title="Gita Shorts: one verse of the Gita every morning",
                desc="Short narrated videos of verses from the Bhagavad Gita, each linked to its source verse.",
                body=body, depth=0, extra_css=GITA_LANDING_CSS)


GUANYIN_LANDING_CSS = """
.hero{padding:40px 0 56px}
.hero .wrap{display:grid;grid-template-columns:auto 1fr 1fr;gap:48px;align-items:center}
.vcol{display:flex;flex-direction:column;align-items:center;gap:18px}
.vtitle{display:flex;flex-direction:column;font-family:var(--display-font);font-size:clamp(2.6rem,6vw,4rem);font-weight:600;letter-spacing:.22em;margin:0;line-height:1.1}
.seal{display:block;background:var(--seal);color:#FAF7ED;font-size:.9rem;letter-spacing:.1em;padding:8px 6px;line-height:1.15;width:2.4em;text-align:center;border-radius:3px;margin-top:18px}
.hero .copy h2{font-family:var(--display-font);font-weight:600;font-size:clamp(1.6rem,3.4vw,2.2rem);line-height:1.5;margin:0 0 16px;letter-spacing:.06em}
.hero .copy p{color:var(--muted);margin:0 0 24px}
.soon{display:inline-block;border:1px solid var(--accent);color:var(--accent);padding:10px 22px;border-radius:999px;font-size:.95rem;letter-spacing:.1em}
.wash{border-radius:var(--radius);overflow:hidden;background:var(--surface)}
.wash img{width:100%;height:auto;mix-blend-mode:multiply}
@media (prefers-color-scheme:dark){.wash img{mix-blend-mode:normal;opacity:.82;filter:invert(.88) hue-rotate(180deg)}}
.texts{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin:24px 0}
.text{background:var(--surface);border-radius:var(--radius);padding:26px 22px}
.text h3{font-family:var(--display-font);font-weight:600;font-size:1.2rem;margin:0 0 8px;letter-spacing:.08em}
.text p{margin:0;color:var(--muted);font-size:.95rem}
.ways{display:grid;grid-template-columns:repeat(3,1fr);gap:32px;margin:56px 0 0;padding-top:40px;border-top:1px solid var(--rule)}
.ways h3{font-family:var(--display-font);font-weight:600;font-size:1.15rem;margin:0 0 6px;letter-spacing:.08em;color:var(--accent)}
.ways p{margin:0;color:var(--muted)}
.price{margin-top:56px;padding:32px;border-radius:var(--radius);border:1px solid var(--rule)}
.price h2{font-family:var(--display-font);font-weight:600;font-size:1.35rem;margin:0 0 10px;letter-spacing:.08em}
.price ul{margin:0;padding-left:1.1em;color:var(--muted)}
@media (max-width:860px){.hero .wrap{grid-template-columns:1fr;gap:28px}.vcol{flex-direction:row;justify-content:flex-start}.vtitle{flex-direction:row;letter-spacing:.12em}.seal{margin-top:0}.texts{grid-template-columns:1fr 1fr}.ways{grid-template-columns:1fr}}
@media (max-width:520px){.texts{grid-template-columns:1fr}.price{padding:22px}}
"""


def guanyin_landing(app):
    body = """
<section class="hero"><div class="wrap">
  <div class="vcol fade"><h1 class="vtitle" aria-label="觀音日課"><span>觀</span><span>音</span><span>日</span><span>課</span></h1><span class="seal" aria-hidden="true">日課</span></div>
  <div class="copy fade">
    <h2>每天一段經文，<br>一則觀音故事。</h2>
    <p>心經、普門品，還有觀音與媽祖的故事。每天花幾分鐘讀一篇，每篇都附上出處，讓日課成為生活的一部分。</p>
    <span class="soon">即將在 App Store 推出</span>
  </div>
  <div class="wash fade"><img src="../assets/inkwash.jpg" alt="水墨山水與蓮花" width="512" height="512"></div>
</div></section>

<section class="wrap" aria-label="內容">
  <div class="texts">
    <div class="text"><h3>心經</h3><p>玄奘大師譯本，逐句閱讀，開頭段落附有朗讀。</p></div>
    <div class="text"><h3>普門品</h3><p>《妙法蓮華經》鳩摩羅什譯本，觀世音菩薩普門品。</p></div>
    <div class="text"><h3>觀音故事</h3><p>民間流傳的觀音菩薩故事，以白話重新講述。</p></div>
    <div class="text"><h3>媽祖故事</h3><p>天上聖母的傳說，附上故事來源。</p></div>
  </div>

  <div class="ways">
    <div><h3>七天日課</h3><p>回答幾個簡單問題，為你排好七天的閱讀，想自己念或剛開始接觸都可以。</p></div>
    <div><h3>每日提醒</h3><p>選一個時間，每天收到當天的日課提醒。隨時可以在手機設定中關閉。</p></div>
    <div><h3>註明出處</h3><p>每段經文、每則故事在發布前都經過 AI 編輯審閱，依據可信的資料來源查證，並註明出處。</p></div>
  </div>

  <div class="price">
    <h2>價格清楚透明</h2>
    <ul>
      <li>每天可免費閱讀當日一篇。</li>
      <li>完整內容：年費方案 NT$1,490（含 3 天免費試用），或每週 NT$150。</li>
      <li>香港、新加坡、馬來西亞以當地貨幣計價，訂閱前會在 App 內清楚顯示。隨時可在 Apple ID 設定中取消。</li>
    </ul>
  </div>
</section>
"""
    return page(app, title="觀音日課：每天一段經文，一則觀音故事",
                desc="心經、普門品、觀音與媽祖故事的每日日課。每篇附出處，七天日課與每日提醒。",
                body=body, depth=0, extra_css=GUANYIN_LANDING_CSS)


STOA_LANDING_CSS = """
.hero{position:relative;padding:64px 0 80px;border-bottom:1px solid var(--rule);overflow:hidden}
.hero::before{content:"";position:absolute;inset:0;background:url(../assets/marble.jpg) center/180px repeat;opacity:.07;pointer-events:none}
.hero .wrap{position:relative}
.hero h1{font-family:var(--display-font);font-weight:700;text-transform:uppercase;font-size:clamp(3rem,11vw,7.5rem);line-height:.92;letter-spacing:.01em;margin:0 0 28px;max-width:12ch}
.hero h1 em{font-style:normal;color:var(--accent)}
.hero p{font-size:1.2rem;color:var(--muted);max-width:36rem;margin:0 0 32px}
.soon{display:inline-block;font-family:var(--display-font);text-transform:uppercase;letter-spacing:.12em;font-weight:700;background:var(--accent);color:#231A12;padding:12px 22px;border-radius:var(--radius)}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--rule);border:1px solid var(--rule);margin:56px 0}
.card{background:var(--bg);padding:28px 22px;min-height:220px;display:flex;flex-direction:column;justify-content:space-between}
.card q{font-size:1.02rem;line-height:1.5;quotes:"“" "”"}
.card span{font-family:var(--display-font);text-transform:uppercase;letter-spacing:.1em;font-size:.85rem;color:var(--accent);margin-top:18px}
.how{display:grid;grid-template-columns:repeat(3,1fr);gap:32px}
.how h2{font-family:var(--display-font);text-transform:uppercase;letter-spacing:.04em;font-size:1.4rem;margin:0 0 6px}
.how p{margin:0;color:var(--muted)}
.price{margin-top:56px;background:var(--surface);border-radius:var(--radius);padding:32px;display:grid;grid-template-columns:1fr 2fr;gap:24px}
.price h2{font-family:var(--display-font);text-transform:uppercase;letter-spacing:.04em;font-size:1.4rem;margin:0}
.price ul{margin:0;padding-left:1.1em;color:var(--muted)}
@media (max-width:860px){.grid{grid-template-columns:1fr 1fr}.how,.price{grid-template-columns:1fr}}
@media (max-width:520px){.grid{grid-template-columns:1fr}.card{min-height:0}.hero{padding:32px 0 48px}.price{padding:22px}}
"""


def stoa_landing(app):
    body = """
<section class="hero"><div class="wrap fade">
  <h1>One passage. <em>Every morning.</em></h1>
  <p>Marcus Aurelius, Epictetus, Seneca and the Tao Te Ching, one short reading a day. Read it in two minutes, keep one line for the day.</p>
  <span class="soon">Coming soon to the App Store</span>
</div></section>

<section class="wrap" aria-label="Sources">
  <div class="grid">
    <div class="card"><q>The universe is transformation: life is opinion.</q><span>Marcus Aurelius</span></div>
    <div class="card"><q>Of things some are in our power, and others are not.</q><span>Epictetus</span></div>
    <div class="card"><q>We suffer more from imagination than from reality.</q><span>Seneca</span></div>
    <div class="card"><q>There is nothing in the world more soft and weak than water.</q><span>Tao Te Ching</span></div>
  </div>

  <div class="how">
    <div><h2>Seven mornings</h2><p>Answer a few questions and get a seven-day plan: control, anger, nature, or straight Stoic reading.</p></div>
    <div><h2>Exact sources</h2><p>Every passage shows its book, section and public-domain translator, so you can go to the original.</p></div>
    <div><h2>One reminder</h2><p>Pick a time and get the day’s passage. A streak keeps count. Turn it off whenever you like.</p></div>
  </div>

  <div class="price">
    <h2>Pricing</h2>
    <ul>
      <li>One passage a day is free.</li>
      <li>The full collection is $39.99 a year after a 3-day free trial, or $5.99 a week.</li>
      <li>Cancel any time in your Apple ID settings. Prices in your country are shown before you subscribe.</li>
    </ul>
  </div>
</section>
"""
    return page(app, title="Stoa & Tao: one Stoic passage every morning",
                desc="Marcus Aurelius, Epictetus, Seneca and the Tao Te Ching. One short reading a day.",
                body=body, depth=0, extra_css=STOA_LANDING_CSS)


# --------------------------------------------------------------------------
# English legal pages (Gita Shorts, Stoa & Tao)
# --------------------------------------------------------------------------

def en_privacy(app):
    n = app["name"]
    body = f"""
<article class="wrap prose">
<h1>Privacy Policy</h1>
<p class="meta">{n} · Effective {SITE['effective_en']}</p>

<div class="callout">
<p><strong>The short version.</strong></p>
<ul>
<li>{n} has no accounts, no ads, no analytics tools and no cross-app tracking.</li>
<li>Your quiz answers, plan, streak and reminder time stay on your iPhone.</li>
<li>If you subscribe, Apple handles payment and our subscription service, RevenueCat, keeps a record of your purchase under an anonymous ID.</li>
<li>We do not sell or share your personal information.</li>
</ul>
</div>

<h2>Who we are</h2>
<p>{n} is published by {PUB} (“we”, “us”). We are responsible for the personal information described here. Contact us at {MAIL}.</p>

<h2>Information that stays on your device</h2>
<p>The app stores these things only on your iPhone, in the app’s own storage. We never receive them:</p>
<ul>
<li>Your answers to the onboarding quiz and the starter plan built from them.</li>
<li>Your daily streak, the passages you have opened, and your settings.</li>
<li>The time you choose for reminders. Reminders are scheduled locally by iOS, so no push token is sent to us.</li>
</ul>
<p>Deleting the app deletes this information.</p>

<h2>Subscriptions and purchases</h2>
<p>Payments are processed by Apple under your Apple ID. We never see your name, email address or payment card.</p>
<p>To check whether you have an active subscription and to restore purchases, the app uses RevenueCat, Inc. as our service provider. RevenueCat receives:</p>
<ul>
<li>a random app user ID created on your device (not linked to your name or Apple ID);</li>
<li>your purchase and subscription history for this app, including trial status, prices and renewal dates;</li>
<li>technical details such as app version, iOS version, device model, country or App Store storefront, and IP address.</li>
</ul>
<p>We use this only to provide the subscription you paid for, prevent fraud and understand aggregate sales. The app does not collect the advertising identifier (IDFA) or other device identifiers. RevenueCat’s own privacy policy is at <a href="https://www.revenuecat.com/privacy">revenuecat.com/privacy</a>.</p>

<h2>Content downloads</h2>
<p>When the app downloads images or videos, the server that delivers them receives your IP address and basic request details, as any website does. These logs are used only to deliver and secure the content and are not combined with other data.</p>

<h2>What we do not do</h2>
<ul>
<li>We do not use advertising, analytics or attribution SDKs.</li>
<li>We do not track you across other companies’ apps or websites.</li>
<li>We do not sell or share personal information, including for targeted advertising.</li>
</ul>

<h2>Legal bases (UK and EEA)</h2>
<p>We process purchase information because it is necessary to perform our contract with you (providing your subscription) and for our legitimate interests in preventing fraud and keeping accurate business records.</p>

<h2>How long we keep information</h2>
<p>Purchase records are kept while your subscription is active and afterwards for as long as needed for tax, accounting and legal requirements. On-device information is kept until you delete the app.</p>

<h2>International transfers</h2>
<p>RevenueCat processes data in the United States. Where UK or EEA law applies, transfers rely on appropriate safeguards such as standard contractual clauses.</p>

<h2>Your rights</h2>
<p>Depending on where you live, including the UK, the EEA, Canada and US states such as California, you can ask to access, correct or delete your personal information, object to or restrict its use, or get a copy of it. Email {MAIL}. Because we do not know who you are, we may ask for a purchase receipt from Apple to find your record. You can also complain to your local data protection authority, for example the UK Information Commissioner’s Office.</p>

<h2>Children</h2>
<p>{app.get('children', n + ' is not directed at children under 13, and we do not knowingly collect personal information from them.')}</p>

<h2>Changes</h2>
<p>If we change this policy, we will update this page and the date above. If a change is significant, we will also tell you in the app.</p>

<h2>Contact</h2>
<p>{PUB} · {MAIL}</p>
</article>
"""
    return page(app, title=f"Privacy Policy · {n}", desc=f"How {n} handles your information.",
                body=body, depth=1, current="privacy/")


def en_terms(app):
    n = app["name"]
    p = app["prices"]
    body = f"""
<article class="wrap prose">
<h1>Terms of Use</h1>
<p class="meta">{n} · Effective {app.get('effective', SITE['effective_en'])}</p>

<p>These terms are an agreement between you and {PUB} (“we”, “us”) about your use of the {n} app. By downloading or using the app you agree to them. Apple’s <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">Licensed Application End User License Agreement</a> also applies. If the two conflict, these terms apply to the extent the law allows.</p>

<h2>1. What the app is</h2>
<p>{n} {app['what']} Source texts come from public-domain translations, which the app names next to each passage. {app.get('review', 'Videos and retellings are made with the help of AI tools and go through AI editorial review that checks them against credible sources and cites them. They are not reviewed or endorsed by a teacher or religious authority, and they may contain mistakes.')} If you spot one, please tell us at {MAIL}.</p>
<p>{app['advice']}</p>

<h2>2. Free access and subscriptions</h2>
<ul>
<li>{app.get('free', 'Without a subscription you can read one passage a day.')}</li>
<li>A subscription unlocks the full {app['unlock']}. We offer an annual plan (US price {p['annual']} a year, with a {app.get('trial', '3-day')} free trial for eligible new subscribers) and {'a monthly plan (US price ' + p['monthly'] + ' a month)' if 'monthly' in p else 'a weekly plan (US price ' + p['weekly'] + ' a week)'}. The price in your currency is shown in the app before you confirm.</li>
<li>Payment is charged to your Apple ID when you confirm the purchase, or when the free trial ends.</li>
<li>Subscriptions renew automatically at the same price and length unless you turn off auto-renew at least 24 hours before the end of the current period. Your account is charged for renewal within 24 hours before the period ends.</li>
<li>You can manage or cancel your subscription in iPhone Settings, then your name, then Subscriptions. Deleting the app does not cancel it.</li>
<li>If you buy a subscription during a free trial, any unused part of the trial ends.</li>
<li>Refunds are handled by Apple under its policies. You can request one at <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</li>
<li>If we change prices, Apple will notify you and ask for consent where required.</li>
</ul>

<h2>3. Your licence</h2>
<p>We give you a personal, non-exclusive, non-transferable licence to use the app on Apple devices you own or control, for your own non-commercial use. You may not copy, resell or redistribute the app or its videos, narration or retellings, or use automated means to download its content.</p>

<h2>4. Ownership</h2>
<p>The underlying public-domain texts belong to everyone. The app’s design, software, videos, narration, retellings, selections and arrangement are owned by us or our licensors and are protected by law.</p>

<h2>5. Availability and changes</h2>
<p>We work to keep the app running and to add new passages, but we may change, add or remove features and content. We do not guarantee the app will always be available or error free.</p>

<h2>6. Disclaimer</h2>
<p>The app is provided “as is” and “as available”. To the extent the law allows, we disclaim all warranties not expressly stated in these terms. Nothing in these terms limits rights you have as a consumer that cannot be limited by law.</p>

<h2>7. Limitation of liability</h2>
<p>To the extent the law allows, we are not liable for indirect, incidental or consequential losses, and our total liability for any claim relating to the app is limited to the amount you paid for it in the 12 months before the claim. We do not exclude liability for death or personal injury caused by negligence, for fraud, or for anything else that cannot be excluded by law.</p>

<h2>8. Ending these terms</h2>
<p>You can stop using the app at any time. We may suspend access if you seriously breach these terms. Sections 4, 6 and 7 continue after the terms end.</p>

<h2>9. Changes to these terms</h2>
<p>We may update these terms. We will post the new version here with a new date, and tell you in the app about significant changes. Continuing to use the app after a change means you accept it.</p>

<h2>10. Contact</h2>
<p>{PUB} · {MAIL}</p>
</article>
"""
    return page(app, title=f"Terms of Use · {n}", desc=f"Terms of Use for {n}.",
                body=body, depth=1, current="terms/")


def en_support(app):
    n = app["name"]
    body = f"""
<article class="wrap prose faq">
<h1>Support</h1>
<p class="meta">Email {MAIL}. We usually reply within two working days.</p>

<details open><summary>How do I restore my subscription on a new iPhone?</summary>
<p>Sign in with the same Apple ID, open {n}, go to the subscription screen and tap Restore Purchases.</p></details>

<details><summary>How do I cancel?</summary>
<p>Open iPhone Settings, tap your name, then Subscriptions, then {n}, and choose Cancel Subscription. Cancel at least 24 hours before the renewal date to avoid the next charge. Deleting the app does not cancel the subscription.</p></details>

<details><summary>Can I get a refund?</summary>
<p>Apple handles all payments and refunds. Request one at <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p></details>

<details><summary>My morning reminder stopped arriving.</summary>
<p>Check that notifications for {n} are allowed in iPhone Settings, then Notifications. Reminders are scheduled a set number of days ahead, so opening the app every so often keeps them going.</p></details>

<details><summary>I found a mistake in a passage or video.</summary>
<p>Thank you. Email us with the passage name and what looks wrong. {app.get('fix', 'We check the cited source before correcting the text.')}</p></details>

<details><summary>Which sources do you use?</summary>
<p>{app['sources']}</p></details>

<details><summary>What data do you collect?</summary>
<p>Very little. See the <a href="../privacy/">Privacy Policy</a>.</p></details>
</article>
"""
    return page(app, title=f"Support · {n}", desc=f"Help with {n}.", body=body, depth=1, current="support/")


# --------------------------------------------------------------------------
# Traditional Chinese legal pages (觀音日課)
# --------------------------------------------------------------------------

def zh_privacy(app):
    n = app["name"]
    body = f"""
<article class="wrap prose">
<h1>隱私權政策</h1>
<p class="meta">{n}｜生效日期：{SITE['effective_zh']}</p>

<div class="callout">
<p><strong>重點摘要</strong></p>
<ul>
<li>{n}不需要註冊帳號，沒有廣告，不使用分析工具，也不會跨 App 追蹤你。</li>
<li>你的問卷答案、日課安排、連續天數和提醒時間都只存在你的 iPhone 上。</li>
<li>如果你訂閱，付款由 Apple 處理，我們的訂閱服務供應商 RevenueCat 會以匿名 ID 保存購買紀錄。</li>
<li>我們不會出售或分享你的個人資料。</li>
</ul>
</div>

<h2>我們是誰</h2>
<p>{n}由 {PUB}（以下稱「我們」）發行，並負責本政策所述的個人資料。聯絡方式：{MAIL}。</p>

<h2>只存在你裝置上的資料</h2>
<p>以下資料只儲存在你 iPhone 上的 App 空間，我們不會收到：</p>
<ul>
<li>你在開始使用時回答的問卷，以及據此排好的七天日課。</li>
<li>你的連續天數、讀過的篇章和各項設定。</li>
<li>你選擇的提醒時間。提醒由 iOS 在本機排程，不會傳送推播代碼給我們。</li>
</ul>
<p>刪除 App 就會一併刪除這些資料。</p>

<h2>訂閱與購買</h2>
<p>付款由 Apple 透過你的 Apple ID 處理，我們看不到你的姓名、電子郵件或信用卡資料。</p>
<p>為了確認訂閱狀態與回復購買，App 使用 RevenueCat, Inc. 作為服務供應商。RevenueCat 會收到：</p>
<ul>
<li>在你裝置上隨機產生的 App 使用者 ID（與你的姓名或 Apple ID 無關）；</li>
<li>你在本 App 的購買與訂閱紀錄，包括試用狀態、價格和續訂日期；</li>
<li>技術資訊，例如 App 版本、iOS 版本、裝置型號、國家或 App Store 地區，以及 IP 位址。</li>
</ul>
<p>這些資料只用於提供你購買的訂閱、防止詐欺，以及了解整體銷售情況。App 不會收集廣告識別碼（IDFA）或其他裝置識別碼。RevenueCat 的隱私權政策請見 <a href="https://www.revenuecat.com/privacy">revenuecat.com/privacy</a>。</p>

<h2>內容下載</h2>
<p>App 下載圖片或影片時，提供內容的伺服器會收到你的 IP 位址和基本的連線資訊，這和瀏覽一般網站相同。這些紀錄只用於傳送內容與維護安全，不會與其他資料結合。</p>

<h2>我們不做的事</h2>
<ul>
<li>不使用廣告、分析或歸因追蹤工具。</li>
<li>不在其他公司的 App 或網站上追蹤你。</li>
<li>不出售、不分享個人資料，也不用於目標式廣告。</li>
</ul>

<h2>保存期間</h2>
<p>購買紀錄會在訂閱有效期間保存，之後依稅務、會計和法律規定所需的期間保存。裝置上的資料會保存到你刪除 App 為止。</p>

<h2>跨境傳輸</h2>
<p>RevenueCat 在美國處理資料。我們只會在適用法律允許的範圍內，並採取適當保護措施，將資料傳輸到境外。</p>

<h2>你的權利</h2>
<p>依你所在地的法律，例如台灣《個人資料保護法》、香港《個人資料（私隱）條例》、新加坡《個人資料保護法令》或馬來西亞《個人資料保護法令》，你可以查詢、閱覽、取得副本、更正或要求刪除你的個人資料，或要求停止處理。請寫信到 {MAIL}。由於我們不知道你的身分，可能需要你提供 Apple 的購買收據以找到相關紀錄。你也可以向當地的個人資料主管機關提出申訴。</p>

<h2>兒童</h2>
<p>{n}並非以 13 歲以下兒童為對象，我們也不會在知情的情況下收集兒童的個人資料。</p>

<h2>政策更新</h2>
<p>如果本政策有所修改，我們會更新本頁與上方日期。重大修改也會在 App 內通知你。</p>

<h2>聯絡我們</h2>
<p>{PUB}｜{MAIL}</p>
</article>
"""
    return page(app, title=f"隱私權政策｜{n}", desc=f"{n}如何處理你的資料。", body=body, depth=1, current="privacy/")


def zh_terms(app):
    n = app["name"]
    body = f"""
<article class="wrap prose">
<h1>使用條款</h1>
<p class="meta">{n}｜生效日期：{SITE['effective_zh']}</p>

<p>本條款是你與 {PUB}（以下稱「我們」）之間，關於使用{n} App 的約定。下載或使用本 App，即表示你同意本條款。Apple 的<a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">授權應用程式終端使用者授權協議</a>同樣適用；兩者若有衝突，在法律允許範圍內以本條款為準。</p>

<h2>一、App 內容</h2>
<p>{n}提供佛教經文（如玄奘大師譯《心經》、鳩摩羅什譯《妙法蓮華經．觀世音菩薩普門品》）的閱讀（部分段落附朗讀），以及觀音與媽祖民間故事的白話重述。經文出自公有領域版本，App 會在每篇旁註明出處。朗讀、影片與故事重述可能借助 AI 工具製作，並在發布前經過 AI 編輯審閱、依據可信資料來源查證並註明出處；內容未經法師或寺院審閱背書，仍可能有疏漏。如發現錯誤，歡迎來信 {MAIL}。</p>
<p>本 App 內容供個人修持、閱讀與學習之用，不代表任何寺院或宗派的正式立場，也不能取代法師、醫療或其他專業人士的建議。</p>

<h2>二、免費內容與訂閱</h2>
<ul>
<li>未訂閱時，每天可閱讀當日一篇。</li>
<li>訂閱後可閱讀完整的經文與故事。我們提供年費方案（台灣售價 NT$1,490，符合資格的新訂閱者享 3 天免費試用）與週費方案（台灣售價 NT$150）。其他地區以當地貨幣計價，確認購買前會在 App 內顯示。</li>
<li>確認購買時，或免費試用結束時，費用會從你的 Apple ID 扣款。</li>
<li>除非你在當期結束前至少 24 小時關閉自動續訂，訂閱會以相同價格與期間自動續訂，並在當期結束前 24 小時內扣款。</li>
<li>你可以在 iPhone「設定」→ 你的名字 →「訂閱項目」管理或取消訂閱。刪除 App 不會取消訂閱。</li>
<li>若在免費試用期間購買訂閱，剩餘的試用期將會結束。</li>
<li>退款由 Apple 依其政策處理，可至 <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a> 申請。</li>
<li>若我們調整價格，Apple 會通知你，並在需要時徵求你的同意。</li>
</ul>

<h2>三、使用授權</h2>
<p>我們授予你個人、非專屬、不可轉讓的授權，在你擁有或控制的 Apple 裝置上，為非商業目的使用本 App。你不得複製、轉售或散布本 App 及其中的影片、朗讀或故事重述，也不得以自動化方式下載內容。</p>

<h2>四、權利歸屬</h2>
<p>公有領域的經文屬於大眾。本 App 的設計、軟體、影片、朗讀、故事重述以及選編與編排，屬於我們或授權人所有，受法律保護。</p>

<h2>五、服務變更</h2>
<p>我們會持續維護 App 並新增內容，但可能變更、增加或移除功能與內容，無法保證 App 隨時可用或完全沒有錯誤。</p>

<h2>六、免責聲明</h2>
<p>本 App 依「現況」提供。在法律允許範圍內，我們不提供本條款未明示的任何保證。本條款不影響你依法享有、不得排除的消費者權利。</p>

<h2>七、責任限制</h2>
<p>在法律允許範圍內，我們不對間接、附帶或衍生的損失負責，且就任何與本 App 有關的請求，我們的總責任以你在請求前 12 個月內為本 App 支付的金額為上限。依法不得排除的責任不在此限。</p>

<h2>八、終止</h2>
<p>你可以隨時停止使用本 App。若你嚴重違反本條款，我們可以暫停你的使用。第四、六、七條在本條款終止後仍然有效。</p>

<h2>九、條款修改</h2>
<p>我們可能更新本條款，並會在本頁公布新版本與日期；重大修改也會在 App 內通知你。修改後繼續使用本 App，即表示你同意新條款。</p>

<h2>十、聯絡我們</h2>
<p>{PUB}｜{MAIL}</p>
</article>
"""
    return page(app, title=f"使用條款｜{n}", desc=f"{n}的使用條款。", body=body, depth=1, current="terms/")


def zh_support(app):
    n = app["name"]
    body = f"""
<article class="wrap prose faq">
<h1>客服與常見問題</h1>
<p class="meta">來信請寄 {MAIL}，我們通常會在兩個工作天內回覆。</p>

<details open><summary>換了新手機，怎麼回復訂閱？</summary>
<p>用同一個 Apple ID 登入，打開{n}，進入訂閱頁面，點選「回復購買」。</p></details>

<details><summary>怎麼取消訂閱？</summary>
<p>打開 iPhone「設定」→ 你的名字 →「訂閱項目」→ {n}，選擇「取消訂閱」。請在續訂日前至少 24 小時取消，以免被收取下一期費用。刪除 App 不會取消訂閱。</p></details>

<details><summary>可以退款嗎？</summary>
<p>付款與退款都由 Apple 處理，可至 <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a> 申請。</p></details>

<details><summary>每日提醒沒有收到了？</summary>
<p>請到 iPhone「設定」→「通知」確認已允許{n}的通知。提醒會預先排定一段天數，偶爾打開 App 就會自動延續。</p></details>

<details><summary>發現經文或故事有錯誤</summary>
<p>謝謝你。請來信告訴我們篇名與有疑問的地方。我們會核對所引用的出處，確認後再更正內容。</p></details>

<details><summary>經文使用哪些版本？</summary>
<p>《心經》採玄奘大師譯本，《普門品》採鳩摩羅什譯《妙法蓮華經》，皆為公有領域版本。觀音與媽祖故事為民間傳說的白話重述，App 內每篇都註明出處。</p></details>

<details><summary>你們收集哪些資料？</summary>
<p>非常少。詳見<a href="../privacy/">隱私權政策</a>。</p></details>
</article>
"""
    return page(app, title=f"客服｜{n}", desc=f"{n}客服與常見問題。", body=body, depth=1, current="support/")


PARSHA_CSS = """
:root{--bg:#F7F6F0;--surface:#EDEEE9;--text:#172735;--muted:#425261;--accent:#235285;--link:#235285;--rule:#DCDDD6;
--radius:14px;--max:1040px;--body-size:17px;
--body-font:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
--display-font:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;--display-weight:400;--display-tracking:0;--display-case:none}
@media (prefers-color-scheme:dark){:root{--bg:#111A22;--surface:#1B2731;--text:#EEF0EA;--muted:#B9C3CC;--accent:#9CC0E8;--link:#9CC0E8;--rule:#26343F}}
"""

CHENGYU_CSS = """
:root{--bg:#FFF4D9;--surface:#FFFFFF;--text:#382317;--muted:#654637;--accent:#A93827;--link:#A93827;--rule:#F0DDB4;--sun:#F6BE73;
--radius:22px;--max:1060px;--body-size:17px;
--body-font:ui-rounded,"SF Pro Rounded",-apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans SC",sans-serif;
--display-font:ui-rounded,"SF Pro Rounded","Nunito",-apple-system,"PingFang SC",sans-serif;--display-weight:800;--display-tracking:-.01em;--display-case:none}
@media (prefers-color-scheme:dark){:root{--bg:#24170F;--surface:#33231A;--text:#FFF1DE;--muted:#E3CDB6;--accent:#FF9C86;--link:#FF9C86;--rule:#4A3427}}
"""

PARSHA_LANDING_CSS = """
.hero{padding:56px 0 64px;border-bottom:1px solid var(--rule)}
.hero .wrap{display:grid;grid-template-columns:1.2fr .8fr;gap:56px;align-items:center}
.eyebrow{font-size:.85rem;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:0 0 14px}
.hero h1{font-family:var(--display-font);font-weight:400;font-size:clamp(2.5rem,6.5vw,4.2rem);line-height:1.06;margin:0 0 20px;letter-spacing:-.015em}
.hero p.lede{font-size:1.18rem;color:var(--muted);max-width:33rem;margin:0 0 28px}
.soon{display:inline-block;background:var(--accent);color:#fff;border-radius:999px;padding:12px 22px;font-weight:600;font-size:.95rem}
.page{background:var(--surface);border-radius:var(--radius);padding:32px 30px;border:1px solid var(--rule)}
.page .he{font-family:"SBL Hebrew","Taamey Frank CLM","Times New Roman",serif;font-size:2rem;direction:rtl;text-align:right;margin:0 0 14px;line-height:1.4}
.page .en{font-family:var(--display-font);font-size:1.2rem;line-height:1.5;margin:0}
.page cite{display:block;margin-top:14px;font-style:normal;font-size:.85rem;color:var(--muted)}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:32px;padding:48px 0 8px}
.cols h2{font-family:var(--display-font);font-weight:400;font-size:1.45rem;margin:0 0 6px}
.cols p{margin:0;color:var(--muted)}
.note{margin-top:48px;display:grid;grid-template-columns:1fr 1fr;gap:28px}
.note>div{background:var(--surface);border-radius:var(--radius);padding:28px}
.note h2{font-family:var(--display-font);font-weight:400;font-size:1.35rem;margin:0 0 8px}
.note p,.note li{color:var(--muted)}
.note ul{margin:0;padding-left:1.1em}
@media (max-width:780px){.hero{padding:24px 0 40px}.hero .wrap,.cols,.note{grid-template-columns:1fr}.page{padding:24px}}
"""


def parsha_landing(app):
    body = """
<section class="hero"><div class="wrap">
  <div class="fade">
    <p class="eyebrow">The weekly Torah portion</p>
    <h1>This week’s parsha, a little each day.</h1>
    <p class="lede">Read the weekly portion in Hebrew and English, one short passage a day, so you reach Shabbat having read it all.</p>
    <span class="soon">Coming soon to the App Store</span>
  </div>
  <figure class="page fade" aria-label="Sample passage">
    <p class="he" lang="he">בְּרֵאשִׁית בָּרָא אֱלֹהִים אֵת הַשָּׁמַיִם וְאֵת הָאָרֶץ</p>
    <p class="en">In the beginning God created the heaven and the earth.</p>
    <cite>Genesis 1:1 · JPS 1917 · Westminster Leningrad Codex</cite>
  </figure>
</div></section>

<section class="wrap" aria-label="What the app does">
  <div class="cols">
    <div><h2>This Week</h2><p>The current portion, split into daily readings. This week’s passage is free for everyone.</p></div>
    <div><h2>Hebrew and English</h2><p>The Hebrew text beside the 1917 Jewish Publication Society translation.</p></div>
    <div><h2>A steady habit</h2><p>A short starter plan, a streak and an optional daily reminder.</p></div>
  </div>
  <div class="note">
    <div>
      <h2>Sources, plainly stated</h2>
      <p>English from the JPS 1917 translation and Hebrew from the Westminster Leningrad Codex, both public domain. The weekly schedule is adapted from Hebcal.com (CC BY 4.0). Notes go through AI editorial review with sources cited. They are not reviewed or endorsed by a rabbi, so please learn with a teacher for guidance.</p>
    </div>
    <div>
      <h2>Pricing</h2>
      <ul>
        <li>This week’s passage and one short passage a day are free.</li>
        <li>The full library is $49.99 a year after a 7-day free trial, or $7.99 a month.</li>
        <li>Cancel any time in your Apple ID settings. Prices in your country are shown before you subscribe.</li>
      </ul>
    </div>
  </div>
</section>
"""
    return page(app, title=f"{app['name']}: the weekly Torah portion, a little each day",
                desc="Read the weekly Torah portion in Hebrew and English, one short passage a day.",
                body=body, depth=0, extra_css=PARSHA_LANDING_CSS)


CHENGYU_LANDING_CSS = """
.hero{padding:40px 0 64px}
.hero .wrap{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:center}
.hero h1{font-family:var(--display-font);font-weight:800;font-size:clamp(2.4rem,6vw,3.8rem);line-height:1.08;margin:0 0 18px}
.hero h1 span{color:var(--accent)}
.hero p.lede{font-size:1.18rem;color:var(--muted);max-width:32rem;margin:0 0 26px}
.soon{display:inline-block;background:var(--accent);color:#fff;border-radius:999px;padding:13px 24px;font-weight:700}
.story{background:var(--surface);border-radius:28px;padding:28px;box-shadow:0 24px 50px -28px rgba(56,35,23,.45)}
.story img{width:84px;height:84px;border-radius:20px;margin-bottom:16px}
.story .zh{font-size:2.2rem;font-weight:700;letter-spacing:.12em;margin:0;line-height:1.3}
.story .py{color:var(--muted);margin:2px 0 12px;font-size:1rem}
.story .en{margin:0;font-size:1.05rem}
.story cite{display:block;margin-top:12px;font-style:normal;font-size:.85rem;color:var(--muted)}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.card{background:var(--surface);border-radius:var(--radius);padding:26px}
.card h2{font-family:var(--display-font);font-weight:800;font-size:1.25rem;margin:0 0 6px}
.card p{margin:0;color:var(--muted)}
.price{margin-top:40px;border:2px dashed var(--sun);border-radius:var(--radius);padding:28px}
.price h2{font-family:var(--display-font);font-weight:800;font-size:1.3rem;margin:0 0 8px}
.price ul{margin:0;padding-left:1.1em;color:var(--muted)}
@media (max-width:820px){.hero .wrap,.cards{grid-template-columns:1fr}.hero{padding:20px 0 40px}}
"""


def chengyu_landing(app):
    body = """
<section class="hero"><div class="wrap">
  <div class="fade">
    <h1>One idiom, one story, <span>every night.</span></h1>
    <p class="lede">Short Chinese idiom stories to share with your child, in Chinese and English, with pinyin and the classical source behind each one.</p>
    <span class="soon">Coming soon to the App Store</span>
  </div>
  <figure class="story fade" aria-label="Sample story">
    <img src="../assets/chengyu-icon.jpg" alt="Chengyu Tales app icon: a rabbit beside a tree stump" width="84" height="84">
    <p class="zh" lang="zh-Hans">守株待兔</p>
    <p class="py">shǒu zhū dài tù</p>
    <p class="en">Guarding the stump, waiting for a rabbit: hoping for luck instead of working for it.</p>
    <cite>From Han Feizi</cite>
  </figure>
</div></section>

<section class="wrap" aria-label="What the app does">
  <div class="cards">
    <div class="card"><h2>Read together</h2><p>A daily story sized for bedtime, made to read side by side with your child.</p></div>
    <div class="card"><h2>Two languages</h2><p>Simplified and Traditional Chinese, tone-marked pinyin and English on every story.</p></div>
    <div class="card"><h2>Where it comes from</h2><p>Each idiom shows its classical source. Stories go through AI editorial review with sources cited.</p></div>
  </div>
  <div class="price">
    <h2>For parents: pricing</h2>
    <ul>
      <li>The daily story is free.</li>
      <li>The full library is $49.99 a year after a 7-day free trial, or $7.99 a month.</li>
      <li>Purchases are made by the account holder through Apple. Cancel any time in your Apple ID settings.</li>
    </ul>
  </div>
</section>
"""
    return page(app, title=f"{app['name']}: Chinese idiom stories for families",
                desc="Short Chinese idiom stories in Chinese and English, with pinyin and classical sources, to share with your child.",
                body=body, depth=0, extra_css=CHENGYU_LANDING_CSS)



# --------------------------------------------------------------------------
# App definitions
# --------------------------------------------------------------------------

EN_T = {"privacy": "Privacy", "terms": "Terms", "support": "Support", "skip": "Skip to content", "legal_nav": "Legal and support"}
ZH_T = {"privacy": "隱私權政策", "terms": "使用條款", "support": "客服", "skip": "跳到主要內容", "legal_nav": "法律資訊與客服"}

APPS = [
    {
        "slug": "gita", "name": "Gita Shorts", "lang": "en", "t": EN_T, "css": GITA_CSS, "theme_color": "#FFF8EE",
        "landing": gita_landing, "privacy": en_privacy, "terms": en_terms, "support": en_support,
        "what": "shows short narrated videos and readings of verses from the Bhagavad Gita, each linked to its source verse.",
        "advice": "The app is for reflection and study. It does not speak for any temple, sampradaya or teacher, and it is not a substitute for guidance from a qualified teacher or for medical, psychological, legal or financial advice.",
        "unlock": "video feed and every passage with its source verse",
        "prices": {"annual": "$39.99", "monthly": "$7.99"}, "trial": "7-day",
        "sources": "The Bhagavad Gita verses follow the 1882 English translation by Kashinath Trimbak Telang, published in The Sacred Books of the East and in the public domain. Each passage names its translator in the app.",
    },
    {
        "slug": "guanyin", "name": "觀音日課", "lang": "zh-Hant", "t": ZH_T, "css": GUANYIN_CSS, "theme_color": "#F6F2E8",
        "landing": guanyin_landing, "privacy": zh_privacy, "terms": zh_terms, "support": zh_support,
    },
    {
        "slug": "stoa", "name": "Stoa & Tao", "lang": "en", "t": EN_T, "css": STOA_CSS, "theme_color": "#151515",
        "landing": stoa_landing, "privacy": en_privacy, "terms": en_terms, "support": en_support,
        "what": "offers short daily readings from Marcus Aurelius, Epictetus, Seneca and the Tao Te Ching.",
        "advice": "The app is for reflection and study. It is not therapy and is not a substitute for medical, psychological, legal or financial advice. If you are struggling, please contact a qualified professional or a local helpline.",
        "unlock": "collection of passages and daily plans",
        "prices": {"annual": "$39.99", "weekly": "$5.99"},
        "sources": "Readings come from public-domain English translations of Marcus Aurelius, Epictetus, Seneca and the Tao Te Ching (James Legge). Each passage names its translator in the app.",
    },
    {
        "slug": "parsha", "name": "Parsha Daily", "lang": "en", "t": EN_T, "css": PARSHA_CSS, "theme_color": "#F7F6F0",
        "landing": parsha_landing, "privacy": en_privacy, "terms": en_terms, "support": en_support,
        "what": "presents the weekly Torah portion in Hebrew and English as short daily readings.",
        "review": "Notes and retellings are prepared with the help of AI tools and go through AI editorial review that cites its sources. They are not reviewed or endorsed by a rabbi, teacher or other religious authority, and they may contain mistakes.",
        "advice": "The app is for study and reflection. It does not speak for any synagogue, movement or rabbi, and it is not a source of halachic rulings. For guidance, please consult a qualified rabbi or teacher.",
        "free": "Without a subscription you can read this week’s passage and one short passage a day from the library.",
        "fix": "Corrections go back through the same AI editorial review, and we check the cited source before changing the text.",
        "unlock": "passage library and plan",
        "prices": {"annual": "$49.99", "monthly": "$7.99"}, "trial": "7-day",
        "sources": "English from the Jewish Publication Society of America translation (JPS 1917) and Hebrew from the Westminster Leningrad Codex, both public domain. The weekly portion schedule is adapted from Hebcal.com under CC BY 4.0. Each passage names its source in the app.",
    },
    {
        "slug": "chengyu", "name": "Chengyu Tales 成语故事", "lang": "en", "t": EN_T, "css": CHENGYU_CSS, "theme_color": "#FFF4D9",
        "landing": chengyu_landing, "privacy": en_privacy, "terms": en_terms, "support": en_support,
        "what": "shares short Chinese idiom stories for parents to read with their children, in Chinese and English with pinyin and the classical source.",
        "review": "Stories are written with the help of AI tools and go through AI editorial review that cites its sources. They are not reviewed or endorsed by a teacher or scholar, and they may contain mistakes.",
        "advice": "The app is for families to enjoy stories and language together. It is not a formal course or a substitute for a teacher.",
        "free": "Without a subscription you can read the daily story.",
        "fix": "Corrections go back through the same AI editorial review, and we check the cited classical source before changing the story.",
        "unlock": "story library",
        "prices": {"annual": "$49.99", "monthly": "$7.99"}, "trial": "7-day",
        "children": "Chengyu Tales is made for parents to use with their children and is rated 4+. It does not ask for or collect personal information from anyone, children included: there are no accounts, ads, analytics or tracking. Subscriptions are bought by the Apple account holder through Apple, and the app shows parents the price and terms before any purchase. If you believe a child has sent us personal information, for example by email, contact us and we will delete it.",
        "sources": "Each idiom names its classical source, such as Han Feizi or Zhuangzi. The classical texts are public domain; translations and retellings are written for Chengyu Tales.",
    },
    {
        "slug": "gospel", "name": "Gospel Shorts", "lang": "en", "t": EN_T, "css": gospel.CSS, "theme_color": "#FAF5E9",
        "effective": "1 January 2027", "art_alt": "Painting of a bearded man handing bread to a kneeling girl by the light of an oil lamp",
        "landing": lambda app: gospel.landing(app, page), "privacy": lambda app: gospel.privacy(app, page, PUB, MAIL),
        "terms": en_terms, "support": lambda app: gospel.support(app, page, MAIL),
        "what": "offers passages from the Gospels and the mysteries of the rosary to read, and short narrated videos of them.",
        "review": "The art is AI-generated, and the videos use AI-generated voice and background sound. Passages go through AI editorial review with sources cited. They are not reviewed or endorsed by a priest, teacher or other religious authority, and they may contain mistakes.",
        "advice": "The app is for prayer, reading and reflection. It is independent of the Catholic Church and does not speak for it. For guidance, please speak with a priest or a qualified teacher.",
        "free": "Without a subscription you can read every passage and watch one video a day.",
        "unlock": "narrated library of Gospel and rosary videos",
        "prices": {"annual": "$39.99", "monthly": "$7.99"}, "trial": "7-day",
        "sources": "The Douay-Rheims Bible, revised by Richard Challoner. Its wording differs from what you hear at Mass. We added the headings and marked omitted verses with […].",
    },
]

NOT_FOUND = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page not found</title><style>body{font:17px/1.6 -apple-system,sans-serif;max-width:30rem;margin:15vh auto;padding:0 20px}</style></head>
<body><h1>Page not found</h1><p><a href="/">Back to the apps</a></p></body></html>
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main():
    strict = "--strict" in sys.argv
    leftovers = [k for k, v in SITE.items() if re.search(r"\{\{.*\}\}", v)]
    if leftovers:
        msg = "site.json still has placeholders: " + ", ".join(leftovers)
        if strict:
            sys.exit("error: " + msg)
        print("warning: " + msg)

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "assets", DIST / "assets")
    write(DIST / "index.html", home({app["slug"] for app in APPS}, PUB, EMAIL))
    write(DIST / "404.html", NOT_FOUND)
    write(DIST / ".nojekyll", "")
    write(DIST / "CNAME", "sheungstudios.com\n")
    for app in APPS:
        base = DIST / app["slug"]
        write(base / "index.html", app["landing"](app))
        write(base / "privacy" / "index.html", app["privacy"](app))
        write(base / "terms" / "index.html", app["terms"](app))
        write(base / "support" / "index.html", app["support"](app))
    print(f"built {len(APPS)} apps into {DIST}")


if __name__ == "__main__":
    main()
