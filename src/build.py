# -*- coding: utf-8 -*-
"""Static site generator for ellaregev.co.il. Run: python3 src/build.py  -> writes into dist/
Content comes from content/ (edited in Decap CMS at /admin); static files from static/."""
import json, os, html, datetime, sys, shutil
sys.path.insert(0, os.path.dirname(__file__))
from content import *

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "dist")
STATIC = os.path.join(ROOT, "static")
TODAY = datetime.date.today().isoformat()
VER = os.environ.get("COMMIT_REF", "")[:8] or datetime.date.today().strftime("%Y%m%d")  # cache-buster

ICONS = {
 "rings": '<circle cx="9" cy="14" r="5.5"/><circle cx="15" cy="14" r="5.5"/><path d="M10.5 4.5h3l-1.5 2.5z"/>',
 "coins": '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v6c0 1.7 3.1 3 7 3s7-1.3 7-3V6"/><path d="M5 12v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6"/>',
 "family": '<circle cx="8" cy="6.5" r="2.5"/><circle cx="16" cy="6.5" r="2.5"/><circle cx="12" cy="12.5" r="2"/><path d="M3.5 20v-3.5A4.5 4.5 0 0 1 8 12h.5M20.5 20v-3.5A4.5 4.5 0 0 0 16 12h-.5M8.5 20v-1.5a3.5 3.5 0 0 1 7 0V20"/>',
 "home": '<path d="M3.5 11 12 4l8.5 7"/><path d="M5.5 9.5V20h13V9.5"/><path d="M10 20v-5.5h4V20"/>',
 "handshake": '<path d="m11 17 2 2a1.4 1.4 0 0 0 2-2"/><path d="m14 14 2.5 2.5a1.4 1.4 0 0 0 2-2l-3.9-3.9a2.8 2.8 0 0 0-4 0l-.9.9a1.4 1.4 0 1 1-2-2l2.8-2.8a5 5 0 0 1 6.1-.7l.5.3a3 3 0 0 0 2.1.4L21 6"/><path d="m21 3 1 11h-2M3 3 2 14l6.5 6.5a1.4 1.4 0 0 0 2-2M3 4h8"/>',
 "plane": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
 "scroll": '<path d="M8 21h11a2 2 0 0 0 2-2v-1H10v1a2 2 0 1 1-4 0V5a2 2 0 0 0-2-2 2 2 0 0 0-2 2v2h4"/><path d="M19 17V5a2 2 0 0 0-2-2H4"/><path d="M10 8h6M10 12h6"/>',
 "shield": '<path d="M12 21s-7.5-3.5-7.5-10V5L12 2.5 19.5 5v6C19.5 17.5 12 21 12 21z"/><path d="m8.8 11.8 2.2 2.2 4.4-4.6"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "scale": '<path d="M12 3v18M7 21h10M4 7h16M6 7l-3 7a3.5 3.5 0 0 0 6 0zM18 7l-3 7a3.5 3.5 0 0 0 6 0z"/>',
 "cap": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5"/>',
 "phone": '<path d="M5 3h3l2 5-2.5 1.5a11 11 0 0 0 5 5L14 12l5 2v3a2 2 0 0 1-2 2A15 15 0 0 1 3 5a2 2 0 0 1 2-2"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 "pin": '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
 "book": '<path d="M4 19.5V5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M8 7h7M8 11h5"/>',
 "share": '<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="m8.2 10.9 7.6-4.6M8.2 13.1l7.6 4.6"/>',
 "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3A4 4 0 0 0 13 5.3l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3A4 4 0 0 0 11 18.7l1-1"/>',
 "fax": '<path d="M7 8V3h10v5"/><rect x="3" y="8" width="18" height="9" rx="2"/><path d="M7 14h10v7H7z"/>',
}
def icon(k, cls=""):
    return f'<svg{(" class=%s" % cls) if cls else ""} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[k]}</svg>'

WA_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2a9.9 9.9 0 0 0-8.5 15l-1.4 5 5.2-1.4A9.9 9.9 0 1 0 12.04 2zm0 18.1a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3.1.8.8-3-.2-.3a8.2 8.2 0 1 1 7 3.8zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 2.9 2.9 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.6 11.6 0 0 0 4.4 3.9c1.6.7 2.3.8 3.1.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>'

LOGO = '''<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="23" fill="#7a1f35"/><circle cx="24" cy="24" r="19.5" fill="none" stroke="#a8834f" stroke-width="1"/><text x="24" y="30.5" text-anchor="middle" font-family="Assistant,Arial,sans-serif" font-size="17" font-weight="700" fill="#fff" letter-spacing="1">ER</text></svg>'''

NAV = [("index.html","דף הבית"),("about.html","אודות"),("practice-areas.html","תחומי התמחות"),("guides.html","מדריכים"),("lectures.html","הרצאות"),("testimonials.html","מכתבי תודה"),("contact.html","צור קשר")]

def esc(s): return html.escape(s, quote=True)

def _variants(src):
    """Generate 400w/800w JPEG + WebP copies of an uploaded photo into assets/img/gen/ (cached by file name)."""
    from PIL import Image, ImageOps
    name = os.path.splitext(os.path.basename(src))[0]
    gen = os.path.join(OUT, "assets/img/gen"); os.makedirs(gen, exist_ok=True)
    im = None
    for w, suf in ((400, "-400"), (800, "")):
        for ext in ("jpg", "webp"):
            dst = os.path.join(gen, f"{name}{suf}.{ext}")
            if os.path.exists(dst): continue
            if im is None:
                im = ImageOps.exif_transpose(Image.open(os.path.join(OUT, src))).convert("RGB")
                W, H = im.size; r = 400 / 542
                if W / H > r: nw = int(H * r); im = im.crop(((W - nw) // 2, 0, (W - nw) // 2 + nw, H))
                else: nh = int(W / r); im = im.crop((0, 0, W, nh))   # keep the top (face)
            im.resize((w, int(w * 542 / 400)), Image.LANCZOS).save(dst, quality=80 if ext == "jpg" else 78, optimize=True)
    return "assets/img/gen/" + name

def make_avatar():
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(os.path.join(OUT, PORTRAIT))).convert("RGB")
    W, H = im.size; s_ = int(W * 0.48); cx, cy = W // 2, int(H * 0.31)
    top = max(0, min(H - s_, cy - s_ // 2))
    os.makedirs(os.path.join(OUT, "assets/img/gen"), exist_ok=True)
    im.crop((cx - s_ // 2, top, cx - s_ // 2 + s_, top + s_)).resize((160, 160), Image.LANCZOS).save(os.path.join(OUT, AVATAR), quality=82, optimize=True)

def photo(src, alt, extra='loading="lazy"', sizes="(max-width: 900px) 80vw, 400px"):
    """Responsive portrait: WebP (400w/800w) with JPEG fallback."""
    b = _variants(src)
    return (f'<picture><source type="image/webp" srcset="{b}-400.webp 400w, {b}.webp 800w" sizes="{sizes}">'
            f'<img src="{b}-400.jpg" srcset="{b}-400.jpg 400w, {b}.jpg 800w" sizes="{sizes}" alt="{alt}" width="400" height="542" {extra} data-fallback></picture>')

def url(path): return SITE + "/" + ("" if path == "index.html" else path)

ORG_ID = SITE + "/#office"
DAYS = {"Su-Th":["Sunday","Monday","Tuesday","Wednesday","Thursday"],"Fr":["Friday"],"Su":["Sunday"],"Mo":["Monday"],"Tu":["Tuesday"],"We":["Wednesday"],"Th":["Thursday"]}
def org_schema():
    return {
      "@type": ["LegalService","LocalBusiness"], "@id": ORG_ID,
      "name": FULLNAME, "alternateName": "Ella Regev Law Office",
      "url": SITE + "/", "telephone": PHONE_INTL, "faxNumber": "+97225440045", "email": EMAIL,
      "image": SITE + "/assets/img/og.png", "logo": SITE + "/assets/img/apple-touch-icon.png",
      "address": {"@type":"PostalAddress","streetAddress": STREET,"addressLocality": CITY,"addressRegion":"ירושלים","addressCountry":"IL"},
      "areaServed": [{"@type":"City","name":"ירושלים"},{"@type":"AdministrativeArea","name":"מחוז ירושלים"}],
      "knowsLanguage": ["he"],
      "founder": {"@id": SITE + "/#ella"}, "employee": {"@id": SITE + "/#ella"},
      "hasOfferCatalog": {"@type":"OfferCatalog","name":"תחומי עיסוק","itemListElement":[{"@type":"Offer","itemOffered":{"@id": url(x["slug"]+".html") + "#service"}} for x in PRACTICES]},
      "sameAs": [FACEBOOK],
      "knowsAbout": [p["nav"] for p in PRACTICES],
      **({"openingHoursSpecification": [{"@type":"OpeningHoursSpecification","dayOfWeek":DAYS[d],"opens":o,"closes":c} for d,o,c in OPENING_HOURS]} if OPENING_HOURS else {}),
    }
def person_schema():
    # Facts confirmed by Ella 18.12.2026; each one is also stated on about.html.
    bar = {"@type":"Organization","name":"לשכת עורכי הדין בישראל","alternateName":"Israel Bar Association"}
    return {"@type":"Person","@id": SITE + "/#ella","name":"אלה רגב","alternateName":["עו״ד אלה רגב","Ella Regev"],
            "jobTitle":"עורכת דין ומגשרת","worksFor":{"@id":ORG_ID},
            "alumniOf":{"@type":"CollegeOrUniversity","name":"אוניברסיטת תל אביב","alternateName":"Tel Aviv University"},
            "memberOf": bar, "knowsLanguage":["he"],
            "knowsAbout":[p["nav"] for p in PRACTICES] + ["הרצאות לארגונים בנושא ייפוי כוח מתמשך וצוואות"],
            "hasCredential":[
              {"@type":"EducationalOccupationalCredential","credentialCategory":"רישיון עריכת דין","name":f"עורכת דין מוסמכת משנת {LAWYER_SINCE}","recognizedBy":bar,"dateCreated":str(LAWYER_SINCE)},
              {"@type":"EducationalOccupationalCredential","credentialCategory":"הסמכה","name":"מוסמכת בגישור כללי ובגישור משפחה"},
              {"@type":"EducationalOccupationalCredential","credentialCategory":"הסמכה","name":"מוסמכת לעריכת ייפוי כוח מתמשך"}],
            "image": SITE + "/" + PORTRAIT, "url": SITE + "/about.html"}
def crumbs_schema(items):
    return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":url(p)} for i,(p,n) in enumerate(items)]}
def faq_schema(faq):
    import re
    strip = lambda h: re.sub(r"<[^>]+>","",h).strip()
    return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q,a in faq]}

# Pages whose address alone reveals a sensitive personal situation (family-law dispute, medical directives).
# The Meta Pixel always sends the page URL, so it is not loaded on these pages at all. GA4 still measures them.
NO_PIXEL = {"divorce.html","custody.html","alimony.html","relocation.html","property.html","mediation.html","advance-directives.html"}

def head(path, title, desc, schema_nodes, og_type="website", og_img="assets/img/og.png", robots="index,follow,max-image-preview:large", canonical=None, extra_meta=""):
    if not any(n.get("@id") == SITE + "/#ella" for n in schema_nodes):
        schema_nodes = schema_nodes + [person_schema()]
    graph = json.dumps({"@context":"https://schema.org","@graph":schema_nodes}, ensure_ascii=False, separators=(",",":"))
    return f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://connect.facebook.net https://www.googletagmanager.com; connect-src 'self' https://www.facebook.com https://connect.facebook.net https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com; img-src 'self' data: https://www.facebook.com https://*.google-analytics.com https://www.googletagmanager.com; style-src 'self' 'unsafe-inline'; font-src 'self'; frame-src 'none'; base-uri 'self'; form-action 'self'; object-src 'none'; upgrade-insecure-requests">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical or url(path)}">
<meta name="robots" content="{robots}">{verif()}
<meta name="theme-color" content="#7a1f35">
<meta property="og:locale" content="he_IL">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{esc(FULLNAME)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url(path)}">
<meta property="og:image" content="{SITE}/{og_img}">{extra_meta}
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/assistant-hebrew-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/assistant-hebrew-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/site.css?v={VER}">
<script type="application/ld+json">{graph}</script>
<meta name="site-cfg" data-pixel="{"" if path in NO_PIXEL else esc(META_PIXEL_ID)}" data-ga4="{esc(GA4_ID)}">
</head>
<body>
<a class="skip" href="#main">דלג לתוכן הראשי</a>
'''

def verif():
    out = ""
    if FB_DOMAIN_VERIFICATION: out += f'\n<meta name="facebook-domain-verification" content="{esc(FB_DOMAIN_VERIFICATION)}">'
    if GSC_VERIFICATION: out += f'\n<meta name="google-site-verification" content="{esc(GSC_VERIFICATION)}">'
    return out

GUIDE_PAGES = [g["slug"]+".html" for g in GUIDES]

def header(path):
    items = "".join(f'<li><a href="{p}"{" aria-current=\"page\"" if (p==path or (p=="practice-areas.html" and path in [x["slug"]+".html" for x in PRACTICES]) or (p=="guides.html" and path in GUIDE_PAGES)) else ""}>{n}</a></li>' for p,n in NAV)
    return f'''<header class="top">
 <div class="wrap">
  <a class="brand" href="index.html">{LOGO}<span><b>עו״ד אלה רגב</b><small>עורכת דין ומגשרת · דיני משפחה</small></span></a>
  <nav class="nav" id="nav" aria-label="ניווט ראשי"><ul>{items}</ul></nav>
  <div class="top-cta"><a class="tel-link" href="tel:{PHONE_INTL}">{PHONE}</a><a class="btn" href="contact.html">לתיאום פגישה</a></div>
  <button class="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="פתיחת תפריט"><span></span></button>
 </div>
</header>
<main id="main">
'''

def footer():
    areas = "".join(f'<li><a href="{p["slug"]}.html">{p["nav"]}</a></li>' for p in PRACTICES)
    return f'''</main>
<footer class="foot">
 <div class="wrap">
  <div class="foot-grid">
   <div>
    <a class="brand" href="index.html">{LOGO}<span><b>עו״ד אלה רגב</b><small>עורכת דין ומגשרת</small></span></a>
    <p style="margin-top:18px;font-size:.98rem">ליווי וייצוג משפטי אישי בדיני משפחה, ירושה ואפוטרופסות בירושלים.</p>
   </div>
   <div><h2>תחומי התמחות</h2><ul>{areas}</ul></div>
   <div><h2>המשרד</h2><ul>
     <li><a href="about.html">אודות</a></li><li><a href="guides.html">מדריכים</a></li><li><a href="lectures.html">הרצאות לארגונים</a></li><li><a href="testimonials.html">מכתבי תודה</a></li><li><a href="contact.html">צור קשר</a></li>
     <li><a href="accessibility.html">הצהרת נגישות</a></li><li><a href="privacy.html">מדיניות פרטיות</a></li><li><button type="button" class="linklike" data-consent-open>הגדרות עוגיות</button></li></ul></div>
   <div><h2>יצירת קשר</h2><ul>
     <li>{ADDRESS_LINE}</li>
     <li>טלפון: <a class="ltr" href="tel:{PHONE_INTL}">{PHONE}</a></li>
     <li>נייד: <a class="ltr" href="tel:{MOBILE_INTL}">{MOBILE}</a></li>
     <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
     <li><a href="{FACEBOOK}" rel="noopener" target="_blank">פייסבוק</a> · <a href="{WA}" rel="noopener" target="_blank">וואטסאפ</a></li></ul></div>
  </div>
  <div class="foot-bottom"><span>© <span id="year">2026</span> משרד עו״ד אלה רגב. כל הזכויות שמורות.</span><span>המידע באתר הוא כללי ואינו מהווה ייעוץ משפטי.</span></div>
 </div>
</footer>
<div class="consent" role="dialog" aria-modal="false" aria-labelledby="consent-h" hidden>
 <div class="consent-in"><p id="consent-h" class="consent-t">פרטיות ועוגיות</p>
 <p>נשמח להשתמש בכלי מדידה (Google Analytics ו-Meta Pixel) כדי להבין אילו תכנים עוזרים לגולשים ולשפר את הפרסום שלנו. הכלים יופעלו רק אם תאשרו. פרטים ב<a href="privacy.html">מדיניות הפרטיות</a>.</p>
 <div class="btn-row"><button type="button" class="btn" data-consent="granted">אישור</button><button type="button" class="btn btn--ghost" data-consent="denied">דחייה</button></div></div>
</div>
<a class="wa-float" href="{WA}" target="_blank" rel="noopener" aria-label="שליחת הודעת וואטסאפ">{WA_SVG}</a>
<div class="fab"><a class="btn" href="tel:{PHONE_INTL}">{icon("phone")}התקשרו</a><a class="btn btn--wa" href="{WA}" target="_blank" rel="noopener">{WA_SVG}וואטסאפ</a></div>
<script src="assets/js/site.js?v={VER}" defer></script>
</body>
</html>
'''

def faq_block(faq):
    return '<div class="faq">' + "".join(f'<details class="reveal"><summary>{esc(q)}</summary><div class="a">{a}</div></details>' for q,a in faq) + '</div>'

def cta_band(title="רוצה לדבר על המצב שלך?", text="פגישת ייעוץ ראשונה מאפשרת להבין את האפשרויות ולתכנן את הצעד הבא בראש שקט."):
    return f'''<section class="section" aria-labelledby="cta-h"><div class="wrap"><div class="band reveal">
 <div><h2 id="cta-h">{title}</h2><p>{text}</p></div>
 <div class="btn-row"><a class="btn btn--light" href="contact.html">לתיאום פגישה</a><a class="btn btn--wa" href="{WA}" target="_blank" rel="noopener">{WA_SVG}וואטסאפ</a></div>
</div></div></section>'''

def quote_fig(t, sig):
    return f'<figure class="quote"><blockquote><p>{esc(t)}</p></blockquote><figcaption>— {esc(sig)}</figcaption></figure>'

def page_hero(path, crumbs, h1, lead, eyebrow=None):
    cl = "".join(f'<li><a href="{p}">{n}</a></li>' if i < len(crumbs)-1 else f'<li aria-current="page">{n}</li>' for i,(p,n) in enumerate(crumbs))
    eb = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    return f'''<section class="page-hero"><div class="wrap">
 <nav class="crumbs" aria-label="פירורי לחם"><ol>{cl}</ol></nav>
 {eb}<h1>{h1}</h1><p class="lead">{lead}</p>
</div></section>'''

YEARS = datetime.date.today().year - LAWYER_SINCE
YSPAN = f'<span data-since="{LAWYER_SINCE}">{YEARS}</span>'
def write(path, content):
    # years-of-experience placeholder: plain number in <head> (title, meta, JSON-LD), live <span> in the body (site.js keeps it current)
    i = content.find("</head>")
    content = (content[:i].replace(YT, str(YEARS)) + content[i:].replace(YT, YSPAN)) if i > 0 else content.replace(YT, str(YEARS))
    with open(os.path.join(OUT, path), "w", encoding="utf-8") as f: f.write(content)

# ---------------- pages ----------------
def home():
    p = "index.html"
    cards = "".join(f'''<a class="card reveal{" reveal-d%d" % (i%4) if i%4 else ""}" href="{x["slug"]}.html"><span class="ic">{icon(x["icon"])}</span><h3>{x["nav"]}</h3><p>{x["card"]}</p><span class="more">למידע נוסף</span></a>''' for i,x in enumerate(PRACTICES))
    quotes = "".join(quote_fig(t,s) for t,s in TESTIMONIALS)
    body = f'''
<section class="hero"><div class="wrap hero-grid">
 <div class="reveal">
  <p class="eyebrow">עורכת דין ומגשרת · ירושלים</p>
  <h1>ליווי משפטי אישי <span>ברגעים החשובים</span> של המשפחה</h1>
  <p class="lead">משרד עו״ד אלה רגב מלווה לקוחות בגירושין, מזונות, משמורת, הסכמים, צוואות וייפוי כוח מתמשך — עם %%YEARS%% שנות ניסיון בעריכת דין, יחס אישי וקשוב, וחתירה לפתרון הנכון לכל משפחה.</p>
  <div class="btn-row"><a class="btn" href="contact.html">לתיאום פגישת ייעוץ</a><a class="btn btn--ghost" href="tel:{PHONE_INTL}">{icon("phone")}<span class="ltr">{PHONE}</span></a></div>
 </div>
 <div class="hero-photo reveal reveal-d2">
  <div class="arch">{photo(PORTRAIT, "עורכת הדין והמגשרת אלה רגב", 'fetchpriority="high"')}</div>
  <span class="arch-frame" aria-hidden="true"></span>
  <div class="badge"><strong>%%YEARS%%</strong><span>שנות ניסיון<br>כעורכת דין</span></div>
 </div>
</div></section>

<section class="trust" aria-label="עיקרי הניסיון"><div class="wrap"><ul>
 <li>{icon("clock")}<span>עורכת דין משנת {LAWYER_SINCE} · %%YEARS%% שנות ניסיון</span></li>
 <li>{icon("scale")}בתי משפט לענייני משפחה ובתי דין רבניים</li>
 <li>{icon("handshake")}מגשרת מוסמכת — גישור כללי וגישור משפחה</li>
 <li>{icon("cap")}בוגרת הפקולטה למשפטים, אוניברסיטת תל אביב</li>
</ul></div></section>

<section class="section" aria-labelledby="areas-h"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">תחומי התמחות</p><h2 id="areas-h">כל ענייני המשפחה, במקום אחד</h2></div>
 <p>המשרד מטפל במגוון רחב של נושאים בדיני משפחה, ירושה ואפוטרופסות — בייעוץ, בגישור, בעריכת הסכמים ובייצוג בערכאות.</p></div>
 <div class="cards">{cards}</div>
</div></section>

<section class="section section--white" aria-labelledby="about-h"><div class="wrap split">
 <div class="reveal"><div class="photo-card">{photo(PORTRAIT_LECTURE, "עו״ד אלה רגב")}</div></div>
 <div class="reveal reveal-d1">
  <p class="eyebrow">על המשרד</p>
  <h2 id="about-h">כל תיק הוא עולם שלם של אנשים, רגשות ואינטרסים</h2>
  <p>הטיפול והליווי המקצועי, המסור והקשוב הם נר לרגלי המשרד. תיק משפחתי אינו רק שאלה משפטית: הוא כולל רגשות, רצונות ואתגרים שדורשים מענה מותאם בדיוק לכל לקוח ולקוחה.</p>
  <p>עו״ד אלה רגב היא עורכת דין משנת {LAWYER_SINCE}, ובעלת ניסיון רב בניהול תיקים בבתי המשפט לענייני משפחה ובבתי הדין הרבניים ובעריכת הסכמים בכל תחומי דיני המשפחה.</p>
  <div class="facts"><div class="fact"><b>%%YEARS%%</b><span>שנות ניסיון</span></div><div class="fact"><b>2</b><span>ערכאות: משפחה ורבני</span></div></div>
  <a class="btn btn--ghost" href="about.html">להכיר את עו״ד אלה רגב</a>
 </div>
</div></section>

<section class="section" aria-labelledby="process-h"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">איך זה עובד</p><h2 id="process-h">ליווי מלא — מההתלבטות ועד סיום התיק</h2></div></div>
 <ol class="steps">
  <li class="reveal"><h3>שיחת היכרות וייעוץ</h3><p>מבינים את התמונה המלאה, את המטרות ואת האפשרויות המשפטיות.</p></li>
  <li class="reveal reveal-d1"><h3>בניית אסטרטגיה</h3><p>בוחרים יחד את הדרך: גישור, משא ומתן או הליך משפטי, והערכאה המתאימה.</p></li>
  <li class="reveal reveal-d2"><h3>הסכם או ייצוג</h3><p>עריכת הסכמים מדויקים, או ייצוג בבית המשפט ובבית הדין הרבני.</p></li>
  <li class="reveal reveal-d3"><h3>סגירה וליווי המשך</h3><p>אישור ההסכמות, ביצוע ומענה לשינויים בהמשך הדרך.</p></li>
 </ol>
</div></section>

<section class="section section--sand" aria-labelledby="q-h"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">מכתבי תודה</p><h2 id="q-h">מה כתבו לקוחות</h2></div>
 <div class="q-ctrl"><button type="button" data-q="prev" aria-label="הקודם">→</button><button type="button" data-q="next" aria-label="הבא">←</button></div></div>
 <div class="quotes" tabindex="0" aria-label="מכתבי תודה מלקוחות">{quotes}</div>
 <p style="margin-top:22px"><a href="testimonials.html">לכל מכתבי התודה</a></p>
</div></section>

<section class="section section--white" aria-labelledby="hg-h"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">מדריכים</p><h2 id="hg-h">ייפוי כוח מתמשך וצוואות — מה חשוב לדעת</h2></div>
 <a class="btn btn--ghost" href="guides.html">לכל המדריכים</a></div>
 <div class="cards cards--4">{"".join(guide_card(g, i) for i, g in enumerate([g for g in GUIDES if g["slug"] in ("epoa-for-parents","epoa-process","mutual-will","probate-and-inheritance-orders")]))}</div>
</div></section>

<section class="section section--white" aria-labelledby="lect-h"><div class="wrap"><div class="lect-band reveal">
 <div><p class="eyebrow">הרצאות לארגונים ומוסדות</p><h2 id="lect-h" style="margin:0">ייפוי כוח מתמשך וצוואות — הרצאה לקהל שלכם</h2>
 <p>עו״ד אלה רגב מעבירה, לפי הזמנה, הרצאות בשפה פשוטה לארגונים, מוסדות וקהילות: מה חשוב לדעת, ממה להיזהר ואיך מתכננים מראש.</p></div>
 <a class="btn" href="lectures.html">לפרטים ולהזמנת הרצאה</a></div></div></section>

<section class="section" aria-labelledby="faq-h"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">שאלות נפוצות</p><h2 id="faq-h">שאלות שכדאי לשאול לפני שמתחילים</h2></div></div>
 {faq_block(HOME_FAQ)}
</div></section>
{cta_band()}
'''
    schema = [org_schema(), person_schema(), {"@type":"WebSite","@id":SITE+"/#website","url":SITE+"/","name":FULLNAME,"inLanguage":"he-IL","publisher":{"@id":ORG_ID}}, faq_schema(HOME_FAQ)]
    write(p, head(p, "עורכת דין לדיני משפחה בירושלים | עו״ד ומגשרת אלה רגב", "משרד עו״ד אלה רגב, עורכת דין ומגשרת בירושלים: גירושין, מזונות, משמורת, הסכמי ממון, צוואות וירושות וייפוי כוח מתמשך. %%YEARS%% שנות ניסיון. " + PHONE + ".", schema) + header(p) + body + footer())

def about():
    p = "about.html"
    body = page_hero(p, [("index.html","דף הבית"),(p,"אודות")], ABOUT["h1"], ABOUT["lead"], "אודות") + f'''
<section class="section"><div class="wrap split split--rev">
 <div class="prose reveal">
  {ABOUT["body"]}
 </div>
 <div class="reveal reveal-d1" style="position:sticky;top:110px"><div class="photo-card">{photo(PORTRAIT, "עורכת הדין אלה רגב", 'fetchpriority="high"')}</div></div>
</div></section>
{first_meeting()}
{cta_band()}
'''
    schema = [org_schema(), person_schema(), crumbs_schema([("index.html","דף הבית"),(p,"אודות")]), {"@type":"AboutPage","url":url(p),"about":{"@id":SITE+"/#ella"}}]
    write(p, head(p, ABOUT["title"], ABOUT["desc"], schema) + header(p) + body + footer())

def hub():
    p = "practice-areas.html"
    cards = "".join(f'''<a class="card reveal" href="{x["slug"]}.html"><span class="ic">{icon(x["icon"])}</span><h2 style="font-size:1.25rem;margin:0">{x["nav"]}</h2><p>{x["card"]}</p><span class="more">למידע נוסף</span></a>''' for x in PRACTICES)
    pills = "".join(f"<li>{t}</li>" for t in EXTRA_TOPICS)
    body = page_hero(p, [("index.html","דף הבית"),(p,"תחומי התמחות")], "תחומי התמחות", "ייעוץ, גישור, עריכת הסכמים וייצוג בכל תחומי דיני המשפחה, הירושה והאפוטרופסות.", "המשרד") + f'''
<section class="section"><div class="wrap"><div class="cards">{cards}</div>
<div style="margin-top:48px" class="reveal"><h2 style="font-size:1.4rem">נושאים נוספים שבהם המשרד מטפל</h2><ul class="pill-list">{pills}</ul></div>
</div></section>{cta_band()}'''
    schema = [org_schema(), crumbs_schema([("index.html","דף הבית"),(p,"תחומי התמחות")]),
              {"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":url(x["slug"]+".html"),"name":x["nav"]} for i,x in enumerate(PRACTICES)]}]
    write(p, head(p, "תחומי התמחות | דיני משפחה, ירושה ואפוטרופסות | עו״ד אלה רגב", "גירושין, מזונות, משמורת, רכוש והסכמי ממון, גישור, רילוקיישן, צוואות וירושות, ייפוי כוח מתמשך ואפוטרופסות — משרד עו״ד אלה רגב בירושלים.", schema) + header(p) + body + footer())

def reviewed_line(x):
    if not x.get("reviewed"): return ""
    d = datetime.date.fromisoformat(x["reviewed"]).strftime("%d.%m.%Y")
    return f'<p class="byline">נכתב ונבדק על ידי <a href="about.html">עו״ד אלה רגב</a> · נבדק לאחרונה <time datetime="{x["reviewed"]}">{d}</time></p>'

def m3_top(x):
    out = ""
    if x.get("short_answer"):
        out += f'<div class="tldr answer"><p class="tldr-t">תשובה קצרה</p>{x["short_answer"]}</div>'
    out += reviewed_line(x)
    if x.get("who_for"):
        out += '<h2>למי זה מתאים</h2><ul>' + "".join(f"<li>{w}</li>" for w in x["who_for"]) + '</ul>'
    return out

def m3_documents(x):
    if not x.get("documents"): return ""
    return '<h2>מה כדאי להכין לפגישה</h2><ul>' + "".join(f"<li>{d}</li>" for d in x["documents"]) + '</ul>'

def m3_bottom(x):
    out = ""
    if x.get("misconceptions"):
        out += '<h2>טעויות נפוצות</h2><ul class="myths">' + "".join(f'<li><p class="m3-myth">{m}</p><div class="m3-fact"><strong>בפועל: </strong>{f}</div></li>' for m, f in x["misconceptions"]) + '</ul>'
    if x.get("sources"):
        out += '<h2>מקורות רשמיים</h2><ul class="sources">' + "".join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{t}</a></li>' for t, u in x["sources"]) + '</ul>'
    return out

def webpage_schema(p, x):
    if not (x.get("reviewed") or x.get("sources")): return None
    n = {"@type":"WebPage","@id":url(p)+"#webpage","url":url(p),"inLanguage":"he-IL","isPartOf":{"@id":SITE+"/#website"}}
    if x.get("reviewed"): n.update({"lastReviewed":x["reviewed"],"reviewedBy":{"@id":SITE+"/#ella"}})
    if x.get("sources"): n["citation"] = [u for _, u in x["sources"]]
    return n

def practice(x):
    p = x["slug"] + ".html"
    crumbs = [("index.html","דף הבית"),("practice-areas.html","תחומי התמחות"),(p,x["nav"])]
    side = "".join(f'<li><a href="{y["slug"]}.html"{" aria-current=\"page\"" if y is x else ""}>{y["nav"]}</a></li>' for y in PRACTICES)
    body = page_hero(p, crumbs, x["h1"], x["lead"], "תחומי התמחות") + f'''
<div class="wrap article">
 <article class="prose">
  {m3_top(x)}
  {x["body"]}
  {m3_documents(x)}
  <h2>שאלות נפוצות</h2>
  {faq_block(x["faq"])}
  {m3_bottom(x)}
  <p class="note">המידע בעמוד זה הוא כללי ואינו מהווה ייעוץ משפטי או תחליף לו. כל מקרה נבחן לפי נסיבותיו.</p>
 </article>
 <aside class="aside" aria-label="יצירת קשר ותחומים נוספים">
  <div class="aside-card"><h2>לתיאום פגישת ייעוץ</h2><p>ספרו לנו בקצרה על המצב, ונחזור אליכם לתיאום פגישה.</p>
   <a class="btn" href="tel:{PHONE_INTL}">{icon("phone")}<span class="ltr">{PHONE}</span></a>
   <a class="btn btn--wa" href="{WA}" target="_blank" rel="noopener">{WA_SVG}וואטסאפ</a>
   <a class="btn btn--ghost" href="contact.html">טופס פנייה</a></div>
  {check_card() if x['slug']=='enduring-poa' else ''}
  {related_guides_card(p)}
  {lecture_card() if x['slug'] in ('enduring-poa','wills-inheritance') else ''}
  <div class="aside-card"><h2>תחומים נוספים</h2><ul class="aside-list">{side}</ul></div>
 </aside>
</div>
{guide_cards_section(p)}
{cta_band()}'''
    schema = [org_schema(), crumbs_schema(crumbs), faq_schema(x["faq"]),
              {"@type":"Service","@id":url(p)+"#service","name":x["h1"],"serviceType":x["nav"],"provider":{"@id":ORG_ID},
               **({"subjectOf":[{"@id":url(g["slug"]+".html")+"#article"} for g in GUIDES if g["cluster"] == cluster_of(p)]} if cluster_of(p) else {}),"areaServed":{"@type":"City","name":"ירושלים"},"url":url(p),"description":x["desc"]}]
    if webpage_schema(p, x): schema.append(webpage_schema(p, x))
    write(p, head(p, x["title"], x["desc"], schema, "article", og_img=og_path(p)) + header(p) + body + footer())

# ---------------- guides (SEO content cluster) ----------------
def og_path(p):
    """Per-page share image if generated (see tools/og_pages.py), else the default."""
    f = "assets/img/og/" + p.replace(".html", ".jpg")
    return f if os.path.exists(os.path.join(OUT, f)) else "assets/img/og.png"

def cluster_of(p):
    for k, c in CLUSTERS.items():
        if c["pillar"] == p: return k
    return None

def related_guides_card(p):
    k = cluster_of(p)
    if not k: return ""
    items = "".join(f'<li><a href="{g["slug"]}.html">{g["h1"].split(":")[0]}</a></li>' for g in GUIDES if g["cluster"] == k)
    return f'<div class="aside-card"><h2>מדריכים בנושא</h2><ul class="aside-list">{items}</ul></div>'

def guide_card(g, i=0):
    c = CLUSTERS[g["cluster"]]["name"]
    return f'''<a class="card guide-card reveal{" reveal-d%d" % (i%3) if i%3 else ""}" href="{g["slug"]}.html"><span class="tag">{c}</span><h3>{g["h1"]}</h3><p>{g["lead"]}</p><span class="more">לקריאת המדריך</span></a>'''

def guide_cards_section(p, title=None):
    k = cluster_of(p)
    if not k: return ""
    cards = "".join(guide_card(g, i) for i, g in enumerate([g for g in GUIDES if g["cluster"] == k]))
    return f'''<section class="section section--sand" aria-labelledby="g-h"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">מדריכים</p><h2 id="g-h">{title or "להעמיק: מדריכים בנושא " + CLUSTERS[k]["name"]}</h2></div></div>
 <div class="cards cards--3">{cards}</div></div></section>'''

def share_bar(p, title):
    from urllib.parse import quote
    u = quote(url(p), safe=""); t = quote(title + " " + url(p), safe="")
    return f'''<div class="share" aria-label="שיתוף המדריך"><span>שיתוף:</span>
 <a class="share-b" href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener" data-share="facebook" aria-label="שיתוף בפייסבוק"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-7.5H16l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2.3H8v3h2.5V21z"/></svg></a>
 <a class="share-b" href="https://wa.me/?text={t}" target="_blank" rel="noopener" data-share="whatsapp" aria-label="שיתוף בוואטסאפ">{WA_SVG}</a>
 <button class="share-b" type="button" data-copy="{url(p)}" aria-label="העתקת קישור">{icon("link")}</button>
</div>'''

def author_box():
    return f'''<div class="author"><img src="{AVATAR}" alt="" width="64" height="64" loading="lazy" data-fallback><div><b>עו״ד אלה רגב</b><span>עורכת דין ומגשרת משנת {LAWYER_SINCE}, %%YEARS%% שנות ניסיון. מוסמכת לעריכת ייפוי כוח מתמשך. <a href="about.html">אודות</a></span></div></div>'''

def guide(g):
    p = g["slug"] + ".html"
    cl = CLUSTERS[g["cluster"]]
    crumbs = [("index.html","דף הבית"),("guides.html","מדריכים"),(p, g["h1"].split(":")[0])]
    summary = "".join(f"<li>{x}</li>" for x in g["summary"])
    related = "".join(guide_card(x, i) for i, x in enumerate([x for x in GUIDES if x["cluster"] == g["cluster"] and x is not g][:3]))
    d = datetime.date.fromisoformat(g["updated"]).strftime("%d.%m.%Y")
    body = page_hero(p, crumbs, g["h1"], g["lead"], cl["name"]) + f'''
<div class="wrap article">
 <article class="prose">
  <p class="byline">מאת <a href="about.html">עו״ד אלה רגב</a> · עודכן <time datetime="{g["updated"]}">{d}</time></p>
  <div class="tldr"><p class="tldr-t">בקצרה</p><ul>{summary}</ul></div>
  {g["body"]}
  <h2>שאלות נפוצות</h2>
  {faq_block(g["faq"])}
  {share_bar(p, g["h1"])}
  {author_box()}
  <p class="note">המידע במדריך הוא כללי ואינו מהווה ייעוץ משפטי או תחליף לו. סכומי אגרות מתעדכנים מעת לעת. לעמוד הראשי בנושא: <a href="{cl["pillar"]}">{cl["name"]}</a>.</p>
 </article>
 <aside class="aside" aria-label="יצירת קשר ומדריכים נוספים">
  <div class="aside-card"><h2>רוצים לדבר על זה?</h2><p>שיחת ייעוץ קצרה תעזור להבין מה מתאים במקרה שלכם.</p>
   <a class="btn" href="tel:{PHONE_INTL}">{icon("phone")}<span class="ltr">{PHONE}</span></a>
   <a class="btn btn--wa" href="{WA}" target="_blank" rel="noopener">{WA_SVG}וואטסאפ</a>
   <a class="btn btn--ghost" href="contact.html">טופס פנייה</a></div>
  {check_card() if g["cluster"]=="epoa" else ""}
  {related_guides_card(cl["pillar"])}
  <div class="aside-card fb-card"><h2>עוקבים בפייסבוק</h2><p>עדכונים ומדריכים חדשים בדיני משפחה, צוואות וייפוי כוח מתמשך.</p><a class="btn btn--ghost" href="{FACEBOOK}" target="_blank" rel="noopener">לעמוד הפייסבוק</a></div>
 </aside>
</div>
<section class="section section--sand" aria-labelledby="rel-h"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">עוד בנושא</p><h2 id="rel-h">מדריכים נוספים</h2></div><a class="btn btn--ghost" href="{cl["pillar"]}">{cl["name"]}</a></div>
 <div class="cards cards--3">{related}</div></div></section>
{cta_band()}'''
    article = {"@type":"Article","@id":url(p)+"#article","headline":g["h1"],"reviewedBy":{"@id":SITE+"/#ella"},"description":g["desc"],"inLanguage":"he-IL",
               "datePublished":g["date"],"dateModified":g["updated"],"mainEntityOfPage":url(p),
               "image":SITE+"/"+og_path(p),"author":{"@id":SITE+"/#ella"},"publisher":{"@id":ORG_ID},
               "about":cl["name"],"isPartOf":{"@id":SITE+"/guides.html"}}
    schema = [org_schema(), person_schema(), crumbs_schema(crumbs), article, faq_schema(g["faq"])]
    extra = f'\n<meta property="article:published_time" content="{g["date"]}">\n<meta property="article:author" content="{FACEBOOK}">'
    write(p, head(p, g["title"], g["desc"], schema, "article", og_img=og_path(p), extra_meta=extra) + header(p) + body + footer())

def guides_hub():
    p = "guides.html"
    sections = ""
    for k, c in CLUSTERS.items():
        cards = "".join(guide_card(g, i) for i, g in enumerate([g for g in GUIDES if g["cluster"] == k]))
        sections += f'''<section class="section{" section--sand" if k=="wills" else ""}" aria-labelledby="h-{k}"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">מדריכים</p><h2 id="h-{k}">{c["name"]}</h2></div><a class="btn btn--ghost" href="{c["pillar"]}">לעמוד הראשי בנושא</a></div>
 <div class="cards cards--3">{cards}</div></div></section>'''
    body = page_hero(p, [("index.html","דף הבית"),(p,"מדריכים")], "מדריכים משפטיים", "מדריכים ברורים על ייפוי כוח מתמשך, צוואות וירושות — מה חשוב לדעת, ומתי כדאי להתייעץ.", "ידע") + sections + cta_band()
    schema = [org_schema(), crumbs_schema([("index.html","דף הבית"),(p,"מדריכים")]),
              {"@type":"CollectionPage","@id":SITE+"/guides.html","url":url(p),"name":"מדריכים משפטיים","hasPart":[{"@type":"Article","headline":g["h1"],"url":url(g["slug"]+".html")} for g in GUIDES]}]
    write(p, head(p, "מדריכים: ייפוי כוח מתמשך, צוואות וירושות | עו״ד אלה רגב", "מדריכים משפטיים בעברית: ייפוי כוח מתמשך להורים, הנחיות מקדימות, צוואה הדדית, צו ירושה והתנגדות לצוואה. מאת עו״ד אלה רגב, ירושלים.", schema, og_img=og_path(p)) + header(p) + body + footer())

# ---------------- EPOA self-check (interactive; no data leaves the browser) ----------------
CHECK_Q = [
 ("q1", "האם כבר נערך והופקד עבורו/ה ייפוי כוח מתמשך?", None),
 ("q2", "האם היום ההורה מבין/ה היטב החלטות כספיות ומשפטיות, ויכול/ה להסביר מה הוא/היא רוצה?", "זו השאלה החשובה ביותר: ייפוי כוח מתמשך אפשר לערוך רק כל עוד האדם מבין את משמעות המסמך."),
 ("q3", "האם ההורה בן/בת 65 ומעלה, או מתמודד/ת עם מצב בריאותי מתמשך?", None),
 ("q4", "האם יש נכסים, חשבונות, פנסיה או קצבאות שמישהו יצטרך לנהל אם ההורה לא יוכל?", None),
 ("q5", "האם בני המשפחה מסכימים מי צריך לקבל החלטות אם יהיה צורך?", None),
 ("q6", "האם יש להורה רצונות ברורים לגבי מגורים, טיפול או רפואה בעתיד?", None),
]
CHECK_RES = {
 "urgent": ("כדאי לפנות לייעוץ בהקדם",
   "<p>כשיש ספק לגבי היכולת להבין החלטות כספיות ומשפטיות, הזמן חשוב. ייתכן שעדיין ניתן לערוך ייפוי כוח מתמשך — עורכת הדין תבדוק זאת בפגישה, ולעיתים תידרש חוות דעת רפואית. אם כבר לא ניתן, נבחן יחד חלופות כמו תומך בקבלת החלטות או מינוי אפוטרופוס.</p>",
   [("epoa-vs-guardianship.html","ייפוי כוח מתמשך או אפוטרופוס?")]),
 "now": ("זה זמן טוב לערוך ייפוי כוח מתמשך",
   "<p>לפי התשובות, יש עניינים שמישהו יצטרך לנהל, והמשפחה תרוויח מהחלטות ברורות מראש. ההורה עדיין יכול/ה לבחור בעצמו/ה מי יחליט ואיך — וזה בדיוק הרגע הנכון. התהליך כולל לרוב פגישה אחת עד שתיים, וההפקדה אצל האפוטרופוס הכללי ללא אגרת מדינה.</p>",
   [("epoa-for-parents.html","איך מדברים עם ההורים על זה"),("epoa-process.html","התהליך, שלב אחר שלב")]),
 "plan": ("אפשר לתכנן בנחת — אבל לא לדחות לתמיד",
   "<p>לפי התשובות אין כרגע דחיפות מיוחדת. ייפוי כוח מתמשך מתאים לכל אדם בגיר, ודווקא כשהכול בסדר אפשר לחשוב בשקט על ההנחיות ועל מיופי הכוח. שווה לשלב אותו יחד עם עריכת צוואה.</p>",
   [("advance-directives.html","הנחיות מקדימות"),("how-to-write-a-will.html","עריכת צוואה")]),
 "have": ("מצוין — כדאי רק לוודא שהוא עדכני",
   "<p>ייפוי כוח מתמשך שכבר הופקד הוא בסיס חשוב. כדאי לבדוק שמיופי הכוח עדיין מתאימים ושההנחיות משקפות את הרצונות היום. אפשר להוסיף הנחיות מקדימות גם לייפוי כוח שכבר הופקד.</p>",
   [("advance-directives.html","הוספת הנחיות מקדימות")]),
}
WA_CHECK = f"https://wa.me/{MOBILE_INTL.lstrip('+')}?text=" + "%D7%A9%D7%9C%D7%95%D7%9D%2C%20%D7%A2%D7%A9%D7%99%D7%AA%D7%99%20%D7%90%D7%AA%20%D7%94%D7%91%D7%93%D7%99%D7%A7%D7%94%20%D7%91%D7%90%D7%AA%D7%A8%20%D7%95%D7%90%D7%A9%D7%9E%D7%97%20%D7%9C%D7%A9%D7%99%D7%97%D7%94%20%D7%A2%D7%9C%20%D7%99%D7%99%D7%A4%D7%95%D7%99%20%D7%9B%D7%95%D7%97%20%D7%9E%D7%AA%D7%9E%D7%A9%D7%9A"

def check_card():
    return '<div class="aside-card check-card"><p class="tag">בדיקה של 2 דקות</p><h2>האם ההורה שלכם צריך ייפוי כוח מתמשך?</h2><p>6 שאלות קצרות, תשובה מיידית. התשובות לא נשמרות ולא נשלחות.</p><a class="btn" href="epoa-check.html">לבדיקה</a></div>'

def epoa_check():
    p = "epoa-check.html"
    crumbs = [("index.html","דף הבית"),("enduring-poa.html","ייפוי כוח מתמשך"),(p,"בדיקה")]
    opts = [("yes","כן"),("no","לא"),("unsure","לא בטוח/ה")]
    qs = ""
    for i,(k,q,hint) in enumerate(CHECK_Q):
        radios = "".join(f'<label class="opt"><input type="radio" name="{k}" value="{v}" required><span>{t}</span></label>' for v,t in opts)
        h = f'<p class="q-hint">{hint}</p>' if hint else ""
        qs += f'<fieldset class="q"><legend><span class="q-n">{i+1}</span>{q}</legend>{h}<div class="opts">{radios}</div></fieldset>'
    res = ""
    for key,(title,txt,links) in CHECK_RES.items():
        ls = "".join(f'<li><a href="{u}">{t}</a></li>' for u,t in links)
        res += f'''<template id="res-{key}"><div class="result result--{key}"><p class="eyebrow">התוצאה</p><h2>{title}</h2>{txt}
<div class="btn-row"><a class="btn" href="tel:{PHONE_INTL}">{icon("phone")}<span class="ltr">{PHONE}</span></a><a class="btn btn--wa" href="{WA_CHECK}" target="_blank" rel="noopener">{WA_SVG}וואטסאפ</a><a class="btn btn--ghost" href="contact.html">טופס פנייה</a></div>
<p class="res-more">להמשך קריאה:</p><ul class="res-links">{ls}</ul>
<p class="note">הבדיקה נותנת כיוון כללי בלבד ואינה ייעוץ משפטי או הערכה רפואית.</p></div></template>'''
    body = page_hero(p, crumbs, "האם ההורה שלכם צריך ייפוי כוח מתמשך?", "6 שאלות קצרות שיעזרו להבין אם ומתי כדאי לפעול. בודקים עבור עצמכם? ענו על השאלות לגביכם.", "בדיקה של 2 דקות") + f'''
<section class="section"><div class="wrap check-wrap">
 <form id="epoa-check" class="check-form" novalidate>
  <div class="check-progress" role="progressbar" aria-label="התקדמות" aria-valuemin="0" aria-valuemax="{len(CHECK_Q)}" aria-valuenow="0"><span></span></div>
  <p class="check-privacy">{icon("shield")}התשובות נשארות במכשיר שלכם — הן לא נשמרות ולא נשלחות לאף אחד.</p>
  {qs}
  <div class="btn-row"><button class="btn" type="submit">לתוצאה</button><button class="btn btn--ghost" type="reset">ניקוי</button></div>
  <noscript><p>הבדיקה דורשת JavaScript. אפשר תמיד להתקשר: {PHONE}.</p></noscript>
 </form>
 <div id="check-result" class="check-result" aria-live="polite" hidden></div>
 {res}
</div></section>
{cta_band("מעדיפים לדבר עם מישהו?", "שיחה קצרה עם עו״ד אלה רגב תעזור להבין מה מתאים למשפחה שלכם.")}'''
    schema = [org_schema(), crumbs_schema(crumbs), {"@type":"WebPage","name":"בדיקה: האם צריך ייפוי כוח מתמשך","url":url(p),"about":"ייפוי כוח מתמשך","inLanguage":"he-IL"}]
    page = head(p, "האם ההורה שלכם צריך ייפוי כוח מתמשך? בדיקה ב-6 שאלות | עו״ד אלה רגב",
                "בדיקה קצרה ואנונימית: 6 שאלות שיעזרו להבין אם ומתי כדאי לערוך ייפוי כוח מתמשך להורה או לעצמכם. תשובה מיידית, בלי לשמור פרטים.",
                schema, og_img=og_path(p)) + header(p) + body + footer()
    page = page.replace('<script src="assets/js/site.js', f'<script src="assets/js/check.js?v={VER}" defer></script>\n<script src="assets/js/site.js')
    write(p, page)

# ---------------- paid-social landing pages (noindex; canonical -> pillar) ----------------
LPS = [
 {"slug":"lp-epoa","topic":"ייפוי כוח מתמשך ואפוטרופסות","pillar":"enduring-poa.html",
  "h1":"ייפוי כוח מתמשך: אתם מחליטים היום, המשפחה רגועה מחר",
  "lead":"עו״ד אלה רגב, מוסמכת על ידי האפוטרופוס הכללי לעריכת ייפוי כוח מתמשך, מלווה את התהליך מהשיחה הראשונה ועד ההפקדה. המשרד בירושלים.",
  "points":["פגישת ייעוץ אישית — גם להורים מבוגרים, גם בליווי הילדים","ניסוח הנחיות מקדימות ברורות שמיופי הכוח יוכלו ליישם","חתימה והפקדה מקוונת אצל האפוטרופוס הכללי — ללא אגרת מדינה"],
  "guides":["epoa-for-parents","epoa-process","epoa-vs-guardianship"]},
 {"slug":"lp-wills","topic":"צוואות וירושות","pillar":"wills-inheritance.html",
  "h1":"צוואה ברורה היום — פחות מחלוקות במשפחה מחר",
  "lead":"עריכת צוואות, צוואות הדדיות לבני זוג, וליווי בצו ירושה וצו קיום צוואה. %%YEARS%% שנות ניסיון בעריכת דין, במשרד בירושלים.",
  "points":["צוואה בעדים שנערכת לפי דרישות החוק, לצמצום הסיכון להתנגדויות","צוואה הדדית לבני זוג — עם התייחסות לתרחישים עתידיים","ליווי היורשים: צו ירושה, צו קיום צוואה וחלוקת עיזבון"],
  "guides":["how-to-write-a-will","mutual-will","probate-and-inheritance-orders"]},
]
def landing(lp):
    p = lp["slug"] + ".html"
    pts = "".join(f"<li>{icon('shield')}<span>{x}</span></li>" for x in lp["points"])
    gl = [g for g in GUIDES if g["slug"] in lp["guides"]]
    cards = "".join(guide_card(g, i) for i, g in enumerate(gl))
    faq = []
    for g in gl[:2]: faq += g["faq"][:1]
    q = quote_fig(*TESTIMONIALS[min(1, len(TESTIMONIALS)-1)])
    body = f'''<section class="lp-hero"><div class="wrap lp-grid">
 <div class="reveal"><p class="eyebrow">{lp["topic"]} · ירושלים</p><h1>{lp["h1"]}</h1><p class="lead">{lp["lead"]}</p>
  <ul class="lp-points">{pts}</ul>
  <div class="btn-row"><a class="btn" href="tel:{PHONE_INTL}">{icon("phone")}<span class="ltr">{PHONE}</span></a><a class="btn btn--wa" href="{WA}" target="_blank" rel="noopener">{WA_SVG}וואטסאפ</a></div>
  {'<p class="lp-check"><a href="epoa-check.html">לא בטוחים שזה הזמן? בדיקה של 2 דקות ←</a></p>' if lp["slug"]=="lp-epoa" else ""}</div>
 {lead_form(lp["topic"], "לתיאום שיחת ייעוץ", "form reveal reveal-d1")}
</div></section>
<section class="trust" aria-label="עיקרי הניסיון"><div class="wrap"><ul>
 <li>{icon("clock")}עורכת דין משנת {LAWYER_SINCE}</li><li>{icon("shield")}מוסמכת לעריכת ייפוי כוח מתמשך</li>
 <li>{icon("handshake")}מגשרת משפחה מוסמכת</li><li>{icon("cap")}בוגרת משפטים, אוניברסיטת תל אביב</li></ul></div></section>
{first_meeting()}
<section class="section" aria-labelledby="lpq"><div class="wrap split">
 <div><p class="eyebrow">שאלות נפוצות</p><h2 id="lpq">לפני שמתחילים</h2>{faq_block(faq)}</div>
 <div class="reveal">{q}</div></div></section>
<section class="section section--sand" aria-labelledby="lpg"><div class="wrap"><div class="section-head"><div><p class="eyebrow">מדריכים</p><h2 id="lpg">רוצים לקרוא קודם?</h2></div></div><div class="cards cards--3">{cards}</div></div></section>'''
    html_ = head(p, lp["h1"] + " | עו״ד אלה רגב", lp["lead"], [org_schema()], og_img=og_path(lp["pillar"]), robots="noindex,follow", canonical=url(lp["pillar"])) + header(p) + body + footer()
    write(p, html_)

def lecture_card():
    return '<div class="aside-card"><p class="tag">לארגונים ומוסדות</p><h2>הרצאה על ייפוי כוח מתמשך וצוואות</h2><p>הרצאה בשפה פשוטה לקהל שלכם, לפי הזמנה.</p><a class="btn btn--ghost" href="lectures.html">לפרטים</a></div>'

def lecture_form():
    hidden = "".join(f'<input type="hidden" name="{n}" value="">' for n in ["utm_source","utm_medium","utm_campaign","utm_content","landing_page","referrer"])
    topics = "".join(f"<option>{t}</option>" for _,t,_ in LECT_TOPICS)
    return f'''<form class="form reveal reveal-d1" name="lecture" method="POST" action="thanks.html" data-netlify="true" netlify-honeypot="company" data-ajax>
  <input type="hidden" name="form-name" value="lecture">{hidden}
  <p class="hp"><label>אל תמלאו שדה זה <input name="company" tabindex="-1" autocomplete="off"></label></p>
  <h2 style="font-size:1.5rem;margin:0">הזמנת הרצאה</h2>
  <div class="row">
   <div class="field"><label for="l-org">שם הארגון / המוסד</label><input id="l-org" name="organization" autocomplete="organization" required></div>
   <div class="field"><label for="l-name">איש/אשת קשר</label><input id="l-name" name="name" autocomplete="name" required></div>
  </div>
  <div class="row">
   <div class="field"><label for="l-phone">טלפון</label><input id="l-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" dir="ltr" required></div>
   <div class="field"><label for="l-email">דוא״ל</label><input id="l-email" name="email" type="email" autocomplete="email" dir="ltr"></div>
  </div>
  <div class="field"><label for="l-topic">נושא ההרצאה</label><select id="l-topic" name="topic"><option value="">בחרו נושא</option>{topics}</select></div>
  <div class="row">
   <div class="field"><label for="l-aud">קהל וגודל משוער</label><input id="l-aud" name="audience" placeholder="למשל: כ־40 גמלאים"></div>
   <div class="field"><label for="l-when">מועד מועדף ומקום</label><input id="l-when" name="when_where" placeholder="למשל: ינואר, ירושלים"></div>
  </div>
  <div class="field"><label for="l-msg">פרטים נוספים</label><textarea id="l-msg" name="message"></textarea></div>
  <label class="check"><input type="checkbox" name="consent" required> <span>קראתי את <a href="privacy.html">מדיניות הפרטיות</a> ואני מסכים/ה שהמשרד ייצור איתי קשר בעניין ההרצאה.</span></label>
  <button class="btn" type="submit">שליחת בקשה</button>
  <div class="form-msg" role="status" tabindex="-1" aria-live="polite"></div>
 </form>'''

def lectures():
    p = "lectures.html"
    crumbs = [("index.html","דף הבית"),(p,"הרצאות")]
    talks = "".join(f'<div class="talk reveal{" reveal-d%d" % i if i else ""}"><span class="ic">{icon(ic)}</span><h3>{t}</h3><p>{d}</p></div>' for i,(ic,t,d) in enumerate(LECT_TOPICS))
    aud = "".join(f"<li>{a}</li>" for a in LECT["audiences"])
    body = page_hero(p, crumbs, LECT["h1"], LECT["lead"], "לארגונים ומוסדות") + f'''
<section class="section"><div class="wrap split split--rev">
 <div class="prose reveal">
  {('<div class="tldr answer"><p class="tldr-t">תשובה קצרה</p>' + LECT["short_answer"] + '</div>') if LECT.get("short_answer") else ""}
  {reviewed_line(LECT)}
  {LECT["intro"]}
  <h2>למי זה מתאים</h2>
  <ul class="pill-list">{aud}</ul>
  {LECT["how"]}
 </div>
 <div class="reveal reveal-d1" style="position:sticky;top:110px"><div class="photo-card">{photo(PORTRAIT_LECTURE, "עו״ד אלה רגב", 'fetchpriority="high"')}</div></div>
</div></section>
<section class="section section--sand" aria-labelledby="topics-h"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">נושאי הרצאות</p><h2 id="topics-h">על מה מדברים</h2></div></div>
 <div class="talks">{talks}</div>
</div></section>
<section class="section" aria-labelledby="book-h"><div class="wrap split">
 <div class="reveal"><p class="eyebrow">שאלות נפוצות</p><h2 id="book-h">לפני שמזמינים</h2>{faq_block(LECT_FAQ)}
  <p style="margin-top:18px">מעדיפים לדבר? <a class="ltr" href="tel:{PHONE_INTL}">{PHONE}</a> · <a href="{WA}" target="_blank" rel="noopener">וואטסאפ</a></p>
  <p style="margin-top:8px">לקריאה מוקדמת: <a href="enduring-poa.html">ייפוי כוח מתמשך</a> · <a href="wills-inheritance.html">צוואות וירושות</a> · <a href="guides.html">כל המדריכים</a></p></div>
 {lecture_form()}
</div></section>'''
    desc = LECT["desc"]
    schema = [org_schema(), crumbs_schema(crumbs), faq_schema(LECT_FAQ),
              {"@type":"Service","name":"הרצאות על ייפוי כוח מתמשך וצוואות","serviceType":"הרצאות לארגונים ומוסדות","provider":{"@id":ORG_ID},
               "audience":{"@type":"Audience","audienceType":"ארגונים, מוסדות וקהילות"},"areaServed":{"@type":"City","name":"ירושלים"},"url":url(p),"description":desc,
               "about":[{"@type":"Thing","name":"ייפוי כוח מתמשך"},{"@type":"Thing","name":"צוואות"}]}]
    if webpage_schema(p, LECT): schema.append(webpage_schema(p, LECT))
    write(p, head(p, LECT["title"], desc, schema, og_img=og_path(p)) + header(p) + body + footer())

def testimonials():
    p = "testimonials.html"
    letters = "".join(f'<div class="reveal">{quote_fig(t,s)}</div>' for t,s in TESTIMONIALS)
    body = page_hero(p, [("index.html","דף הבית"),(p,"מכתבי תודה")], "מכתבי תודה", "מילים שכתבו לקוחות לאחר שליווינו אותם בתקופות לא פשוטות. השמות הושמטו לשמירה על פרטיותם.", "לקוחות") + f'''
<section class="section"><div class="wrap"><div class="letters">{letters}</div></div></section>{cta_band()}'''
    schema = [org_schema(), crumbs_schema([("index.html","דף הבית"),(p,"מכתבי תודה")])]
    write(p, head(p, "מכתבי תודה מלקוחות | עו״ד אלה רגב", "מכתבי תודה מלקוחות משרד עו״ד אלה רגב — ליווי אישי ומסור בדיני משפחה בירושלים.", schema) + header(p) + body + footer())

def first_meeting(cls="section section--white"):
    return f'''<section class="{cls}" aria-labelledby="meet-h"><div class="wrap">
 <div class="section-head"><div><p class="eyebrow">פגישת הייעוץ</p><h2 id="meet-h">מה קורה בפגישה הראשונה</h2></div>
 <p>פגישה אחת מספיקה בדרך כלל כדי להבין את התמונה, את האפשרויות ואת הצעד הבא.</p></div>
 <ul class="meet">
  <li class="reveal"><b>היכרות והקשבה</b><span>נשמע מה קרה, מה חשוב לכם ומה המטרה — בקצב שלכם.</span></li>
  <li class="reveal reveal-d1"><b>תמונה משפטית ברורה</b><span>הסבר על הזכויות, על האפשרויות ועל היתרונות והסיכונים של כל דרך.</span></li>
  <li class="reveal reveal-d2"><b>שכר טרחה שקוף</b><span>{FEE_POLICY}</span></li>
  <li class="reveal reveal-d3"><b>סודיות מלאה</b><span>כל מה שנאמר בפגישה חסוי, במסגרת החיסיון בין עורך דין ללקוח.</span></li>
 </ul>
 <p style="margin-top:18px"><strong>מה כדאי להביא:</strong> תעודת זהות, מסמכים קיימים (הסכמים, פסקי דין, צוואות, ייפוי כוח), ורשימה קצרה של השאלות שמטרידות אתכם.</p>
</div></section>'''

def arrival():
    days = {"Su-Th":"ראשון–חמישי","Fr":"שישי","Su":"ראשון","Mo":"שני","Tu":"שלישי","We":"רביעי","Th":"חמישי"}
    hours = "".join(f"<li>{days.get(d,d)}: <span class=\"ltr\">{o}–{c}</span></li>" for d,o,c in OPENING_HOURS)
    notes = "".join(f"<li>{n}</li>" for n in ARRIVAL_NOTES) or "<li>יש שאלה על חניה או על הגעה בתחבורה ציבורית? נשמח לעזור בטלפון.</li>"
    return f'''<div class="arrive">
  <h3>איך מגיעים</h3>
  <ul>{notes}</ul>
  {f'<h3>שעות פעילות</h3><ul>{hours}</ul><p style="font-size:.95rem;color:var(--muted)">פגישות בתיאום מראש.</p>' if hours else '<p style="font-size:.95rem;color:var(--muted)">פגישות בתיאום מראש.</p>'}
 </div>'''

def lead_form(topic="", heading="השאירו פרטים ונחזור אליכם", cls="form reveal reveal-d1"):
    """One Netlify form ('contact') used everywhere. Hidden attribution fields are filled by site.js (first-touch UTM)."""
    opts = "".join(f"<option{' selected' if x['nav']==topic else ''}>{x['nav']}</option>" for x in PRACTICES)
    hidden = "".join(f'<input type="hidden" name="{n}" value="">' for n in ["utm_source","utm_medium","utm_campaign","utm_content","landing_page","referrer"])
    return f'''<form class="{cls}" name="contact" method="POST" action="thanks.html" data-netlify="true" netlify-honeypot="company" data-ajax>
  <input type="hidden" name="form-name" value="contact">{hidden}
  <p class="hp"><label>אל תמלאו שדה זה <input name="company" tabindex="-1" autocomplete="off"></label></p>
  <h2 style="font-size:1.5rem;margin:0">{heading}</h2>
  <div class="row">
   <div class="field"><label for="f-name">שם מלא</label><input id="f-name" name="name" autocomplete="name" required></div>
   <div class="field"><label for="f-phone">טלפון</label><input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" dir="ltr" required></div>
  </div>
  <div class="field"><label for="f-email">דוא״ל (לא חובה)</label><input id="f-email" name="email" type="email" autocomplete="email" dir="ltr"></div>
  <div class="field"><label for="f-topic">נושא הפנייה</label><select id="f-topic" name="topic"><option value="">בחרו נושא</option>{opts}<option>הרצאה לארגון</option><option>אחר</option></select></div>
  <div class="field"><label for="f-msg">במה נוכל לעזור?</label><textarea id="f-msg" name="message" placeholder="כמה מילים על המצב — אין צורך בפרטים רגישים בשלב זה"></textarea></div>
  <label class="check"><input type="checkbox" name="consent" required> <span>קראתי את <a href="privacy.html">מדיניות הפרטיות</a> ואני מסכים/ה שהמשרד ייצור איתי קשר בעניין פנייתי.</span></label>
  <button class="btn" type="submit">שליחת פנייה</button>
  <div class="form-msg" role="status" tabindex="-1" aria-live="polite"></div>
 </form>'''

def contact():
    p = "contact.html"
    body = page_hero(p, [("index.html","דף הבית"),(p,"צור קשר")], "צור קשר", "לתיאום פגישת ייעוץ במשרד בירושלים — בטלפון, בוואטסאפ או בטופס. כל פנייה נשמרת בסודיות.", "יצירת קשר") + f'''
<section class="section"><div class="wrap contact-grid">
 <div class="reveal">
  <ul class="c-list">
   <li>{icon("phone")}<span><b>טלפון במשרד</b><a class="ltr" href="tel:{PHONE_INTL}">{PHONE}</a></span></li>
   <li>{WA_SVG.replace('<svg','<svg style="color:#1f7a4a"')}<span><b>נייד / וואטסאפ</b><a class="ltr" href="{WA}" target="_blank" rel="noopener">{MOBILE}</a></span></li>
   <li>{icon("mail")}<span><b>דוא״ל</b><a href="mailto:{EMAIL}">{EMAIL}</a></span></li>
   <li>{icon("pin")}<span><b>כתובת המשרד</b>{ADDRESS_LINE}</span></li>
   <li>{icon("fax")}<span><b>פקס</b><span class="ltr">{FAX}</span></span></li>
  </ul>
  <div class="btn-row"><a class="btn btn--ghost" href="{WAZE}" target="_blank" rel="noopener">ניווט ב-Waze</a><a class="btn btn--ghost" href="{MAPS}" target="_blank" rel="noopener">Google Maps (כולל תחבורה ציבורית)</a></div>
  {arrival()}
 </div>
 {lead_form()}
</div></section>
{first_meeting()}'''
    schema = [org_schema(), crumbs_schema([("index.html","דף הבית"),(p,"צור קשר")]), {"@type":"ContactPage","url":url(p),"about":{"@id":ORG_ID}}]
    write(p, head(p, "צור קשר | עו״ד אלה רגב, דיני משפחה בירושלים", f"לתיאום פגישת ייעוץ עם עו״ד אלה רגב: {PHONE}, וואטסאפ {MOBILE}. {STREET.split(',')[0]}, {CITY}.", schema) + header(p) + body + footer())

# Date of the last real review of each legal page (not the build date)
LEGAL_UPDATED = {"accessibility.html": "02.12.2026", "privacy.html": "02.12.2026"}

def legal(p, h1, title, desc, inner):
    body = page_hero(p, [("index.html","דף הבית"),(p,h1)], h1, f"עודכן לאחרונה: {LEGAL_UPDATED[p]}") + f'<section class="section"><div class="wrap prose legal">{inner}</div></section>'
    write(p, head(p, title, desc, [org_schema(), crumbs_schema([("index.html","דף הבית"),(p,h1)])]) + header(p) + body + footer())

def accessibility():
    legal("accessibility.html", "הצהרת נגישות", "הצהרת נגישות | עו״ד אלה רגב", "הצהרת הנגישות של אתר משרד עו״ד אלה רגב.", f'''
<p>משרד עו״ד אלה רגב רואה חשיבות בהנגשת האתר לכלל הציבור, ובכלל זה לאנשים עם מוגבלות, בהתאם לחוק שוויון זכויות לאנשים עם מוגבלות ולתקנות הנגישות לשירות.</p>
<h2>התאמות שבוצעו באתר</h2>
<ul>
<li>האתר נבנה בהתאם להנחיות התקן הישראלי ת״י 5568 המבוסס על הנחיות WCAG 2.0 ברמה AA, ונבדק (לאחרונה ב-02.12.2026) בכלי בדיקה אוטומטי לנגישות (axe-core) מול WCAG 2.0 ו-WCAG 2.1 ברמות A ו-AA, ללא ממצאים.</li>
<li>מבנה כותרות תקין, שפת עמוד מוגדרת (עברית, מימין לשמאל) וקישור "דלג לתוכן הראשי".</li>
<li>ניווט מלא באמצעות המקלדת, עם סימון ברור של הרכיב שבפוקוס.</li>
<li>ניגודיות צבעים מספקת, טקסט שניתן להגדלה באמצעות הדפדפן ללא אובדן תוכן.</li>
<li>טקסט חלופי לתמונות, תוויות לשדות הטופס והודעות מערכת מוכרזות לקוראי מסך.</li>
<li>כיבוד הגדרת "הפחתת תנועה" של מערכת ההפעלה — האנימציות מבוטלות אוטומטית.</li>
<li>תאימות לדפדפנים המודרניים ולמכשירים ניידים.</li>
</ul>
<h2>הסדרי נגישות במשרד</h2>
<p>המשרד ממוקם ב{ADDRESS_LINE}. המשרד נמצא בקומת הקרקע, והגישה אליו אינה מחייבת עלייה במדרגות או שימוש במעלית. לשאלות נוספות על הסדרי הנגישות או לתיאום הגעה, ניתן לפנות אלינו מראש בטלפון.</p>
<h2>נתקלתם בבעיה?</h2>
<p>אם נתקלתם ברכיב שאינו נגיש, נשמח לשמוע ולתקן. פנו אלינו בטלפון <a class="ltr" href="tel:{PHONE_INTL}">{PHONE}</a> או בדוא״ל <a href="mailto:{EMAIL}">{EMAIL}</a>, וציינו את העמוד והבעיה.</p>
<p>רכזת הנגישות: עו״ד אלה רגב.</p>''')

def privacy():
    legal("privacy.html", "מדיניות פרטיות", "מדיניות פרטיות | עו״ד אלה רגב", "מדיניות הפרטיות של אתר משרד עו״ד אלה רגב.", f'''
<p>משרד עו״ד אלה רגב ("המשרד") מכבד את פרטיות הגולשים והפונים. מדיניות זו מסבירה איזה מידע נאסף באתר, למה, וכיצד הוא נשמר.</p>
<h2>איזה מידע נאסף</h2>
<p>כשאתם ממלאים את טופס יצירת הקשר אנו מקבלים את הפרטים שמסרתם: שם, טלפון, דוא״ל (אם נמסר), נושא הפנייה ותוכן ההודעה. אין חובה למסור את המידע, אך בלעדיו לא נוכל לחזור אליכם. אנו ממליצים שלא לכלול בטופס פרטים רגישים — אותם נוכל לשמוע בשיחה.</p>
<h2>למה המידע משמש</h2>
<p>המידע משמש אך ורק לצורך חזרה אליכם ותיאום פגישה בעניין פנייתכם. המידע אינו נמכר, אינו מועבר לצדדים שלישיים לצורכי שיווק ואינו משמש לדיוור ללא הסכמתכם.</p>
<h2>אחסון ואבטחה</h2>
<p>הטופס נשלח בחיבור מוצפן (HTTPS) ונשמר אצל ספק אחסון האתר, Netlify, Inc., בשרתים מחוץ לישראל (בעיקר בארצות הברית), ובתיבת הדוא״ל של המשרד. Netlify משמשת כספקית שירות של המשרד ומעבדת את המידע לצורך הפעלת האתר בלבד. המשרד נוקט אמצעים סבירים לאבטחת המידע ושומר אותו רק כל עוד הדבר נדרש למטרה שלשמה נמסר.</p>
<h2>עוגיות, מדידה ופרסום</h2>
<p>האתר פועל גם ללא עוגיות. בכפוף להסכמתכם בלבד, ובאמצעות חלונית ההסכמה, אנו עשויים להפעיל שני כלים:</p>
<ul>
<li><strong>Google Analytics</strong> (Google) — סטטיסטיקה על השימוש באתר: אילו עמודים נקראים, מאיפה הגיעו הגולשים וכמה פניות התקבלו.</li>
<li><strong>Meta Pixel</strong> (Meta Platforms, מפעילת פייסבוק ואינסטגרם) — מדידת היעילות של מודעות שלנו בפייסבוק ובאינסטגרם, והצגת מודעות לגולשים שביקרו באתר.</li>
</ul>
<p>הכלים מקבלים מידע טכני על הגלישה (כגון כתובת העמוד, סוג הדפדפן ומזהי עוגיות), ואת העובדה שבוצעה פעולה כמו לחיצה על "התקשרו" או שליחת טופס. <strong>תוכן הטופס — שם, טלפון, נושא הפנייה וההודעה — אינו מועבר ל-Google או ל-Meta.</strong> המידע עשוי להיות מעובד מחוץ לישראל, בהתאם למדיניות הפרטיות של אותן חברות.</p>
<p>בחרתם? אפשר לשנות את הבחירה בכל עת דרך הקישור "הגדרות עוגיות" בתחתית כל עמוד. דחייה אינה פוגעת בשימוש באתר.</p>
<h2>מקור ההגעה לאתר</h2>
<p>כשאתם שולחים פנייה, נשמר איתה גם מקור ההגעה הכללי לאתר (למשל "פייסבוק" או "חיפוש בגוגל" ושם הקמפיין, אם הגעתם ממודעה), כדי שנדע אילו ערוצים עוזרים לאנשים למצוא אותנו. מידע זה נשמר אצל המשרד בלבד.</p>
<h2>זכויותיכם</h2>
<p>אתם רשאים לבקש לעיין במידע שנמסר על ידכם, לתקנו או למחוק אותו, בפנייה לדוא״ל <a href="mailto:{EMAIL}">{EMAIL}</a> או בטלפון <a class="ltr" href="tel:{PHONE_INTL}">{PHONE}</a>.</p>''')

def thanks():
    p = "thanks.html"
    body = page_hero(p, [("index.html","דף הבית"),(p,"תודה")], "תודה, הפנייה התקבלה", "נחזור אליך בהקדם. לעניין דחוף אפשר להתקשר ישירות.") + f'<section class="section"><div class="wrap btn-row"><a class="btn" href="tel:{PHONE_INTL}">{icon("phone")}<span class="ltr">{PHONE}</span></a><a class="btn btn--ghost" href="index.html">לדף הבית</a></div></section>'
    write(p, head(p, "תודה | עו״ד אלה רגב", "הפנייה התקבלה.", [org_schema()]).replace('content="index,follow,max-image-preview:large"','content="noindex"') + header(p) + body + footer())

def notfound():
    p = "404.html"
    body = page_hero(p, [("index.html","דף הבית"),(p,"העמוד לא נמצא")], "העמוד לא נמצא", "ייתכן שהעמוד הועבר במסגרת חידוש האתר. אפשר לחזור לדף הבית או לעבור לתחומי ההתמחות.") + '<section class="section"><div class="wrap btn-row"><a class="btn" href="index.html">לדף הבית</a><a class="btn btn--ghost" href="practice-areas.html">תחומי התמחות</a></div></section>'
    write(p, head(p, "העמוד לא נמצא | עו״ד אלה רגב", "העמוד לא נמצא.", [org_schema()]).replace('content="index,follow,max-image-preview:large"','content="noindex"').replace('href="assets/','href="/assets/').replace('src="assets/','src="/assets/') + header(p) + body + footer())

def git_date(*paths):
    """Last commit date (YYYY-MM-DD) touching any of the given paths; None if git history is unavailable."""
    import subprocess
    try:
        out = subprocess.run(["git","log","-1","--format=%cs","--",*paths], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
        return out or None
    except Exception:
        return None

def page_lastmod(p):
    """lastmod = when the page's own content last changed (not the build date)."""
    slug = p[:-5]
    for g in GUIDES:
        if g["slug"] == slug: return g["updated"]
    if p in LEGAL_UPDATED:
        d, m, y = LEGAL_UPDATED[p].split("."); return f"{y}-{m}-{d}"
    src = {"index.html": ["content/settings/home.yml","content/settings/testimonials.yml"],
           "about.html": ["content/pages/about.md"],
           "lectures.html": ["content/settings/lectures.yml"],
           "testimonials.html": ["content/settings/testimonials.yml"],
           "contact.html": ["content/settings/office.yml"],
           "epoa-check.html": ["static/assets/js/check.js"],
           "practice-areas.html": ["content/practices"],
           "guides.html": ["content/guides"]}.get(p) or ([f"content/practices/{slug}.md"] if any(x["slug"] == slug for x in PRACTICES) else ["src/build.py"])
    return git_date(*src) or TODAY

def seo_files():
    pages = ["index.html","about.html","practice-areas.html"] + [x["slug"]+".html" for x in PRACTICES] + ["guides.html", "epoa-check.html", "lectures.html"] + GUIDE_PAGES + ["testimonials.html","contact.html","accessibility.html","privacy.html"]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f'  <url><loc>{url(p)}</loc><lastmod>{page_lastmod(p)}</lastmod></url>\n' for p in pages) + "</urlset>\n"
    write("sitemap.xml", sm)
    # Owner decision 16.12.2026: allow search, assistant, ads AND training crawlers (OpenAI, Google, Perplexity, Bing).
    bots = ["OAI-SearchBot","ChatGPT-User","OAI-AdsBot","GPTBot","Googlebot","Google-Extended","Bingbot","PerplexityBot","Perplexity-User","ClaudeBot","Claude-SearchBot","Applebot","Applebot-Extended"]
    rules = "Allow: /\nDisallow: /thanks.html\nDisallow: /admin/\n"
    write("robots.txt", "".join(f"User-agent: {b}\n" for b in bots) + rules + "\nUser-agent: *\n" + rules + f"\nSitemap: {SITE}/sitemap.xml\n")
    # Netlify: redirects from the old Webydo URLs (preserves Google rankings) + apex->www
    # llms.txt — experimental convention (not an official OpenAI/Google requirement). Built only from published site data.
    lines = [f"# {FULLNAME}", "",
             f"> משרד עורכת דין ומגשרת בירושלים, עו״ד אלה רגב (עורכת דין משנת {LAWYER_SINCE}). דיני משפחה, צוואות וירושות, ייפוי כוח מתמשך, גישור, והרצאות לארגונים.", "",
             f"- טלפון: {PHONE}", f"- כתובת: {STREET}, {CITY}", f"- אתר: {SITE}/", "",
             "## תחומי עיסוק", ""] + [f"- [{x['nav']}]({url(x['slug']+'.html')})" for x in PRACTICES] + \
            ["", "## מדריכים", ""] + [f"- [{g['title'].split('|')[0].strip()}]({url(g['slug']+'.html')})" for g in GUIDES if not g.get("draft")] + \
            ["", "## עוד", "", f"- [אודות עו״ד אלה רגב]({url('about.html')})", f"- [הרצאות לארגונים]({url('lectures.html')})", f"- [יצירת קשר]({url('contact.html')})", ""]
    write("llms.txt", "\n".join(lines))
    write("_redirects", f"""# Old site URLs -> new pages (301 keeps search rankings)
/תחומי_התמחות.html      /practice-areas.html   301
/%D7%AA%D7%97%D7%95%D7%9E%D7%99_%D7%94%D7%AA%D7%9E%D7%97%D7%95%D7%AA.html  /practice-areas.html  301
/מכתבי%20תודה.html       /testimonials.html     301
/מכתבי תודה.html         /testimonials.html     301
/%D7%9E%D7%9B%D7%AA%D7%91%D7%99%20%D7%AA%D7%95%D7%93%D7%94.html  /testimonials.html  301
/index.html              /                      301
# All other domains -> the main address https://ellaregev.co.il (301 keeps search rankings).
# (www.ellaregev.co.il -> ellaregev.co.il is handled by Netlify's primary-domain setting.)
https://ellaregev.com/*           https://ellaregev.co.il/:splat  301!
https://www.ellaregev.com/*       https://ellaregev.co.il/:splat  301!
# Old domain (active once Kidum Plus transfers it and it is added to Netlify as a domain alias).
# Old page names (Hebrew URLs) are then mapped to the new pages by the path rules above.
https://ellaregevlaw.co.il/*      https://ellaregev.co.il/:splat  301!
https://www.ellaregevlaw.co.il/*  https://ellaregev.co.il/:splat  301!
""")
    write("_headers", """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Cross-Origin-Opener-Policy: same-origin-allow-popups
/assets/*
  Cache-Control: public, max-age=31536000, immutable
/*.html
  Cache-Control: public, max-age=0, must-revalidate
""")

def assets():
    os.makedirs(os.path.join(OUT,"assets/img"), exist_ok=True)
    with open(os.path.join(OUT,"assets/img/favicon.svg"),"w") as f: f.write(LOGO.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '))
    with open(os.path.join(OUT,"assets/img/logo.svg"),"w") as f: f.write(LOGO.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '))

if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(STATIC, OUT)
    bad = [x["icon"] for x in PRACTICES if x["icon"] not in ICONS] + [i for i,_,_ in LECT_TOPICS if i not in ICONS]
    if bad: raise SystemExit(f"Unknown icon(s): {bad}. Allowed: {sorted(ICONS)}")
    make_avatar()
    assets(); home(); about(); hub()
    for x in PRACTICES: practice(x)
    guides_hub()
    for g in GUIDES: guide(g)
    epoa_check()
    for lp in LPS: landing(lp)
    lectures()
    testimonials(); contact(); accessibility(); privacy(); thanks(); notfound(); seo_files()
    print("built", len(os.listdir(OUT)), "entries")
