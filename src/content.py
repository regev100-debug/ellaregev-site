# -*- coding: utf-8 -*-
"""Loads all editable site content from content/ (YAML + Markdown, edited in Decap CMS at /admin)
and exposes it under the same names the templates in build.py use.

Editors can write the token [שנים] anywhere; it becomes the live years-of-experience number."""
import os, re, glob, urllib.parse
import yaml, markdown

ROOT = os.path.join(os.path.dirname(__file__), "..")
C = os.path.join(ROOT, "content")
YT = "%%YEARS%%"          # internal placeholder: plain number in <head>, live <span> in the body
TOKEN = "[שנים]"          # what editors type

class ContentError(Exception):
    pass

def _yaml(path):
    with open(os.path.join(C, path), encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def _front(path):
    """Markdown file with YAML front matter -> (meta, body)."""
    with open(path, encoding="utf-8") as f:
        s = f.read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", s, re.S)
    if not m:
        raise ContentError(f"{os.path.relpath(path, ROOT)}: missing front matter (--- ... ---)")
    return (yaml.safe_load(m.group(1)) or {}), m.group(2)

TOKEN_RE = re.compile(r"\\?\[שנים\\?\]")   # also the CMS editor's escaped form \[שנים] / \[שנים\]

def tok(s):
    return TOKEN_RE.sub(YT, s) if isinstance(s, str) else s

def _tables(h):
    # house style for comparison tables: class "cmp", first cell of each body row is a row header
    h = h.replace("<table>", '<table class="cmp">')
    def row(m):
        return re.sub(r"<td>(.*?)</td>", r"<th>\1</th>", m.group(0), count=1)
    return re.sub(r"<tbody>.*?</tbody>", lambda b: re.sub(r"<tr>.*?</tr>", row, b.group(0), flags=re.S), h, flags=re.S)

def md(s):
    """Markdown -> HTML (headings, lists, bold, links, tables)."""
    if not s:
        return ""
    h = markdown.markdown(str(s).strip(), extensions=["tables", "sane_lists"], output_format="html")
    return tok(_tables(h))

def _req(d, keys, where):
    miss = [k for k in keys if not d.get(k)]
    if miss:
        raise ContentError(f"{where}: missing required field(s): {', '.join(miss)}")

def _faq(lst, where):
    out = []
    for i, x in enumerate(lst or []):
        _req(x, ["q", "a"], f"{where} FAQ #{i+1}")
        out.append((tok(x["q"]), md(x["a"])))
    return out

def _intl(phone):
    d = re.sub(r"\D", "", phone or "")
    return "+972" + d[1:] if d.startswith("0") else ("+" + d if d else "")

def _asset(p):
    return (p or "").lstrip("/")

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

# ---------------- locked technical settings ----------------
_t = _yaml("settings/tracking.yml")
SITE = _t["site"].rstrip("/")
META_PIXEL_ID = _t.get("meta_pixel_id") or ""
GA4_ID = _t.get("ga4_id") or ""
FB_DOMAIN_VERIFICATION = _t.get("fb_domain_verification") or ""
GSC_VERIFICATION = _t.get("gsc_verification") or ""

# ---------------- office details (CMS: "פרטי המשרד") ----------------
_o = _yaml("settings/office.yml")
_req(_o, ["phone", "mobile", "email", "address_line", "street", "city", "lawyer_since", "portrait"], "office.yml")
NAME = "עו״ד אלה רגב"
FULLNAME = "אלה רגב – עורכת דין ומגשרת"
PHONE = _o["phone"]; PHONE_INTL = _intl(PHONE)
MOBILE = _o["mobile"]; MOBILE_INTL = _intl(MOBILE)
FAX = _o.get("fax") or ""
EMAIL = _o["email"]
FACEBOOK = _o.get("facebook") or ""
ADDRESS_LINE = _o["address_line"]; STREET = _o["street"]; CITY = _o["city"]
_q = _o.get("maps_query") or ADDRESS_LINE
MAPS = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote_plus(_q)
WAZE = "https://waze.com/ul?q=" + urllib.parse.quote(_q) + "&navigate=yes"
WA = f"https://wa.me/{MOBILE_INTL.lstrip('+')}?text=" + urllib.parse.quote("שלום, אשמח לתאם שיחת ייעוץ", safe="")
LAWYER_SINCE = int(_o["lawyer_since"])
PORTRAIT = _asset(_o["portrait"])
PORTRAIT_LECTURE = _asset(_o.get("portrait_lecture") or _o["portrait"])
AVATAR = "assets/img/gen/avatar.jpg"     # generated from PORTRAIT at build time
OPENING_HOURS = [(h["days"], h["opens"], h["closes"]) for h in (_o.get("opening_hours") or []) if h.get("days")]
ARRIVAL_NOTES = [tok(x) for x in (_o.get("arrival_notes") or []) if x]
FEE_POLICY = tok(_o.get("fee_policy") or "")

# ---------------- testimonials / home ----------------
TESTIMONIALS = [(tok(x["text"]), x.get("signature") or "מכתב תודה")
                for x in (_yaml("settings/testimonials.yml").get("testimonials") or []) if x.get("text")]
if not TESTIMONIALS:
    raise ContentError("testimonials.yml: at least one testimonial is required")
_h = _yaml("settings/home.yml")
HOME_FAQ = _faq(_h.get("faq"), "home.yml")
EXTRA_TOPICS = [x for x in (_h.get("extra_topics") or []) if x]

# ---------------- M3 service-page blocks (all optional) ----------------
def _m3(m, where):
    """Optional structured blocks: short answer, who it's for, documents, misconceptions, official sources, reviewed date."""
    out = {"short_answer": md(m.get("short_answer")),
           "who_for": [tok(x) for x in (m.get("who_for") or []) if x],
           "documents": [tok(x) for x in (m.get("documents") or []) if x],
           "misconceptions": [], "sources": [], "reviewed": str(m["reviewed"])[:10] if m.get("reviewed") else ""}
    for i, x in enumerate(m.get("misconceptions") or []):
        _req(x, ["myth", "fact"], f"{where} misconception #{i+1}")
        out["misconceptions"].append((tok(x["myth"]), md(x["fact"])))
    for i, x in enumerate(m.get("sources") or []):
        _req(x, ["title", "url"], f"{where} source #{i+1}")
        if not str(x["url"]).startswith("https://"):
            raise ContentError(f"{where} source #{i+1}: url must start with https://")
        out["sources"].append((tok(x["title"]), x["url"]))
    return out

# ---------------- about page ----------------
_am, _ab = _front(os.path.join(C, "pages", "about.md"))
_req(_am, ["title", "description", "h1", "lead"], "about.md")
ABOUT = {"title": tok(_am["title"]), "desc": tok(_am["description"]), "h1": tok(_am["h1"]),
         "lead": tok(_am["lead"]), "body": md(_ab).replace("<h2>", '<h2 class="mt-0">', 1)}

# ---------------- lectures ----------------
_l = _yaml("settings/lectures.yml")
_req(_l, ["h1", "lead", "title", "description"], "lectures.yml")
LECT = {"h1": tok(_l["h1"]), "lead": tok(_l["lead"]), "title": tok(_l["title"]), "desc": tok(_l["description"]),
        "intro": md(_l.get("intro")).replace("<h2>", '<h2 class="mt-0">', 1), "how": md(_l.get("how_it_works")),
        "audiences": [tok(x) for x in (_l.get("audiences") or []) if x], **_m3(_l, "lectures.yml")}
LECT_TOPICS = [(x.get("icon") or "book", tok(x["title"]), tok(x.get("text") or "")) for x in (_l.get("topics") or []) if x.get("title")]
LECT_FAQ = _faq(_l.get("faq"), "lectures.yml")

# ---------------- practice areas (8 fixed pages; text editable) ----------------
PRACTICES = []
for f in glob.glob(os.path.join(C, "practices", "*.md")):
    m, body = _front(f)
    where = "practices/" + os.path.basename(f)
    _req(m, ["slug", "nav", "icon", "h1", "title", "description", "lead", "card"], where)
    PRACTICES.append({"slug": m["slug"], "order": m.get("order", 99), "icon": m["icon"], "nav": tok(m["nav"]),
                      "h1": tok(m["h1"]), "card": tok(m["card"]), "title": tok(m["title"]), "desc": tok(m["description"]),
                      "lead": tok(m["lead"]), "body": md(body), "faq": _faq(m.get("faq"), where), **_m3(m, where)})
PRACTICES.sort(key=lambda x: (x["order"], x["slug"]))

# ---------------- guides (articles; editors can add new ones) ----------------
CLUSTERS = {"epoa": {"name": "ייפוי כוח מתמשך ואפוטרופסות", "pillar": "enduring-poa.html"},
            "wills": {"name": "צוואות וירושות", "pillar": "wills-inheritance.html"}}
GUIDES = []
for f in glob.glob(os.path.join(C, "guides", "*.md")):
    m, body = _front(f)
    where = "guides/" + os.path.basename(f)
    if m.get("draft"):
        continue
    _req(m, ["slug", "cluster", "h1", "title", "description", "lead", "date"], where)
    if not SLUG.match(str(m["slug"])):
        raise ContentError(f"{where}: slug '{m['slug']}' must be English lowercase letters, digits and dashes")
    if m["cluster"] not in CLUSTERS:
        raise ContentError(f"{where}: cluster must be one of {list(CLUSTERS)}")
    date = str(m["date"])[:10]
    GUIDES.append({"slug": m["slug"], "order": m.get("order", 999), "cluster": m["cluster"], "date": date,
                   "updated": str(m.get("updated") or date)[:10], "h1": tok(m["h1"]), "title": tok(m["title"]),
                   "desc": tok(m["description"]), "lead": tok(m["lead"]),
                   "summary": [tok(x) for x in (m.get("summary") or []) if x],
                   "body": md(body), "faq": _faq(m.get("faq"), where)})
GUIDES.sort(key=lambda x: (x["order"], x["date"], x["slug"]))
PUBLISHED = max([g["date"] for g in GUIDES] or ["2026-11-15"])

_slugs = [p["slug"] for p in PRACTICES] + [g["slug"] for g in GUIDES]
_dup = {s for s in _slugs if _slugs.count(s) > 1}
if _dup:
    raise ContentError(f"duplicate page address (slug): {', '.join(sorted(_dup))}")
