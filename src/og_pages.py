"""Render a 1200x630 share image per page (Facebook/WhatsApp previews). Needs Chrome + playwright.
Run after build.py while dist/ is served on :8765, then run build.py again so pages reference the images."""
import asyncio, os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
from content import PRACTICES
from guides import GUIDES, CLUSTERS
from playwright.async_api import async_playwright
OUT = os.path.join(os.path.dirname(__file__), "..", "dist", "assets", "img", "og")
items = [(g["slug"], CLUSTERS[g["cluster"]]["name"], g["h1"]) for g in GUIDES]
items += [(p["slug"], "תחומי התמחות", p["h1"]) for p in PRACTICES]
items += [("lectures", "הרצאות לארגונים ומוסדות", "הרצאות על ייפוי כוח מתמשך וצוואות")]
items += [("guides", "מדריכים", "מדריכים: ייפוי כוח מתמשך, צוואות וירושות"), ("epoa-check", "בדיקה של 2 דקות", "האם ההורה שלכם צריך ייפוי כוח מתמשך?")]
TPL = '''<html><head><meta charset="utf-8"><style>
@font-face{font-family:F;src:url(http://localhost:8765/assets/fonts/frank-ruhl-libre-hebrew-700-normal.woff2)}
@font-face{font-family:A;src:url(http://localhost:8765/assets/fonts/assistant-hebrew-700-normal.woff2)}
body{margin:0;width:1200px;height:630px;background:#fbf8f3;position:relative;overflow:hidden;font-family:A}
.bar{position:absolute;left:0;top:0;bottom:0;width:28px;background:#7a1f35}
.arc{position:absolute;left:-260px;bottom:-300px;width:640px;height:640px;border-radius:50%;border:2px solid #a8834f;opacity:.5}
.t{position:absolute;right:80px;left:120px;top:90px;bottom:80px;display:flex;flex-direction:column;justify-content:space-between;text-align:right}
.k{font-size:30px;color:#7a1f35;font-weight:700}
h1{font-family:F;font-size:64px;line-height:1.15;color:#1f1a1d;margin:18px 0 0}
.f{display:flex;align-items:center;gap:18px;justify-content:flex-start;font-size:30px;color:#3b3438}
.m{width:64px;height:64px;border-radius:50%;background:#7a1f35;color:#fff;font:700 26px Georgia;display:grid;place-items:center}
</style></head><body><div class="bar"></div><div class="arc"></div>
<div class="t" dir="rtl"><div><div class="k">{k}</div><h1>{h}</h1></div>
<div class="f"><div class="m">ER</div><div>עו״ד אלה רגב · עורכת דין ומגשרת · ירושלים</div></div></div></body></html>'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1200, "height": 630})
        for slug, k, h in items:
            await pg.set_content(TPL.replace("{k}", html.escape(k)).replace("{h}", html.escape(h)))
            await pg.wait_for_timeout(250)
            await pg.screenshot(path=os.path.join(OUT, slug + ".jpg"), type="jpeg", quality=84)
        await b.close()
    print("og images:", len(items))
asyncio.run(main())
