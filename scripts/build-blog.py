#!/usr/bin/env python3
"""
Builds the blog from content/blog/articles.json.

  python3 scripts/build-blog.py

It writes:
  public/blog/<slug>.html      one page per published article
  public/blog.html             the blog index
  public/sitemap.xml           blog entries refreshed
  public/llms.txt              article list refreshed
  content/blog/PUBLISHING-LOG.md   word counts and status

Only the Python standard library is used. Run it again after any edit to articles.json.

To publish an article that is on hold, set "hold": false in articles.json and run this script.
Internal links to it are then added to every article that should link to it.

To add a featured image, save the photo as public/assets/img/blog/<slug>.jpg (or .webp / .png).
The next build shows it on the page and adds it to the Article structured data.
"""
import html, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
SITE = "https://www.phronesisreaders.club"
DATA = json.loads((ROOT / "content/blog/articles.json").read_text(encoding="utf-8"))
BY_N = {a["n"]: a for a in DATA}
LIVE = {a["n"]: a for a in DATA if not a.get("hold")}

# Posts that already existed and are not part of the 50 article pack.
EXTRA_POSTS = [
    dict(slug="how-to-join-a-book-club-in-nigeria", title="How to Join a Book Club in Nigeria",
         excerpt="What to look for in a Nigerian book club, how to join one online, and how to get value from your first month."),
]

esc = lambda s: html.escape(s, quote=True)
TAG = re.compile(r"<[^>]+>")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def nice_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def plain(s):
    return html.unescape(TAG.sub("", s))


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", plain(s).lower()).strip("-")
    return s[:60] or "section"


def fix_href(h):
    """Make links to this site relative so they work on any domain."""
    return h.replace(SITE, "") or "/"


def clean_html(h):
    h = re.sub(r'href="([^"]+)"', lambda m: 'href="%s"' % fix_href(m.group(1)), h)
    # keep trailing punctuation outside the link
    h = re.sub(r'([,.;:]+)(</strong>|</em>)?</a>', lambda m: (m.group(2) or '') + '</a>' + m.group(1), h)
    # external links open in a new tab
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    return h


def image_for(a):
    for ext in ("jpg", "jpeg", "webp", "png"):
        f = PUBLIC / "assets/img/blog" / f"{a['slug']}.{ext}"
        if f.exists():
            return f"/assets/img/blog/{a['slug']}.{ext}"
    return None


# ---------- page pieces ----------
base = (PUBLIC / "blog.html").read_text(encoding="utf-8")
if "<!--prc-blog-generated-->" in base:
    base = (ROOT / "content/blog/archive/blog-index.2026-12-28.html").read_text(encoding="utf-8")
NAV = re.search(r"<nav class=\"prc-nav\".*?</nav>", base, re.S).group(0)
FOOT = re.search(r"<footer class=\"prc-footer\">.*?</footer>", base, re.S).group(0)
FOOT = FOOT.replace('<li><a href="/blog">Blog</a><a href="/contact">Contact</a></li>',
                    '<li><a href="/blog">Blog</a></li>\n          <li><a href="/contact">Contact</a></li>')

HEAD_LINKS = ('<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">'
              '<link rel="preconnect" href="https://fonts.googleapis.com">'
              '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
              '<link href="https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,400;0,500;0,600;0,700;0,800;0,900;1,600&amp;display=swap" rel="stylesheet">'
              '<link rel="stylesheet" href="/assets/css/site.css">'
              '<link rel="stylesheet" href="/assets/css/contact.css">'
              '<link rel="stylesheet" href="/assets/css/blog.css">')


def page(title, desc, canonical, og_type, ld, body, image=None, extra_meta=""):
    img_meta = f'<meta property="og:image" content="{esc(SITE + image)}"><meta name="twitter:card" content="summary_large_image">' if image \
        else '<meta name="twitter:card" content="summary">'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:site_name" content="Phronesis Readers Club"><meta property="og:type" content="{og_type}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canonical}">{img_meta}{extra_meta}
{HEAD_LINKS}
<script type="application/ld+json">
{json.dumps(ld, indent=2, ensure_ascii=False)}
</script>
</head>
<body>
<div id="prc-contact">
{NAV}
{body}
{FOOT}
</div>
<script src="/assets/js/contact.js"></script>
<script src="/assets/js/site.js"></script>
</body>
</html>
"""


# ---------- article body ----------
def split_sections(blocks):
    """Return (intro_blocks, [(h2_html, [blocks])...])."""
    intro, secs = [], []
    for b in blocks:
        if b["t"] == "h2":
            secs.append([b["html"], []])
        elif secs:
            secs[-1][1].append(b)
        else:
            intro.append(b)
    return intro, secs


def render_blocks(blocks, lead_first=False, h3_ids=False):
    out, i, first = [], 0, True
    while i < len(blocks):
        b = blocks[i]
        t = b["t"]
        if t in ("p", "boldp"):
            txt = plain(b["html"]).strip()
            if txt == "READ. THINK. BECOME.":
                out.append(f'<p class="bl-tag">{esc(txt)}</p>')
            else:
                cls = ' class="lead"' if (lead_first and first) else ""
                out.append(f"<p{cls}>{clean_html(b['html'])}</p>")
            first = False
        elif t == "h3":
            out.append(f"<h3>{b['html']}</h3>")
            first = False
        elif t == "li":
            ordered = b.get("num")
            items = []
            while i < len(blocks) and blocks[i]["t"] == "li" and bool(blocks[i].get("num")) == bool(ordered):
                items.append(f"<li>{clean_html(blocks[i]['html'])}</li>")
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            first = False
            continue
        elif t == "table":
            rows = b["rows"]
            head, body = rows[0], rows[1:]
            th = "".join(f'<th scope="col">{esc(c)}</th>' for c in head)
            trs = []
            for r in body:
                cells = [f'<th scope="row">{esc(r[0])}</th>'] + [f"<td>{esc(c)}</td>" for c in r[1:]]
                trs.append("<tr>" + "".join(cells) + "</tr>")
            out.append(f'<div class="bl-tablewrap"><table><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>')
            first = False
        i += 1
    return "\n".join(out)


def inline_link(blocks, phrase, href):
    """Link the first plain-text occurrence of phrase inside a paragraph. Returns True if done."""
    pat = re.compile(r"(?<![\w-])(" + re.escape(phrase) + r")(?![\w-])", re.I)
    for b in blocks:
        if b["t"] not in ("p", "boldp"):
            continue
        parts = re.split(r"(<a\b.*?</a>|<[^>]+>)", b["html"])
        depth_a = False
        for k, part in enumerate(parts):
            if part.startswith("<") or not part:
                continue
            if pat.search(part):
                parts[k] = pat.sub(lambda m: f'<a href="{href}">{m.group(1)}</a>', part, count=1)
                b["html"] = "".join(parts)
                return True
    return False


def word_count(a):
    n = 0
    intro, secs = split_sections(a["blocks"])
    groups = [intro] + [s[1] for s in secs if not re.match(r"Reference", plain(s[0]))]
    heads = [plain(s[0]) for s in secs if not re.match(r"Reference", plain(s[0]))]
    for g in groups:
        for b in g:
            if b["t"] == "table":
                n += sum(len(c.split()) for r in b["rows"] for c in r)
            else:
                n += len(plain(b["html"]).split())
    n += sum(len(h.split()) for h in heads)
    return n


def build_article(a):
    import copy
    blocks = copy.deepcopy(a["blocks"])
    intro, secs = split_sections(blocks)

    # internal links: inline when the wording already sits in the text, otherwise "Keep reading" cards
    cards = []
    scan = intro + [b for s in secs if not re.match(r"Reference", plain(s[0])) for b in s[1]]
    existing = set(re.findall(r'href="([^"]+)"', " ".join(b["html"] for b in scan if b["t"] not in ("table",))))
    for ln in a["links"]:
        tgt = LIVE.get(ln["target"])
        if not tgt:
            continue  # target not live yet
        href = f"/blog/{tgt['slug']}"
        if href in existing or SITE + href in existing:
            continue
        w = ln.get("wording")
        if w and w.lower().startswith("add as each"):
            w = None
        if w and inline_link(scan, w, href):
            continue
        cards.append((w, tgt))

    # sections
    toc, body_parts, refs_html, perspective_seen = [], [], "", False
    used = set()

    def hid(h):
        base_id = slugify(h)
        i, cand = 2, base_id
        while cand in used:
            cand = f"{base_id}-{i}"; i += 1
        used.add(cand)
        return cand

    if intro:
        body_parts.append(render_blocks(intro, lead_first=True))
    for h2, bl in secs:
        ht = plain(h2)
        sid = hid(ht)
        inner = render_blocks(bl)
        if ht.startswith("Reference"):
            refs_html = f'<section class="bl-refs"><h2 id="{sid}">{esc(ht)}</h2>\n{inner}</section>'
            continue
        if ht.startswith("The Phronesis Perspective"):
            toc.append((sid, ht))
            body_parts.append(f'<aside class="bl-perspective"><h2 id="{sid}">{esc(ht)}</h2>\n{inner}</aside>')
        elif ht in ("Read with Phronesis", "Read, think, become"):
            body_parts.append(f'<aside class="bl-cta"><h2 id="{sid}">{esc(ht)}</h2>\n{inner}</aside>')
        elif ht == "Frequently asked questions":
            toc.append((sid, ht))
            body_parts.append(f'<section class="bl-faq"><h2 id="{sid}">{esc(ht)}</h2>\n{inner}</section>')
        else:
            toc.append((sid, ht))
            body_parts.append(f'<section><h2 id="{sid}">{esc(ht)}</h2>\n{inner}</section>')

    toc_html = ""
    if len(toc) >= 5:
        items = "".join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in toc)
        toc_html = f'<details class="bl-toc" open><summary>In this article</summary><ol>{items}</ol></details>'

    # place TOC after the intro
    intro_html = body_parts[0] if intro else ""
    rest = body_parts[1:] if intro else body_parts
    article_inner = "\n".join([intro_html, toc_html] + rest + [refs_html])

    words = word_count(a)
    mins = max(1, math.ceil(words / 220))
    image = image_for(a)

    meta_bits = ["<span>Phronesis Readers Club</span>", f"<span>Published {nice_date(a['date_published'])}</span>"]
    if a["date_modified"] != a["date_published"]:
        meta_bits.append(f"<span>Updated {nice_date(a['date_modified'])}</span>")
    meta_bits.append(f"<span>{mins} min read</span>")

    fig = ""
    if image:
        fig = f'<figure class="bl-figure"><img src="{image}" alt="{esc(a["alt"])}" width="1200" height="675" loading="eager"></figure>'

    related = ""
    if cards:
        cs = []
        for w, tgt in cards:
            kick = (w[:1].upper() + w[1:]) if w else "Related article"
            cs.append(f'<li><a class="bl-card" href="/blog/{tgt["slug"]}"><span class="bl-kicker">{esc(kick)}</span>'
                      f'<span class="bl-ct">{esc(tgt["title"])}</span></a></li>')
        related = f'<aside class="bl-related" aria-label="Keep reading"><h2>Keep reading</h2><ul class="bl-cards">{"".join(cs)}</ul></aside>'

    body = f"""<header class="bl-hero"><div class="bl-hero-inner">
<div class="bl-crumb"><a href="/blog">Blog</a><span class="bl-sep">/</span><span class="bl-chip">{esc(a["cluster_name"])}</span></div>
<h1>{esc(a["title"])}</h1>
<p class="bl-dek">{esc(a["excerpt"])}</p>
<div class="bl-meta">{''.join(meta_bits)}</div>
</div></header>
{fig}
<main><article class="bl-body">
{article_inner}
</article>
{related}</main>"""

    url = f"{SITE}/blog/{a['slug']}"
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": a["title"],
        "description": a["meta"],
        "mainEntityOfPage": url,
    }
    if image:
        ld["image"] = SITE + image
    ld.update({
        "author": {"@type": "Organization", "name": "Phronesis Readers Club"},
        "publisher": {"@type": "Organization", "name": "Phronesis Readers Club",
                      "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/img/logo.png"}},
        "datePublished": a["date_published"],
        "dateModified": a["date_modified"],
    })
    extra = (f'<meta property="article:published_time" content="{a["date_published"]}">'
             f'<meta property="article:modified_time" content="{a["date_modified"]}">')
    doc = page(a["seo_title"], a["meta"], url, "article", ld, body, image, extra)
    return doc, words, mins, len(cards)


# ---------- index ----------
def card_html(a, pillar=False):
    mins = max(1, math.ceil(word_count(a) / 220))
    kick = '<span class="bl-kicker">Pillar guide</span>' if a["pillar"] else ""
    cls = "bl-card bl-pillar" if pillar else "bl-card"
    return (f'<li><a class="{cls}" href="/blog/{a["slug"]}">{kick}'
            f'<span class="bl-ct">{esc(a["title"])}</span><span class="bl-cx">{esc(a["excerpt"])}</span>'
            f'<span class="bl-cm">{mins} min read</span></a></li>')


def build_index():
    pillars = [a for a in DATA if a["pillar"] and not a.get("hold")]
    sections = [f'<section class="bl-sec"><div class="bl-sec-head"><h2>Start here</h2><span>The pillar guides</span></div>'
                f'<ul class="bl-cards">{"".join(card_html(a, True) for a in pillars)}</ul></section>']
    names = {}
    for a in DATA:
        names.setdefault(a["cluster"], a["cluster_name"])
    for c in sorted(names):
        items = [a for a in DATA if a["cluster"] == c and not a["pillar"] and not a.get("hold")]
        if not items:
            continue
        sections.append(f'<section class="bl-sec"><div class="bl-sec-head"><h2>{esc(names[c])}</h2>'
                        f'<span>{len(items)} article{"s" if len(items) != 1 else ""}</span></div>'
                        f'<ul class="bl-cards">{"".join(card_html(a) for a in items)}</ul></section>')
    if EXTRA_POSTS:
        cs = "".join(f'<li><a class="bl-card" href="/blog/{p["slug"]}"><span class="bl-kicker">From the club</span>'
                     f'<span class="bl-ct">{esc(p["title"])}</span><span class="bl-cx">{esc(p["excerpt"])}</span></a></li>'
                     for p in EXTRA_POSTS)
        sections.append(f'<section class="bl-sec"><div class="bl-sec-head"><h2>More from the club</h2></div><ul class="bl-cards">{cs}</ul></section>')
    total = sum(1 for a in DATA if not a.get("hold")) + len(EXTRA_POSTS)
    body = f"""<header class="bl-hero"><div class="bl-hero-inner bl-wide">
<div class="bl-crumb"><span class="bl-chip">The Phronesis blog</span></div>
<h1>Read. Think. Become.</h1>
<p class="bl-dek">Practical guides on reading, wisdom, leadership and learning together, written for readers and emerging leaders across Africa and beyond. {total} articles and growing.</p>
</div></header>
<main class="bl-index"><!--prc-blog-generated-->{"".join(sections)}</main>"""
    ld = {"@context": "https://schema.org", "@type": "Blog", "headline": "Reading and Leadership Blog",
          "description": "Articles on reading habits, wisdom, African leadership and learning communities from Phronesis Readers Club.",
          "url": SITE + "/blog",
          "publisher": {"@type": "Organization", "name": "Phronesis Readers Club", "url": SITE + "/"}}
    return page("Reading and Leadership Blog | Phronesis Readers Club", ld["description"], SITE + "/blog", "website", ld, body)


# ---------- run ----------
def main():
    log = ["# Blog publishing log", "",
           "Built by `scripts/build-blog.py` from `content/blog/articles.json`.", "",
           "| # | Title | URL | Words | Min | Status | Featured image | Keep reading cards |",
           "|---|-------|-----|------:|----:|--------|----------------|-------------------:|"]
    total = 0
    for a in DATA:
        status = "HOLD (not published)" if a.get("hold") else ("Updated existing page" if a.get("updates_existing") else "Published")
        if a.get("hold"):
            log.append(f"| {a['n']} | {a['title']} | /blog/{a['slug']} | {word_count(a)} | | {status} | n/a | |")
            continue
        doc, words, mins, ncards = build_article(a)
        (PUBLIC / "blog" / f"{a['slug']}.html").write_text(doc, encoding="utf-8")
        total += words
        img = "yes" if image_for(a) else "missing"
        log.append(f"| {a['n']} | {a['title']} | /blog/{a['slug']} | {words} | {mins} | {status} | {img} | {ncards} |")
    (PUBLIC / "blog.html").write_text(build_index(), encoding="utf-8")
    (ROOT / "content/blog/PUBLISHING-LOG.md").write_text("\n".join(log) + f"\n\nTotal words published: {total}\n", encoding="utf-8")

    # sitemap
    sm = (PUBLIC / "sitemap.xml").read_text(encoding="utf-8")
    sm = re.sub(r"\s*<url><loc>[^<]*/blog/[^<]*</loc>(?:<lastmod>[^<]*</lastmod>)?</url>", "", sm)
    add = []
    for a in DATA:
        if a.get("hold"):
            continue
        add.append(f"  <url><loc>{SITE}/blog/{a['slug']}</loc><lastmod>{a['date_modified']}</lastmod></url>")
    for p in EXTRA_POSTS:
        add.append(f"  <url><loc>{SITE}/blog/{p['slug']}</loc></url>")
    sm = sm.replace("</urlset>", "\n".join(add) + "\n</urlset>")
    (PUBLIC / "sitemap.xml").write_text(sm, encoding="utf-8")

    # llms.txt
    ll = (PUBLIC / "llms.txt").read_text(encoding="utf-8")
    head = ll.split("## Articles")[0].rstrip() + "\n\n## Articles\n"
    lines = [f"- [{a['title']}]({SITE}/blog/{a['slug']})" for a in DATA if not a.get("hold")]
    lines += [f"- [{p['title']}]({SITE}/blog/{p['slug']})" for p in EXTRA_POSTS]
    (PUBLIC / "llms.txt").write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    print(f"Built {sum(1 for a in DATA if not a.get('hold'))} articles, {total} words.")


if __name__ == "__main__":
    main()
