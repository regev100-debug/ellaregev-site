"""Check every page's JSON-LD against Google's required/recommended properties for the types we use."""
import json, re, glob, os, sys
D = "/home/claude/build/dist"
REQ = {
 "Article": ["headline","image","datePublished","author"],
 "FAQPage": ["mainEntity"],
 "BreadcrumbList": ["itemListElement"],
 "LegalService": ["name","address","telephone","url"],
 "Person": ["name"],
 "WebSite": ["name","url"],
 "Service": ["name","provider"],
 "CollectionPage": ["name","url"],
}
REC = {"LegalService":["image","geo","openingHoursSpecification","priceRange"], "Article":["dateModified","publisher"]}
problems, warn, types = [], {}, {}
for f in sorted(glob.glob(D+"/*.html")):
    h = open(f, encoding="utf-8").read()
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    if not blocks: problems.append((os.path.basename(f), "no JSON-LD")); continue
    for b in blocks:
        try: data = json.loads(b)
        except Exception as e: problems.append((os.path.basename(f), "invalid JSON: %s" % e)); continue
        nodes = data.get("@graph", [data])
        ids = {n.get("@id") for n in nodes if n.get("@id")}
        for n in nodes:
            ts = n["@type"] if isinstance(n["@type"], list) else [n["@type"]]
            for t in ts:
                types[t] = types.get(t,0)+1
                for k in REQ.get(t, []):
                    if not n.get(k): problems.append((os.path.basename(f), f"{t} missing {k}"))
                for k in REC.get(t, []):
                    if not n.get(k): warn.setdefault(f"{t} lacks recommended '{k}'", set()).add(os.path.basename(f))
            # dangling @id refs
            for k,v in n.items():
                if isinstance(v, dict) and set(v)=={"@id"} and v["@id"] not in ids and not v["@id"].endswith("/guides.html"):
                    problems.append((os.path.basename(f), f"{ts[0]}.{k} -> unresolved {v['@id']}"))
            if "FAQPage" in ts:
                for q in n["mainEntity"]:
                    if not q.get("name") or not q.get("acceptedAnswer",{}).get("text"): problems.append((os.path.basename(f),"FAQ item incomplete"))
            if "BreadcrumbList" in ts:
                for it in n["itemListElement"]:
                    if not it.get("item","").startswith("https://"): problems.append((os.path.basename(f),"breadcrumb item not absolute"))
print("types:", types)
print("ERRORS:", len(problems)); [print("  ",p) for p in problems[:40]]
print("WARNINGS:"); [print("  ",k, "->", len(v), "pages") for k,v in warn.items()]
