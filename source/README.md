# App websites

Static sites for Gita Shorts, 觀音日課 and Stoa & Tao: a landing page plus the Privacy Policy, Terms of Use and Support pages the App Store and the apps need.

## Build
1. Fill in `site.json` (publisher name as shown on the App Store, public contact email).
2. `python3 build.py --strict` writes `dist/`. Upload `dist/` to any static host.

All links are relative, so the same `dist/` works at a domain root or any sub-path. No cookies, no analytics, no third-party fonts or scripts.

## URLs (domain: sheungstudios.com)
| App | Landing (Marketing URL) | Privacy Policy URL | Terms of Use URL | Support URL |
|---|---|---|---|---|
| Gita Shorts | https://sheungstudios.com/gita/ | https://sheungstudios.com/gita/privacy/ | https://sheungstudios.com/gita/terms/ | https://sheungstudios.com/gita/support/ |
| 觀音日課 | https://sheungstudios.com/guanyin/ | https://sheungstudios.com/guanyin/privacy/ | https://sheungstudios.com/guanyin/terms/ | https://sheungstudios.com/guanyin/support/ |
| Stoa & Tao | https://sheungstudios.com/stoa/ | https://sheungstudios.com/stoa/privacy/ | https://sheungstudios.com/stoa/terms/ | https://sheungstudios.com/stoa/support/ |

In the apps these go into `legal.termsURL`, `legal.privacyURL`, `legal.supportURL` in each `Brand/brand.json` (or the `*_TERMS_URL` / `*_PRIVACY_URL` xcconfig overrides).

## What the policies assume (check before changing the apps)
- No accounts, no analytics, ads or attribution SDKs, no IDFA. RevenueCat is the only third-party SDK (anonymous app user ID, `deviceIdentifierCollectionMode: .manualOnly`).
- Quiz answers, plan, streak and reminder time stay on device; reminders are local notifications.
- Prices: Gita $39.99/yr (7-day trial) or $7.99/mo; Parsha Daily and Chengyu Tales $49.99/yr (7-day trial) or $7.99/mo; Stoa & Tao $39.99/yr (3-day trial) or $5.99/wk; 觀音日課 NT$1,490/yr (3-day trial) or NT$150/wk.

If any of this changes (an analytics SDK, accounts, push notifications, new prices), update the pages before shipping.

## Home page
`home.py` holds the home page (copy, styles, script). Its images and fonts are in `assets/home/`; the fonts are open licensed (OFL) and served from this site. An app in `HOME_APPS` gets links only once it has pages in `build.py`.

This repository is the source of truth. Publish by rebuilding and copying `dist/` over the repository root, then pushing `main`. Don't copy a `dist/` built from an older checkout: it would undo newer pages.
