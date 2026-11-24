# ellaregevlaw.co.il — new site: deploy guide

Static site: plain HTML, CSS and a small JS file. No CMS, no database, no plugins to patch.
Measured on the home page in a local test (Lighthouse, mobile): Performance 99 · Accessibility 100 · SEO 100. Automated accessibility scan (axe-core): no WCAG A/AA violations on any page.

## Go-live checklist
| # | Item | Owner | Status |
|---|---|---|---|
| 1 | Portrait photo → `dist/assets/img/ella-regev.jpg` (≥800px wide) | Ella | open |
| 2 | Ella reviews all texts (practice pages, 8 guides, privacy, accessibility); Bar advertising rules | Ella | open |
| 2b | Ella approves `FEE_POLICY` wording, fills `OPENING_HOURS` and `ARRIVAL_NOTES` (parking, transit, building access) in `src/content.py` | Ella | open |
| 3 | Domain-based email; update `EMAIL` in `src/content.py` | ER | open |
| 4 | Confirm who holds the .co.il registration; get registrar access | ER | open |
| 5 | Netlify account → deploy `dist/` → enable Forms + email notification | ER (Claude can do it in the browser once you sign in) | open |
| 6 | DNS → Netlify; SSL issued; old URLs redirect (301) | ER | open |
| 7 | Meta Pixel ID, domain verification, GA4 ID, Search Console tag → `src/content.py` → rebuild/redeploy | ER | open |
| 8 | Search Console: submit sitemap; Google Business Profile claimed | ER | open |
| 9 | Facebook Page: website link + "Contact us" button with UTMs (see MARKETING-PLAYBOOK.md) | ER | open |
| 10 | Cancel old Webydo hosting only after 6 is confirmed | ER | open |

## Before go-live (must do)
1. **Portrait photo**: save Ella's photo as `dist/assets/img/ella-regev.jpg` (portrait, at least 800×1084 for sharp retina display).
   Until then the site shows an "ER" monogram in its place.
2. **Content review by Ella**: practice-area texts, privacy policy and accessibility statement. Check them against the Israel Bar Association advertising rules.
3. **Email**: move from Gmail to a domain address (e.g. `office@ellaregevlaw.co.il`) and update `EMAIL` in `src/content.py`.

## Recommended hosting: Netlify (free tier is enough)
- Global CDN, free SSL certificate, contact form handling built in (100 submissions/month free), deploy from a folder or from Git.
- Files already included: `_redirects` (301s from the old Webydo URLs + apex→www), `_headers` (security + caching), `netlify.toml`.

### Steps
1. Create a Netlify account → **Add new site → Deploy manually** → drag the `dist` folder in.
2. **Forms**: Site settings → Forms → enable form detection, then redeploy. Add an email notification to the office address.
3. **Domain**: Domain management → Add domain `ellaregev.co.il` (and `ellaregevlaw.co.il`).
4. **DNS** (at the .co.il registrar, or move DNS to Netlify DNS):
   - `www` → CNAME → `<your-site>.netlify.app`
   - apex `ellaregevlaw.co.il` → A record `75.2.60.5` (Netlify load balancer)
   - Keep the existing MX records if email is on the domain.
5. Wait for SSL to provision (minutes) → check https://ellaregev.co.il.

### Domain ownership (.co.il)
.co.il domains are registered through an ISOC-IL accredited registrar. Find out who holds the domain today (likely the old web vendor, Kidum Plus). Make sure the registrant is Ella / the office, and get registrar access or move it to a registrar you control. Do not let it expire during the move.

## After launch
- Google Search Console: verify the domain → submit `https://ellaregev.co.il/sitemap.xml` → request indexing of the home page.
- Google Business Profile: claim/verify, same name/address/phone as the site (NAP consistency), link to the site, ask clients for reviews.
- Cancel the Webydo/Kidum Plus hosting only after the new site is live and the redirects are confirmed.

## Editing content
- Practice pages, contact details, tracking IDs: `src/content.py`
- Guides (EPOA + wills cluster): `src/guides.py` — fees are marked "נכון ל-2026"; re-check each January.
- Rebuild: `python3 src/build.py` → regenerates `dist/`, then redeploy.
- New guide? Add it to `src/guides.py`, then regenerate share images: serve `dist/` on port 8765 (`python3 -m http.server 8765 -d dist`) and run `python3 src/og_pages.py`, then `python3 src/build.py` again.

## Site map (v2)
- 8 practice pages, with **EPOA** and **Wills** as expanded pillar pages
- `guides.html` + 8 guides (4 EPOA, 4 wills), with Article/FAQ structured data, per-page share images, and share buttons
- `lp-epoa.html`, `lp-wills.html`: landing pages for paid social (noindex; canonical points to the pillar page)
- Consent banner + Meta Pixel + GA4: dormant until IDs are set
- `epoa-check.html`: 6-question self-check (runs in the browser, stores nothing); linked from EPOA pages and `lp-epoa`
- "Your first meeting" section (contact, about, landing pages) + getting-there block on contact
- Security headers in `_headers`: Content-Security-Policy (allows Meta Pixel + GA4 only), COOP, HSTS. No inline scripts on any page
