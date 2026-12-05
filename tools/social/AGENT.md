# Social agent: Facebook posts for עו״ד אלה רגב

Runs twice a week (Sunday + Wednesday morning, Israel time) as a scheduled task.
Goal: one approved post per run on the business page **עו״ד אלה רגב - משרד עו״ד בתחום דיני המשפחה וגירושין**
(https://www.facebook.com/105442464507605), scheduled through Meta Business Suite.

**Nothing is ever published without explicit approval from BOTH ER and Ella**, given in the chat of the run.

## Run steps

1. **Repo.** Use `regev100-debug/ellaregev-site` (clone if missing). Read `content/social/plan.yml`.
2. **Pick the post.**
   - If `queue` has items: take the first one.
   - Otherwise draft a new post from the first `backlog` item whose slug is not in `log` in the last 8 weeks.
     Read the linked page's content file (`content/guides/*.md` or `content/practices/*.md`) and base every
     factual statement only on it. Write in Ella's voice, first person feminine, 80–160 words, plain Hebrew,
     3 short bullets, no legal advice for a specific case, end with the link line.
3. **Link with tracking tags** (append to the post text, on its own line):
   `https://ellaregev.co.il{link}?utm_source=facebook&utm_medium=social&utm_campaign=fb_posts&utm_content={slug}`
4. **Graphic.** `pip install playwright pyyaml && playwright install chromium` if needed, then
   `python3 tools/social/render.py --style … --kicker … --title … --points "a|b|c" --out /tmp/{slug}.png`
   (title ≤ 45 characters, 3 points ≤ 40 characters each). Look at the PNG before sending.
5. **Compliance check** (fix before sending; list anything uncertain in the preview):
   - Israel Bar advertising rules: no promise of results, no "best/leading/#1", no comparison with other lawyers,
     no client names or identifying details, testimonials only if real and consented.
   - Facts match the site's guides; dates/fees only if they appear there. Mark `needs_legal_review` items.
   - Meta ad/content rules: nothing that implies knowledge of the reader's personal situation
     ("going through a divorce?" aimed at "you" is fine as a general question; never "we know you…").
   - No personal data of anyone; no health/financial details of real people.
6. **Preview to ER** (SendUserMessage + SendUserFile): post text with the link, the graphic, proposed date/time
   (next Sun or Wed, 09:30 Israel time), and the compliance notes. Ask ER to share it with Ella and reply
   **"approved by both"**, or with edits.
7. **Wait for the reply in this chat.**
   - Edits: apply, re-render if needed, send again.
   - "approved by both" (or clearly equivalent, mentioning Ella's approval): go to 8.
   - Only ER approved: remind that Ella's approval is also required; do not schedule.
   - No reply: do nothing more. The post stays first in `queue` for the next run.
8. **Schedule** in the built-in browser on ER's computer (load the `built-in-browser` skill first):
   business.facebook.com → the page above → Create post → paste text → upload the graphic
   → Schedule (date/time from the preview) → confirm. Take a screenshot of the scheduled post and send it.
   If not signed in, a CAPTCHA appears, or anything unexpected: stop and ask ER. Never change page settings.
9. **Record.** Move the item from `queue`/`backlog` to `log` with `{date, slug, scheduled_for}` and push to `main`
   (commit message `social: scheduled {slug}`). Social files are excluded from site builds (see netlify.toml),
   so this does not use Netlify credits.

## Graphic styles
- `wine`: topic posts (default) · `cream`: checklists / legal points · `photo` (`main` or `lecture`): office news, lectures.

## Guardrails
- Never publish immediately; always schedule, so there is time to cancel.
- Never send messages, reply to comments, boost posts, or spend money.
- Never paste anything into Facebook other than the approved text and graphic.
