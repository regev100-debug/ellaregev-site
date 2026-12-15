# Campaign: "השיחה שכדאי לעשות עם ההורים" (`parents_talk`)

Organic test, 3–27 Jan 2027, before any paid campaign. Posts live in `content/social/plan.yml` (queue, `campaign: parents_talk`).

**Goal:** find the hook, call to action and format that get the most clicks per 1,000 views, and build the
page-engagement and site-visitor audiences that the paid campaign will use.

**Audience:** adult children worried about an ageing parent (Jerusalem area). Wording stays general
("הורים", "ההורה שלכם"), never implies the reader's own age, health or situation, so winning posts can be reused as ads.

## Test plan (change one thing at a time)

| Post | Date | Variable | Variant | Link |
|---|---|---|---|---|
| pt1_when | Sun 3 Jan | hook | question | /epoa-check.html |
| pt2_questions | Wed 6 Jan | hook | checklist | /epoa-check.html |
| pt3_control | Sun 10 Jan | hook | reframe ("שליטה, לא חולשה") | /epoa-check.html |
| pt4_video | Wed 13 Jan | hook | 30-second video of Ella | /epoa-check.html |
| pt5_open_talk | Sun 17 Jan | CTA | read the guide | /epoa-for-parents.html |
| pt6_who_drafts | Wed 20 Jan | CTA | book a consultation | /contact.html |
| pt7_steps_carousel | Sun 24 Jan | format | carousel (5 images) | /epoa-check.html |
| pt8_too_late | Wed 27 Jan | format | single image | /epoa-check.html |

Weeks 1–2 hold the CTA (self-check) and format (single image) fixed. Posts 5–8 are `provisional`: after the
week-2 report, rewrite their opening in the winning hook style and send them for approval again.
Every post ends with a share prompt ("שלחו לאחים"), because shares are free reach.

## Measurement (weekly report, `tools/social/REPORT.md`)

- **Primary:** link clicks per 1,000 views, per post (`utm_content` = slug). Baseline from new_site: ~9. Target: 15+.
- **Self-check completions:** not tracked yet. Needs a `check_complete` event in `static/assets/js/check.js`
  (a site change, which triggers a Netlify build). Without it, use sessions on /epoa-check.html.
- **Also:** shares, new followers, leads (form, WhatsApp, calls).

**Ready for paid when:** one hook and one format clearly win; completions are tracked; the page-engagement
audience is a few hundred people.

## Video script for pt4 (Ella to camera, ~30 seconds)

> שלום, אני עו״ד אלה רגב.
> משפחות רבות מגיעות אליי "רגע אחרי".
> ייפוי כוח מתמשך אפשר לערוך רק כל עוד האדם כשיר ומבין את משמעות המסמך.
> כשמחכים, הדרך שנשארת היא לרוב הליך למינוי אפוטרופוס בבית המשפט, ואז בית המשפט מחליט, ולא ההורה.
> בייפוי כוח מתמשך ההורה קובע בעצמו מי יחליט בשבילו ואיך.
> לא בטוחים אם זה הזמן? באתר יש בדיקה של 2 דקות.

Film vertical (9:16) or 4:5, good light, quiet room, subtitles burned in (most people watch muted).
Every line comes from /epoa-for-parents.html and /enduring-poa.html. No promised outcomes, no client stories.
If the video isn't ready by Sun 10 Jan, swap pt4 and pt5 so the hook test still has three comparable posts.
