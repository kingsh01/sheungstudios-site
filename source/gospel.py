"""Gospel Shorts pages that differ from the shared English ones in build.py.

Text follows docs/gospel/privacy-policy.md and docs/gospel/support.md in the app
repository. Terms come from the shared en_terms().
"""

CSS = """
:root{--bg:#FAF5E9;--surface:#F1E8D3;--text:#1E1B2E;--muted:#544A58;--accent:#1F3A7A;--accent-on:#FAF5E9;--link:#1F3A7A;--rule:#E0D5BC;
--radius:14px;--max:1060px;--body-size:17px;
--body-font:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
--display-font:Palatino,"Palatino Linotype","Book Antiqua",Georgia,serif;--display-weight:700;--display-tracking:-.01em;--display-case:none}
@media (prefers-color-scheme:dark){:root{--bg:#12142A;--surface:#1E2240;--text:#F5EDDA;--muted:#CFC4B0;--accent:#AFC1F5;--accent-on:#12142A;--link:#AFC1F5;--rule:#2F3454}}
"""

LANDING_CSS = """
.hero{padding:40px 0 64px}
.hero .wrap{display:grid;grid-template-columns:1.15fr .85fr;gap:56px;align-items:center}
.hero h1{font-family:var(--display-font);font-weight:700;font-size:clamp(2.5rem,6.2vw,4.1rem);line-height:1.06;margin:0 0 20px;letter-spacing:-.02em;text-wrap:balance}
.hero p.lede{font-size:1.2rem;color:var(--muted);max-width:33rem;margin:0 0 28px}
.soon{display:inline-block;background:var(--accent);color:var(--accent-on);border-radius:7px;padding:13px 20px;font-weight:600}
.art{margin:0}
.art img{width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;object-position:50% 12%;border-radius:var(--radius)}
.art figcaption{margin-top:12px;font-size:.9rem;color:var(--muted)}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:32px;padding:8px 0}
.cols h2,.note h2{font-family:var(--display-font);font-weight:700;font-size:1.4rem;line-height:1.25;margin:0 0 8px}
.cols p{margin:0;color:var(--muted)}
.note{margin-top:56px;padding-top:40px;border-top:1px solid var(--rule);display:grid;grid-template-columns:1fr 1fr;gap:40px 56px}
.note p,.note li{color:var(--muted)}
.note p{margin:0 0 12px}
.note ul{margin:0;padding-left:1.1em}
.note li{margin:6px 0}
@media (max-width:780px){.hero{padding:16px 0 40px}.hero .wrap,.cols,.note{grid-template-columns:1fr;gap:32px}}
"""

ICO = '<a href="https://ico.org.uk/make-a-complaint/">Information Commissioner’s Office</a>'


def landing(app, page):
    body = f"""
<section class="hero"><div class="wrap">
  <div class="fade">
    <h1>The Gospel and the rosary in short videos.</h1>
    <p class="lede">Watch a narrated passage, listen while you read, and pray with all four sets of mysteries.</p>
    <span class="soon">Coming soon to the App Store</span>
  </div>
  <figure class="art fade"><img src="../assets/home/gospel.webp" width="810" height="1440" alt="{app['art_alt']}"><figcaption>AI-generated art from the app</figcaption></figure>
</div></section>

<section class="wrap" aria-label="What the app does">
  <div class="cols">
    <div><h2>A free video each day</h2><p>From February 10 through March 28, 2027, it is the day’s Gospel on the US calendar. On other dates it rotates through the library.</p></div>
    <div><h2>Every passage free to read</h2><p>All the Gospel readings in the app and all four sets of rosary mysteries, with no subscription.</p></div>
    <div><h2>Listen while you read</h2><p>Listen mode plays the narration beside the text, for any video you can play.</p></div>
  </div>
  <div class="note">
    <div>
      <h2>Where it comes from</h2>
      <p>Scripture comes from the Douay-Rheims Bible, revised by Richard Challoner. Its wording differs from what you hear at Mass. We added the headings and marked omitted verses with […].</p>
      <p>The art is AI-generated. The videos use AI-generated voice and background sound. Passages go through AI editorial review with sources cited.</p>
      <p>Gospel Shorts is independent of the Catholic Church.</p>
    </div>
    <div>
      <h2>Pricing</h2>
      <ul>
        <li>Every passage and one video a day are free.</li>
        <li>The full narrated video library is $39.99 a year after a 7-day free trial, or $7.99 a month.</li>
        <li>Cancel any time in your Apple Account settings. Prices in your country are shown before you subscribe.</li>
      </ul>
    </div>
  </div>
</section>
"""
    return page(app, title="Gospel Shorts: Catholic Daily",
                desc="Short narrated videos of the Gospels and the rosary. Read every passage free and watch one video a day.",
                body=body, depth=0, extra_css=LANDING_CSS)


def privacy(app, page, PUB, MAIL):
    body = f"""
<article class="wrap prose">
<h1>Privacy Policy</h1>
<p class="meta">Gospel Shorts · Effective {app['effective']}</p>

<div class="callout">
<p><strong>The short version.</strong></p>
<ul>
<li>Gospel Shorts has no account, no ads, no reading or playback analytics and no cross-app tracking.</li>
<li>Your quiz answers, including any answer about your faith, stay on your iPhone.</li>
<li>Apple handles payment. Our subscription service, RevenueCat, keeps a record under an anonymous ID.</li>
<li>We do not sell your data.</li>
</ul>
</div>

<h2>Who we are</h2>
<p>Gospel Shorts is published by {PUB} (“Sheung Studios”, “we”, “us”). Contact us at {MAIL}.</p>

<h2>Data on your device</h2>
<p>The app stores your quiz answers, including faith background if you choose to answer, your reading plan, appearance and playback preferences, reminder settings and recent reminder history. It also stores the days you completed a passage. The app and its widget share a passage excerpt and reference, plan items and streak information on your device so the widget can show your progress. Gospel Shorts does not send your quiz answers, reading plan, reminders or streak to us or to our subscription provider.</p>
<p>Reminders are optional. iOS schedules them on your device. You can change them in About, or turn off notifications for Gospel Shorts in iOS Settings. Scripture and videos are bundled with the app, which does not need your microphone or camera.</p>
<p>Deleting the app removes the app and its local data.</p>

<h2>Subscriptions</h2>
<p>Apple processes payments and manages trials, billing, renewals and cancellations through your Apple Account. We receive no payment card details.</p>
<p>The app uses RevenueCat, Inc. as our service provider to verify subscription access, restore purchases and report subscription activity. RevenueCat’s software creates a random, anonymous ID for your installation. It receives:</p>
<ul>
<li>that ID;</li>
<li>technical details such as device model, iOS version, preferred languages, App Store country, and app and software versions;</li>
<li>Apple receipts or signed transactions, when available.</li>
</ul>
<p>RevenueCat records when the app first and most recently connects to its service. It can estimate your country from your IP address and then discards the address. See the <a href="https://www.revenuecat.com/privacy">RevenueCat privacy policy</a>.</p>
<p>We require third parties that receive user data from Gospel Shorts to protect it at least as well as this policy and Apple’s App Review Guidelines require. We do not sell user data or use it for tracking or advertising.</p>

<h2>Support email</h2>
<p>When you email us, we keep your email address, your messages and attachments, and our replies so we can handle your request. You can ask us to delete this correspondence, and we will unless the law requires us to keep it.</p>

<h2>How long records are kept</h2>
<p>Purchase records are kept while your subscription is active and afterwards for as long as needed for tax, accounting and legal requirements. Apple keeps its own purchase records.</p>

<h2>Deleting your data</h2>
<p>To ask for deletion of your data held by RevenueCat, email {MAIL} and say you use Gospel Shorts. If you made a purchase, include the approximate date and the Apple order ID from your receipt email. You can also find order IDs at <a href="https://reportaproblem.apple.com/">reportaproblem.apple.com</a>. We use the order ID to find your record, because your email address and purchase date alone do not identify it. We may ask for more details to verify the request.</p>
<p>Using the app or restoring purchases after deletion can create a RevenueCat record again.</p>

<h2>If you are in the EEA, UK or Switzerland</h2>
<p>{PUB} is the controller of the personal data described in this policy. Our postal address is 5652 Gleneagles Drive, Plano, TX 75093, United States.</p>
<p>We use personal data on these legal bases:</p>
<ul>
<li><strong>Verifying and restoring your subscription:</strong> to perform our contract with you.</li>
<li><strong>Reporting subscription activity, including by country:</strong> our legitimate interest in running and improving the app.</li>
<li><strong>Answering support email and deletion requests:</strong> our legitimate interest in helping you and, for requests about your rights, our legal obligations.</li>
</ul>
<p>You can ask us for a copy of your data, or to correct it, delete it, restrict how we use it, or send it in a portable format where that right applies. You can also object to our use of data based on legitimate interests. We make no automated decisions about you that have legal or similarly significant effects.</p>
<p>Email {MAIL} to use these rights. It is free, and we reply within one month. The law lets us extend this for complex requests, and we will tell you if we do.</p>
<p>RevenueCat and Sheung Studios process data in the United States. Where UK or EEA law applies, transfers rely on appropriate safeguards such as standard contractual clauses.</p>
<p>You can complain to the data protection authority where you live or work. In the UK, this is the {ICO}.</p>

<h2>Children</h2>
<p>Gospel Shorts is not directed at children under 13, and we do not knowingly collect personal information from them.</p>

<h2>Changes</h2>
<p>If we change this policy, we will update this page and the date above. If a change is significant, we will also tell you in the app.</p>
</article>
"""
    return page(app, title="Privacy Policy · Gospel Shorts", desc="How Gospel Shorts handles your information.",
                body=body, depth=1, current="privacy/")


def support(app, page, MAIL):
    qs = [
        ("What is free?", "All passage text. Close the subscription screen and choose Read the passage on any card, even if its video is locked. One video is also free each day, based on your local date."),
        ("Which video is free today?", "From February 10 through March 28, 2027, it is the day’s Gospel. The daily Gospel follows the US calendar everywhere, so some feast dates may differ from yours. On other dates the free video rotates through the library."),
        ("What does a subscription include?", "The full narrated library of Gospel and rosary videos. In the US it costs $39.99 a year after a 7-day free trial for eligible customers, or $7.99 a month with no trial. Prices vary by country, and the subscription screen shows yours."),
        ("How do I restore my subscription?", "Use the Apple Account you bought it with, then tap Restore purchases on the subscription screen or in About. Gospel Shorts has no separate sign-in."),
        ("How do I cancel?", "On your iPhone, open Settings, tap your name, then Subscriptions, then Gospel Shorts, and tap Cancel Subscription. Cancel at least 24 hours before the renewal date to avoid the next charge. Deleting the app does not cancel it."),
        ("Can I get a refund?", 'Apple handles billing and refunds. Request one at <a href="https://reportaproblem.apple.com/">reportaproblem.apple.com</a>.'),
        ("How do I change or stop reminders?", "Change them in About, or turn them off in your iPhone’s notification settings. Open the app now and then to keep them going."),
        ("Which Bible do you use?", app["sources"]),
        ("Is the art AI-generated?", "Yes. The videos also use AI-generated voice and background sound."),
        ("I found a mistake in a passage or picture.", "Please email us with the date or Scripture reference and what looks wrong. We check the cited source before correcting the text."),
        ("Where is the app available?", "In English in 130 countries and regions. It is not available in mainland China."),
        ("What data do you collect?", 'Very little. See the <a href="../privacy/">Privacy Policy</a>.'),
    ]
    items = "\n".join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary>\n<p>{a}</p></details>' for i, (q, a) in enumerate(qs))
    body = f"""
<article class="wrap prose faq">
<h1>Support</h1>
<p class="meta">Email {MAIL} with your app version and a short description of the problem.</p>
{items}
</article>
"""
    return page(app, title="Support · Gospel Shorts", desc="Help with Gospel Shorts.", body=body, depth=1, current="support/")
