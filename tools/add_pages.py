"""Builds the guide pages in tools/pages/ and lists them in sitemap.xml.
Run after tools/build.py, from the repo root: python3 tools/add_pages.py
page() is also the template for Markdown articles (tools/build_articles.py)."""
import glob, hashlib, json, os, re
C = json.load(open("tools/pages/site.json"))
D = C["domain"]
def footer():
    cols = "".join(f"<div>" + "".join(f"<h4{' style=\"margin-top:28px\"' if i else ''}>{h}</h4>" + "".join(f'<a href="{u}">{t}</a>' for u, t in links) for i, (h, links) in enumerate(col)) + "</div>\n" for col in C["footer"])
    offices = "".join(f'<p>{n}<br>{a}<br>{c}<br><a href="tel:{t}" style="display:inline">{p}</a></p>' for n, a, c, p, t in C["offices"])
    return f'''<footer><div class="wrap">
<div><b class="f">Rich Rochlin</b><p>{C["tagline"]}</p><p>Rich Rochlin Law Group, LLC<br><a href="https://www.richrochlinlaw.com/" style="display:inline">richrochlinlaw.com</a></p></div>
{cols}<div><h4>Offices</h4>{offices}</div>
{C["legal"]}
</div></footer>'''
def esc(s): return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")
def page(fn, title, desc, crumb, h1, body, published, modified, css=""):
    cssv = hashlib.md5(open("style.css", "rb").read()).hexdigest()[:8]
    url = f"{D}/{fn}"; img = f"{D}/img/share.jpg"; t, d = esc(title), esc(desc)
    body = body.replace("{CRUMBS}", f'<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a> &nbsp;/&nbsp; {esc(crumb)}</nav>').replace("{CTA}", C["cta"])
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": D + "/"}, {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]},
        {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "url": url, "image": img,
         "author": {"@type": "Person", "@id": D + "/#rich", "name": "Rich Rochlin", "url": D + "/about.html"}, "publisher": {"@type": "Organization", "@id": D + "/#firm", "name": "Rich Rochlin Law Group, LLC"},
         "datePublished": published, "dateModified": modified, "inLanguage": "en-US"}]
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x).replace('<', chr(92) + 'u003c')}</script>' for x in ld)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{C["og"]}"><meta property="og:locale" content="en_US"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{img}">
<meta name="geo.region" content="US-CT">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="{C["theme"]}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{C["fonts"]}" rel="stylesheet">
<link rel="stylesheet" href="style.css?v={cssv}">{css}
{lds}
</head>
<body>
{C["header"]}
<main>
{body}</main>
{footer()}
{C["scripts"]}
</body>
</html>'''
def main():
    sm = open("sitemap.xml").read()
    for path in sorted(glob.glob("tools/pages/*.html")):
        fn = os.path.basename(path); src = open(path).read()
        title, desc, crumb = [re.search(rf"<!-- {k}: (.*?) -->", src)[1] for k in ("title", "desc", "crumb")]
        body = re.sub(r"<!--.*?-->\n", "", src)
        h1 = re.search(r"<h1>(.*?)</h1>", body)[1]
        open(fn, "w").write(page(fn, title, desc, crumb, h1, body, C["date"], C["date"]))
        url = f"{D}/{fn}"
        if url not in sm:
            sm = sm.replace("</urlset>", f'  <url><loc>{url}</loc><lastmod>{C["date"]}</lastmod></url>\n</urlset>')
    open("sitemap.xml", "w").write(sm)
if __name__ == "__main__":
    main()
