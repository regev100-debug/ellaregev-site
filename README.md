# ellaregev.co.il

Static site for עו״ד אלה רגב. Content is edited in **Decap CMS** at `https://ellaregev.co.il/admin/`; every published edit is a commit to this repository, and Netlify rebuilds the site (~1 minute).

## Layout
| Path | What |
|---|---|
| `content/guides/*.md` | Articles (editable, new ones can be added in the CMS) |
| `content/practices/*.md` | The 8 practice-area pages (text editable; pages fixed) |
| `content/pages/about.md` | About page |
| `content/settings/office.yml` | Phones, address, hours, photos, fee wording, "lawyer since" |
| `content/settings/lectures.yml`, `testimonials.yml`, `home.yml` | Lectures page, thank-you letters, home FAQ |
| `content/settings/tracking.yml` | **Locked** (not in CMS): domain, Meta Pixel, GA4, verification tags |
| `src/build.py` | Templates, SEO/schema, redirects, headers (locked) |
| `src/content.py` | Loads and validates `content/`; a broken file fails the build and the live site stays as it was |
| `static/` | CSS, JS, fonts, images, `admin/` (Decap) — copied to `dist/` |

`[שנים]` in any text = live years of experience (from `lawyer_since`).

## Build locally
```
pip install -r requirements.txt
python3 src/build.py            # -> dist/
python3 -m http.server 8765 -d dist
```
Edit locally with the CMS: run `npx decap-server` in the repo root, open `http://localhost:8765/admin/` (uses `local_backend`).

Share images for new pages: serve `dist` on :8765, `python3 src/og_pages.py`, copy `dist/assets/img/og/*` into `static/assets/img/og/`, commit. Pages without one use the default image.

## Netlify
Build command and publish folder are in `netlify.toml`. Each production deploy (each CMS "publish") uses 15 credits; the free plan has 300/month. Drafts/previews are free.

## AI discovery (GEO)

- `robots.txt` explicitly allows search, assistant, ads and training crawlers (owner decision 16.12.2026).
- `llms.txt` is generated from published content only (experimental convention).
- Structured data: Person `/#ella` (credentials, membership), LegalService `/#office` (offer catalog), Service `<page>#service` ↔ Article `<guide>#article`.
- Meta Pixel is not loaded on pages listed in `NO_PIXEL` (src/build.py).
