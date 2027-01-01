"""The sheungstudios.com home page. build.py calls home(slugs, publisher, email).

An app listed here without pages in build.py (a slug missing from `slugs`) is
still shown, but gets no links until its pages exist.
"""
import html
import json

TITLE = "Sheung Studios"
DESC = "iPhone apps for the Gita, the Torah, the Gospels, Buddhist sutras, the Stoics and Chinese idioms. Something short to read, hear or watch every day."
URL = "https://sheungstudios.com/"

# slug, name, language of the name, extra name in Chinese, line, what is free, status, image position
HOME_APPS = [
    ("gita", "Gita Shorts", "", "", "A verse of the Bhagavad Gita each day, told as a short narrated video.", "one verse a day", "Coming soon", "46% 30%"),
    ("parsha", "Parsha Daily", "", "", "The weekly Torah portion in Hebrew and English, a little each day before Shabbat.", "this week’s passage and today’s reading", "Coming soon", "50% 20%"),
    ("chengyu", "Chengyu Tales", "", "成语故事", "Chinese idiom stories to share with your child, in Chinese and English with pinyin.", "one story a day", "Coming soon", "52% 30%"),
    ("gospel", "Gospel Shorts", "", "", "The day’s Gospel and the rosary, read aloud over paintings in a Baroque style.", "all the text and one video a day", "Coming soon", "40% 20%"),
    ("guanyin", "觀音日課", "zh-Hant", "", "Sutra passages and stories of Guanyin and Mazu, in Traditional Chinese.", "one passage a day", "Coming soon", "92% 30%"),
    ("stoa", "Stoa & Tao", "", "", "One short passage a day from the Stoics or the Tao Te Ching.", "one passage a day", "In the works", "45% 30%"),
]

MARK = '<svg class="mark" viewBox="0 0 26 26" aria-hidden="true"><path fill="currentColor" d="M1 6.5 8 3v17l-7 3.5zM9.5 3l7 3.5v17l-7-3.5zM18 6.5 25 3v17l-7 3.5z"/></svg>'

CSS = """
@font-face{font-family:"Bricolage Grotesque";src:url(assets/home/bricolage.woff2) format("woff2");font-weight:200 800;font-display:swap}
@font-face{font-family:"Hanken Grotesk";src:url(assets/home/hanken.woff2) format("woff2");font-weight:100 900;font-display:swap}
:root{color-scheme:light;--bg:#F3F5F4;--ink:#14211F;--pine:#173B34;--muted:#52605C;--rule:#D3DAD7;--accent:#1E7A66;
--gap:clamp(72px,9vw,128px);--ease:cubic-bezier(.16,1,.3,1);
--sans:"Hanken Grotesk","PingFang TC","Noto Sans TC",system-ui,sans-serif;--display:"Bricolage Grotesque","PingFang TC","Noto Sans TC",system-ui,sans-serif}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%;background:var(--bg)}
body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.5 var(--sans);-webkit-font-smoothing:antialiased}
img,svg{display:block}
h1,h2,h3,p,figure{margin:0}
h1,h2,.name{font-family:var(--display);font-weight:600}
h2{font-size:clamp(34px,4.2vw,56px);line-height:1.05;letter-spacing:-.03em;text-wrap:balance}
p{text-wrap:pretty}
a{color:inherit;text-underline-offset:.2em;text-decoration-thickness:1px}
a.t{display:inline-flex;align-items:center;min-height:44px}
:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
::selection{background:var(--pine);color:#fff}
.w{width:100%;max-width:1280px;margin:0 auto;padding-left:24px;padding-right:24px}
.skip{position:absolute;left:-9999px}
.skip:focus{left:16px;top:12px;background:#fff;padding:12px 16px;z-index:9}
.mark{width:26px;height:26px;flex:none}
.top{padding-top:20px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 24px}
.brand{display:inline-flex;align-items:center;gap:12px;min-height:44px;text-decoration:none;font-family:var(--display);font-weight:600;font-size:21px}
.brand .mark{color:var(--pine)}
.top nav{display:flex;gap:32px;font-size:17px}
.top nav a{text-decoration:none}
.hero{padding-top:clamp(40px,6vw,88px);padding-bottom:clamp(32px,4vw,56px);display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:24px 64px}
h1{flex:1 1 560px;max-width:800px;font-size:clamp(46px,6.4vw,92px);line-height:.98;letter-spacing:-.035em;text-wrap:balance}
.hero p{flex:0 1 380px;font-size:20px;line-height:1.45}
.strip{display:flex;gap:4px;height:600px;overflow:hidden}
.fold{position:relative;flex:1 1 0;min-width:0;padding:0;border:0;background:var(--pine);overflow:hidden;cursor:pointer;transition:flex-grow .55s var(--ease)}
.fold[aria-pressed=true]{flex-grow:3.4}
.fold:focus-visible{outline:3px solid #fff;outline-offset:-7px;box-shadow:inset 0 0 0 4px var(--ink)}
.fold .art{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.fold .ic{position:absolute;left:50%;bottom:20px;width:52px;height:52px;transform:translateX(-50%);border-radius:12px;box-shadow:0 4px 14px rgba(0,0,0,.35);transition:opacity .2s}
.fold[aria-pressed=true] .ic{opacity:0}
.cur{padding-top:24px;min-height:92px;display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:8px 40px}
.cur .name{font-size:32px;line-height:1.15;letter-spacing:-.02em}
.cur .line{flex:1 1 420px;font-size:19px}
.cur a{font-weight:600}
.cur [hidden]{display:none}
.apps{padding-top:var(--gap)}
.apps>p{margin:12px 0 40px;max-width:620px;font-size:19px}
.row{display:flex;flex-wrap:wrap;align-items:center;gap:20px 32px;padding:28px 0;border-top:1px solid var(--rule)}
.id{display:flex;align-items:center;gap:20px;flex:1 1 300px}
.id img{width:72px;height:72px;border-radius:16px;flex:none}
.id h3{font-family:var(--display);font-weight:600;font-size:26px;line-height:1.15;letter-spacing:-.01em}
.id h3 span{white-space:nowrap}
.id p{margin-top:6px;font-size:16px;color:var(--muted)}
.row>.line{flex:1.3 1 320px;font-size:19px;line-height:1.45}
.more{flex:1 1 250px;font-size:16px}
.more div{display:flex;gap:20px}
strong{font-weight:600}
.inside{margin-top:var(--gap);display:grid;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));gap:4px}
.inside>div{height:760px;overflow:hidden;color:#fff;padding:clamp(40px,5vw,72px) 24px 0;display:flex;flex-direction:column;align-items:center;gap:40px;text-align:center}
.inside .a{background:#1F5D58}.inside .b{background:#1C3A66}
.inside h2{max-width:440px;margin-bottom:10px;font-size:clamp(30px,3.2vw,44px);line-height:1.08;letter-spacing:-.02em}
.inside img{width:330px;max-width:86%;height:auto;border-radius:44px;border:8px solid #0F1514;flex:none}
.made{padding-top:var(--gap);display:flex;flex-wrap:wrap;gap:48px 72px}
.made figure{flex:1 1 340px;max-width:480px}
.made figure img{width:100%;height:auto;aspect-ratio:5/6;object-fit:cover;object-position:50% 0}
.made figcaption{margin-top:20px;font-size:17px}
.made figcaption span{color:var(--muted)}
.made>div{flex:1.3 1 400px;min-width:0}
.made h3{margin:28px 0 6px;font-size:21px;font-weight:600;line-height:1.35}
.made h2+h3{margin-top:32px}
.made>div p{max-width:560px}
footer{margin-top:var(--gap);background:var(--pine);color:#E4EDEA;padding:72px 0 40px;font-size:16px}
footer a:hover{color:#fff}
.help{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:20px 48px;padding-bottom:56px}
.help h2,.help a{color:#fff}.help a{font-size:20px}
.legal{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(150px,100%),1fr));gap:32px 24px}
.legal div{display:flex;flex-direction:column;align-items:flex-start}
.legal h3{margin:0 0 4px;font-size:17px;font-weight:600;color:#fff}
.legal a{color:#C5D6D0}
.end{padding-top:48px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 32px}
.end .brand,.end .mark{color:#fff}.end .brand{font-size:19px}
@media (hover:hover){.top a:hover,main a:hover{color:var(--accent)}.fold .art{transition:transform .9s var(--ease)}.fold:hover .art{transform:scale(1.03)}}
@media (max-width:700px){.strip{height:420px}.fold .ic{width:32px;height:32px;border-radius:8px;bottom:12px}.top nav{gap:16px}.made>div{flex-basis:100%}}
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
@media (prefers-reduced-motion:reduce){.fold,.fold .art,.fold .ic{transition:none}.fold:hover .art{transform:none}}
"""

JS = """
(function(){
var apps=JSON.parse(document.getElementById('apps-data').textContent),folds=[].slice.call(document.querySelectorAll('.fold'));
var name=document.querySelector('.cur .name'),line=document.querySelector('.cur .line'),link=document.querySelector('.cur a'),sel=0;
function pick(i){
if(i===sel)return;sel=i;var a=apps[i];
folds.forEach(function(f,n){f.setAttribute('aria-pressed',n===i)});
name.textContent=a.name;name.lang=a.lang||'en';line.textContent=a.line;
link.hidden=!a.href;if(a.href){link.href=a.href;link.textContent='See '+a.name}
}
folds.forEach(function(f,i){
f.addEventListener('click',function(){pick(i)});
f.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse')pick(i)});
});
})();
"""


def home(slugs, publisher, email):
    esc = html.escape
    folds, rows, legal, data = "", "", "", []
    for i, (slug, name, lang, extra, line, free, status, pos) in enumerate(HOME_APPS):
        live = slug in slugs
        at = f' lang="{lang}"' if lang else ""
        loading = "" if i == 0 else ' loading="lazy"'
        sizes = "(max-width:700px) 60vw, 50vw"
        folds += (f'<button type="button" class="fold" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{esc(name)}"{at}>'
                  f'<img class="art" src="assets/home/{slug}.webp" srcset="assets/home/{slug}-s.webp 480w, assets/home/{slug}.webp 810w" sizes="{sizes}" alt="" width="810" height="1440" style="object-position:{pos}">'
                  f'<img class="ic" src="assets/{slug}-icon.jpg" alt="" width="52" height="52"></button>\n')
        full = esc(name) + (f' <span lang="zh-Hans">{extra}</span>' if extra else "")
        links = (f'<div><a class="t" href="{slug}/" aria-label="{esc(name)} app page">App page</a>'
                 f'<a class="t" href="{slug}/support/" aria-label="{esc(name)} support">Support</a></div>') if live else ""
        rows += (f'<article class="row"><div class="id"><img src="assets/{slug}-icon.jpg" alt="" width="72" height="72"{loading}>'
                 f'<div><h3{at}>{full}</h3><p>{status}</p></div></div>\n'
                 f'<p class="line">{esc(line)}</p>\n<div class="more"><p><strong>Free:</strong> {esc(free)}</p>{links}</div></article>\n')
        if live:
            legal += f'<div><h3{at}>{esc(name)}</h3>' + "".join(
                f'<a class="t" href="{slug}/{p}/" aria-label="{esc(name)} {t.lower()}">{t}</a>'
                for p, t in (("privacy", "Privacy"), ("terms", "Terms"), ("support", "Support"))) + "</div>\n"
        data.append({"name": name, "lang": lang, "line": line, "href": f"{slug}/" if live else ""})
    first = data[0]
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{esc(DESC)}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{esc(DESC)}">
<meta property="og:image" content="{URL}assets/home/share.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F3F5F4">
<link rel="icon" type="image/svg+xml" href="assets/home/favicon.svg">
<link rel="apple-touch-icon" href="assets/home/touch.png">
<link rel="preload" href="assets/home/bricolage.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/home/hanken.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="w top"><a class="brand" href="./">{MARK}Sheung Studios</a>
<nav aria-label="Main"><a class="t" href="#apps">Apps</a><a class="t" href="#made">How they’re made</a><a class="t" href="#support">Support</a></nav></header>
<main id="main">
<section class="w hero"><h1>Old texts, a few minutes a day</h1>
<p>We make iPhone apps for the Gita, the Torah, the Gospels, Buddhist sutras, the Stoics and Chinese idioms. Each one gives you something short to read, hear or watch every day.</p></section>
<section aria-label="Our apps"><div class="strip">
{folds}</div>
<div class="w cur" aria-live="polite"><h2 class="name">{esc(first["name"])}</h2><p class="line">{esc(first["line"])}</p><a class="t" href="{first["href"]}">See {esc(first["name"])}</a></div></section>
<section id="apps" class="w apps"><h2>Six apps, each with something free every day</h2>
<p>A subscription opens the rest of an app’s library. Prices are shown in the app before you pay.</p>
{rows}</section>
<section class="inside" aria-label="Inside the apps">
<div class="a"><div><h2>Read along as the voice tells it</h2><p>Chengyu Tales, with pinyin over every character</p></div><img src="assets/home/ph-chengyu.webp" width="660" height="1434" loading="lazy" alt="Chengyu Tales showing a man leaning over a boat, with the story’s Chinese text and pinyin below"></div>
<div class="b"><div><h2>Listen while the words light up</h2><p>Parsha Daily, on the week of Shemot</p></div><img src="assets/home/ph-parsha.webp" width="660" height="1434" loading="lazy" alt="Parsha Daily playing the burning bush passage, with the spoken words highlighted"></div>
</section>
<section id="made" class="w made">
<figure><img src="assets/home/coat.webp" width="810" height="1440" loading="lazy" alt="Cut-paper picture of Joseph’s coat of many colours lying over a stone well at dusk"><figcaption>“And he made him a coat of many colours.”<br><span>Genesis 37:3, Jewish Publication Society, 1917. From Parsha Daily.</span></figcaption></figure>
<div><h2>How they’re made</h2>
<h3>The words come from published editions</h3><p>Scripture and classical passages come from public-domain editions and translations, and the app names which one. Stories that we retell name the text they come from.</p>
<h3>The pictures and voices are AI-generated</h3><p>We say so inside each app. Every app has its own art style, chosen for its tradition.</p>
<h3>Checked by AI, not by clergy</h3><p>Passages go through AI editorial review against cited sources. No rabbi, priest, monk or scholar has endorsed the apps, so please learn with a teacher too.</p>
<h3>No account, no ads, no tracking</h3><p>You don’t sign up, and your reading history stays on your phone.</p></div>
</section>
</main>
<footer id="support"><div class="w help"><h2>Need help with an app?</h2><a class="t" href="mailto:{email}">{email}</a></div>
<div class="w legal">
{legal}</div>
<div class="w end"><span class="brand">{MARK}Sheung Studios</span><span>© 2027 {publisher}</span></div></footer>
<script type="application/json" id="apps-data">{payload}</script>
<script>{JS}</script>
</body>
</html>
"""
