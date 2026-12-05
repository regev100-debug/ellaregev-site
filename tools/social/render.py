"""Render a branded 1080x1350 Facebook/Instagram post graphic for עו״ד אלה רגב.

Usage:
  python3 tools/social/render.py --title "..." [--kicker "..."] [--points "a|b|c"]
                                 [--style wine|cream|photo] [--photo lecture|main] --out out.png

Styles
  wine   burgundy background, white headline (default; best for topic posts)
  cream  light background, burgundy headline (good for checklists / FAQs)
  photo  Ella's portrait on the side + headline (good for office news, lectures)

Uses the site's own Assistant font files and colours, so graphics match ellaregev.co.il.
Requires: pip install playwright && playwright install chromium
"""
import argparse, asyncio, base64, html, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
FONTS = ROOT / "static/assets/fonts"
IMG = ROOT / "static/assets/img"

def b64(p):
    return base64.b64encode(pathlib.Path(p).read_bytes()).decode()

def font_css():
    out = []
    for w in (400, 600, 700):
        for sub in ("hebrew", "latin"):
            f = FONTS / f"assistant-{sub}-{w}-normal.woff2"
            out.append(f"@font-face{{font-family:A;font-weight:{w};src:url(data:font/woff2;base64,{b64(f)}) format('woff2')}}")
    return "\n".join(out)

def page(title, kicker, points, style, photo):
    e = html.escape
    pts = "".join(f"<li>{e(p.strip())}</li>" for p in points if p.strip())
    photo_html = ""
    if style == "photo":
        src = IMG / ("ella-regev-lecture.jpg" if photo == "lecture" else "ella-regev.jpg")
        photo_html = f'<div class="ph"><img src="data:image/jpeg;base64,{b64(src)}"></div>'
    bg, fg, acc, sub = {
        "wine":  ("#7a1f35", "#ffffff", "#d9b98a", "#f4e7ea"),
        "cream": ("#fbf8f3", "#7a1f35", "#a8834f", "#3b3438"),
        "photo": ("#fbf8f3", "#7a1f35", "#a8834f", "#3b3438"),
    }[style]
    return f"""<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><style>
{font_css()}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;background:{bg};font-family:A,Arial,sans-serif;color:{fg};position:relative;overflow:hidden}}
.frame{{position:absolute;inset:44px;border:2px solid {acc};border-radius:36px;opacity:.55}}
.wrap{{position:absolute;inset:110px 110px 220px;display:flex;flex-direction:column;justify-content:center;gap:42px}}
.photo .wrap{{inset:110px 110px 220px 470px}}
.k{{font-weight:700;font-size:34px;letter-spacing:.02em;color:{acc};display:flex;align-items:center;gap:18px}}
.k:before{{content:"";width:64px;height:3px;background:{acc}}}
h1{{font-weight:700;font-size:{(66 if style=='photo' else 88) if len(title)<45 else (58 if style=='photo' else 74)}px;line-height:1.12}}
ul{{list-style:none;display:flex;flex-direction:column;gap:22px}}
li{{font-weight:600;font-size:{34 if style=='photo' else 40}px;line-height:1.3;color:{sub};padding-right:46px;position:relative}}
li:before{{content:"";position:absolute;right:0;top:.45em;width:18px;height:18px;border-radius:50%;background:{acc}}}
.ph{{position:absolute;left:96px;top:150px;width:330px;height:900px;border-radius:165px 165px 28px 28px;overflow:hidden;border:2px solid {acc}}}
.ph img{{width:100%;height:100%;object-fit:cover;object-position:top}}
.foot{{position:absolute;right:110px;left:110px;bottom:96px;display:flex;justify-content:space-between;align-items:center;font-size:32px}}
.foot b{{font-weight:700;font-size:38px}}
.foot span{{color:{acc};font-weight:600;direction:ltr}}
</style></head><body class="{style}"><div class="frame"></div>{photo_html}
<div class="wrap">{f'<p class="k">{e(kicker)}</p>' if kicker else ''}<h1>{e(title)}</h1>{f'<ul>{pts}</ul>' if pts else ''}</div>
<div class="foot"><b>עו״ד אלה רגב · עורכת דין ומגשרת</b><span>ellaregev.co.il</span></div>
</body></html>"""

async def render(args):
    from playwright.async_api import async_playwright
    doc = page(args.title, args.kicker, (args.points or "").split("|"), args.style, args.photo)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        await pg.set_content(doc)
        await pg.evaluate("document.fonts.ready")
        await pg.wait_for_timeout(200)
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        await pg.screenshot(path=args.out, type="png")
        await b.close()
    print(args.out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", required=True)
    ap.add_argument("--kicker", default="")
    ap.add_argument("--points", default="")
    ap.add_argument("--style", default="wine", choices=["wine", "cream", "photo"])
    ap.add_argument("--photo", default="main", choices=["main", "lecture"])
    ap.add_argument("--out", required=True)
    asyncio.run(render(ap.parse_args()))
