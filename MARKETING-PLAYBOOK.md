# Facebook ↔ site ↔ Google: how the pieces work together

**Short version:** Facebook ads don't raise Google rankings directly. The two are connected through **content and measurement**:

1. Every guide on the site has its own Facebook share image, so it can go out as an organic post or an ad.
2. People who arrive from Facebook land on fast pages. Every phone, WhatsApp or form contact is counted as a conversion (only after the visitor accepts cookies).
3. Every lead from the form arrives with its source attached: campaign, landing page, and whether it came from Facebook or Google.
4. Once a month, Search Console shows which questions people search on Google. Use those questions for the next guide and the next ad. Facebook results show which topics get a response, and those topics are worth expanding in the next guide.

## One-time setup (≈1 hour)
| Step | Where | Then |
|---|---|---|
| Create Pixel | Meta Events Manager → Connect data → Web | Put the ID in `META_PIXEL_ID` in `src/content.py` |
| Verify domain | Meta Business Settings → Brand safety → Domains → meta tag | Put the value in `FB_DOMAIN_VERIFICATION` |
| GA4 property | analytics.google.com | Put `G-…` in `GA4_ID`; mark `generate_lead` as a key event |
| Search Console | search.google.com/search-console | `GSC_VERIFICATION`, submit `sitemap.xml` |
| Rebuild + deploy | `python3 src/build.py` → redeploy `dist/` | The consent banner appears automatically once any ID is set |
| Facebook Page | Page settings | Website: `https://ellaregev.co.il/?utm_source=facebook&utm_medium=page`; button "Contact us" → `contact.html?utm_source=facebook&utm_medium=page_button` |

**Check Meta's category flag.** After the Pixel is live, look in Events Manager to see whether Meta has classified the site under a restricted category. If it has, fewer conversion events will be usable for optimization. In that case, optimize for landing-page views and count leads through the form's source fields.

## Events the site sends (only after consent)
| Action | Meta | GA4 |
|---|---|---|
| Any page | PageView | page_view |
| Click on phone / WhatsApp / email | Contact | contact_click (method) |
| Form sent successfully | Lead | generate_lead |
| Share button | — | share (method) |

The form's content (name, phone, topic, message) is **never** sent to Meta or Google. That is deliberate: it matters for privacy law and for Meta's sensitive-data rules.

## UTM naming (use exactly this format)
`?utm_source=facebook&utm_medium=paid_social&utm_campaign=<topic>_<audience>_<yyyymm>&utm_content=<creative>`
- Example: `lp-epoa.html?utm_source=facebook&utm_medium=paid_social&utm_campaign=epoa_parents_202612&utm_content=video1`
- For organic posts, use `utm_medium=organic_social`.

## Campaign structure (v1: keep it small)
| Campaign | Landing page | Audience | Creative |
|---|---|---|---|
| EPOA — adult children | `lp-epoa.html` | Jerusalem + 30 km, ages 40–65 | "Talking to your parents about an Enduring Power of Attorney" (guide-based) |
| EPOA — planners 60+ | `lp-epoa.html` | Jerusalem + 30 km, 60+ | "You decide today" |
| Wills / mutual will | `lp-wills.html` | Jerusalem + 30 km, 50+ | Mutual-will guide |
| Retargeting (later) | relevant guide | Visitors of EPOA/wills pages, 30 days (consented only) | Short testimonial-free reminder |

Start with a small daily budget per campaign. Judge results on **leads** (form + calls), not clicks.

## Organic content rhythm
- **One guide every two weeks**, then a Facebook post the same day linking to it. The page's share image appears automatically.
- **Topic source:** Search Console queries, plus the questions clients actually ask in meetings.
- **Pin the EPOA guide** on the Facebook page.

## Compliance guardrails (Israel)
- **Israel Bar ethics rules:** no promises of results, no "best/leading" claims, keep posts dignified. The Bar's National Ethics Committee issued new social-media guidance in Aug 2026.
- **No client photos or identifying stories** without explicit written consent.
- **Testimonials:** the anonymous thank-you letters on the site are from the old site. Ella should confirm she is comfortable using them in ads. If in doubt, keep them on the site only.
- **Privacy (Amendment 13):** tracking stays behind the consent banner. Do not upload customer lists to Meta without a lawful basis and an updated privacy notice.
