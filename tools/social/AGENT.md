# Social agent: Facebook posts for עו״ד אלה רגב

Runs twice a week (Sunday + Wednesday morning, Israel time) as a scheduled task.
Goal: one approved post per run on the business page **עו״ד אלה רגב - משרד עו״ד בתחום דיני המשפחה וגירושין**
(https://www.facebook.com/105442464507605), scheduled through Meta Business Suite.

**Nothing is ever published without explicit approval from BOTH ER and Ella**, given in the chat of the run.

## Run steps

1. **Repo.** Use `regev100-debug/ellaregev-site` (clone if missing). Read `content/social/plan.yml`.
2. **Find the next free slot first.** A slot is a Sunday or Wednesday, 09:30 Israel time, from today onward.
   It is taken if any `log` entry has that `scheduled_for` date, or if a post is already under Content → Scheduled
   in Meta Business Suite on that date (check in the built-in browser when it is available; otherwise use `log`).
   Take the first slot that is not taken. Never prepare a post for a taken slot, and never schedule two posts on one day.
   If the next free slot is more than 14 days away, stop quietly: nothing is needed this run.
   Then **pick the post** for that free slot:
   - If `queue` has items: take the first one. If it has `planned_for`, schedule it for that date and time (09:30)
     and only when that date is the next free slot. If the next free slot comes before it,
     fill that slot from `backlog` as below.
   - Campaign items (`campaign:`) follow their brief (e.g. `tools/social/campaign_parents_talk.md`). Items marked
     `provisional: true` must be re-checked against the brief's latest results before sending; `needs_video: true`
     needs Ella's clip, so ask ER for it, and if it isn't there, follow the brief's fallback.
     For `carousel:` items, render the cover plus one image per entry and attach them in order.
   - Otherwise draft a new post from the first `backlog` item whose slug is not in `log` in the last 8 weeks.
     Read the linked page's content file (`content/guides/*.md` or `content/practices/*.md`) and base every
     factual statement only on it. Write in Ella's voice, first person feminine, 80–160 words, plain Hebrew,
     3 short bullets, no legal advice for a specific case. Structure: hook (line 1), then the call to action and
     `{link}` on lines 2–3 (links at the end got 0 clicks in Dec 2026), then the body, then a share prompt.
3. **Link with tracking tags** (on its own line: where the text has `{link}`, replace it there; otherwise append it):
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
   - **Graphic onto ER's Mac first.** The browser runs on ER's Mac and can only attach a file from there.
     Send the PNG with SendUserFile (this gives a file_uuid), then copy it with `device_commit_files` to
     `~/Documents/ellaregev-social/{slug}.png` (ER's connected folder; confirm it with `get_device_info`).
     If that folder isn't connected, ask ER once to add it (Claude desktop app → "+" → Add folder) and continue
     without it. Clicking "הוספת תמונה/סרטון" opens the macOS file dialog, which the browser tools cannot drive:
     use computer use to pick the file if it is available; otherwise ask ER to choose
     `Documents/ellaregev-social/{slug}.png` in that dialog and reply "image added". Then check that exactly one image is attached.
   - Widen the pane first if the schedule section is cut off (`resize_window` 1280x900; reset to `desktop` afterwards).
   - Time fields are spinbuttons: focus them, then use the Up/Down arrow keys (typing digits does nothing). Check the
     values read back as the approved date/time, and that the timezone is Asia/Jerusalem.
   - Turn off "שיתוף בסטורי בפייסבוק" (Story share), which isn't part of the approved post. In the dialog choose
     "לא לשתף את הפוסט הזה" (this post only), never the all-posts option.
   - Dismiss any "schedule another post" or tip pop-ups, then confirm the post under Content → Scheduled.
   - **Order that works:** open a fresh composer and ask ER to attach the image *first*; then fill text, date/time
     and Story-off, verify, and schedule. Ask ER not to reload or press back: either clears the whole draft.
   - The browser pane holds only one draft: never open a second composer or navigate away before Meta shows
     "הפוסט שלך תוזמן" (your post was scheduled). If no confirmation appears, read the page for the dialog
     first; only then check Content → Scheduled (and expect to redo the draft if it isn't there).
   - Meta's floating AI bubble (bottom-left) can cover the centre of the "תזמון" (Schedule) button. Click a point
     where `document.elementFromPoint` returns the button (e.g. its right edge). Never click "פרסמי" (publish now).
   - Map click coordinates from page rects with `800 / innerWidth`; the pane size can change between turns.
   - After scheduling, close the "boost" pop-up without boosting.
9. **Record.** Move the item from `queue`/`backlog` to `log` with `{date, slug, scheduled_for}` and push to `main`
   (commit message `social: scheduled {slug}`). Social files are excluded from site builds (see netlify.toml),
   so this does not use Netlify credits.

## Graphic styles
- `wine`: topic posts (default) · `cream`: checklists / legal points · `photo` (`main` or `lecture`): office news, lectures.

## Guardrails
- Never publish immediately; always schedule, so there is time to cancel.
- Never send messages, reply to comments, boost posts, or spend money.
- Never paste anything into Facebook other than the approved text and graphic.
