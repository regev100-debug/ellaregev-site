# Weekly results report: Facebook posts → site → leads

Runs every Thursday morning (Israel time) as a scheduled task. Purpose: help Ella refine her messages and posts
before moving to paid campaigns. The report is written in Hebrew, for Ella, short and practical.

## 1. Collect (last 7 days, plus 4-week totals for trend)

Use the built-in browser on ER's computer (load the `built-in-browser` skill first). Read only; change nothing.

| Source | Where | What |
|---|---|---|
| Facebook page | business.facebook.com → page 105442464507605 → Insights / Content (תוכן) | per post published in the period: date, first line, reach, views, reactions, comments, shares, link clicks; page followers (net new) |
| Google Analytics 4 | analytics.google.com → property ellaregev.co.il (G-8KC5F67YVM) → Reports → Acquisition → Traffic acquisition; add secondary dimension "Session manual ad content" (utm_content) and filter source = facebook | sessions, engaged sessions, avg engagement time per utm_content (= post slug); also total site sessions and top 5 pages |
| Self-check completions | GA4 → Reports → Engagement → Events → `self_check_complete`; add secondary dimension "Session manual ad content" (utm_content) | completions per post slug, plus the week's total (and sessions on /epoa-check.html, for the completion rate) |
| Leads | app.netlify.com → project ellaregev → Forms → contact + lecture → submissions in period | count only, and the utm_source / utm_content hidden fields. **Never copy names, phones, emails or message text into the report.** |
| Post log | `content/social/plan.yml` → `log` | which slug was scheduled when |

Note: GA4 and the Meta Pixel count only visitors who accepted cookies; Facebook's own numbers count everyone.
Say this once in the report so Ella isn't confused by the gap.

## 2. Analyse

- Per post: reach → link clicks (click rate) → site sessions → leads. Name the best and the weakest post and why
  (topic, opening line, graphic style, day/time).
- Compare with previous weeks from `content/social/metrics.yml` (append this week's numbers there, including
  `self_check_completions` per post and in total).
- **Campaign `parents_talk` (Jan 2027):** follow `tools/social/campaign_parents_talk.md`. Per post: link clicks per
  1,000 views and self-check completions. After week 2, name the winning hook so posts 5–8 can be rewritten.
- 2–3 concrete suggestions for the next posts: opening line, topic, format, call to action. Keep within Israel Bar
  advertising rules (no promises, no superlatives, no client details).
- **Ready for paid campaigns?** Track these signals and say which are met:
  - at least 8 posts published;
  - a topic with link-click rate ≥ 1.5% on 2+ posts;
  - at least 3 leads from Facebook (utm_source=facebook) in total;
  - business portfolio + domain verification done.
  When met, recommend the first campaign: that topic, ₪20–30/day, Jerusalem area, ages 45+, lead goal on the site.

## 3. Write (Hebrew, ≤ 300 words + one table)

Subject: `סיכום שבועי – פוסטים בפייסבוק והאתר | {DD.MM}–{DD.MM}`

1. שורה אחת: מה קרה השבוע.
2. Table: פוסט · תאריך · חשיפה · קליקים לאתר · ביקורים באתר · פניות.
3. מה עבד ומה פחות (2–3 bullets).
4. המלצות לפוסטים הבאים (2–3 bullets).
5. מוכנות לקמפיין ממומן: ✔/✘ per signal.
6. Footer: "הדוח הוכן אוטומטית. נתוני האתר נספרים רק אצל מבקרים שאישרו עוגיות."

If no post was published in the period, send a 3-line note with site traffic and leads only.

## 4. Send (only after approval in the run's chat)

Send ER the draft (subject + body) in the chat and ask: **"send?"**. Only after ER replies "send" (or asks for edits
and then approves), send one email via the Gmail connector from ER's account:
- To: ellaregevlaw@gmail.com and ellaregev7@gmail.com (Ella) · Cc: ER's own address (the connector account)
- Plain, readable HTML: the table as a real table, RTL (`dir="rtl"`).
If there is no reply, do not send. Append the numbers to `content/social/metrics.yml` either way and push to `main`
(`social: weekly metrics {date}`; social-only commits skip the site build).
