"""Builds the publishable site: every existing page as is, plus one page per Markdown
article in content/articles/.

    python3 tools/build_articles.py            writes the site to _site/
    python3 tools/build_articles.py --out DIR  writes it somewhere else

Nothing in the repository is changed. An article at content/articles/my-topic.md becomes
/my-topic.html with the same template as the guide pages (tools/add_pages.py), and is added
to the published sitemap.xml. If any article has a problem, nothing is built and every
problem is listed. Standard library only."""
import argparse, datetime, glob, hashlib, html, json, os, re, shutil, subprocess, sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import add_pages
from markdown_lite import MarkdownError, render

CONTENT = "content/articles"
# Repository files that are not part of the website.
PRIVATE = ("content/", "tools/", ".github/", "README.md", ".gitignore", "netlify.toml")
D = add_pages.D
CFG = json.loads(Path("tools/articles.json").read_text(encoding="utf-8"))

TITLE = ("title", "headline")
SEO_TITLE = ("seotitle", "metatitle")
DESC = ("description", "seodescription", "metadescription", "summary", "excerpt")
DATE = ("date", "pubdate", "publishdate", "publisheddate", "publishedat", "datepublished", "published")
UPDATED = ("updated", "updateddate", "updatedat", "lastmod", "lastmodified", "modified", "datemodified")
CRUMB = ("crumb", "breadcrumb")

INLINE = set("a b strong i em u s del ins sub sup small mark code kbd abbr cite q span br img".split())
BLOCK = set("p h1 h2 h3 h4 h5 h6 ul ol li dl dt dd blockquote pre hr table thead tbody tfoot tr th td caption "
            "details summary figure figcaption div section article".split())
VOID = {"br", "hr", "img"}
UNWRAP = {"span", "div", "section", "article"}
ATTRS = {"a": {"href", "title"}, "img": {"src", "alt", "title", "width", "height"}, "ol": {"start"},
         "th": {"colspan", "rowspan", "align"}, "td": {"colspan", "rowspan", "align"}, "details": {"open"}, "abbr": {"title"}}


class Problem(ValueError):
    pass


def front_matter(src):
    """Reads the YAML fields an article uses: plain, quoted and block text. Lists and nested
    fields (tags, sources, images) are skipped."""
    src = src.lstrip("\ufeff").replace("\r\n", "\n")
    if src.startswith("+++"):
        raise Problem("the settings block uses +++ (TOML); use --- (YAML)")
    m = re.match(r"---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", src, re.S | re.M)
    if not m:
        if re.match(r"---[ \t]*\n[ \t]*[\w-]+[ \t]*:", src):
            raise Problem("the settings block at the top is opened with --- but never closed")
        return {}, src
    data, lines, i = {}, m[1].split("\n"), 0
    while i < len(lines):
        kv = re.match(r"([A-Za-z_][\w-]*)[ \t]*:(?:[ \t]+(.*))?$", lines[i])
        i += 1
        if not kv:
            continue
        key, val = re.sub(r"[_-]", "", kv[1]).lower(), (kv[2] or "").strip()
        more = []
        while i < len(lines) and (not lines[i].strip() or lines[i][0] in " \t"):
            more.append(lines[i].strip())
            i += 1
        if re.fullmatch(r"[>|][+-]?\d?", val):
            val = " ".join(x for x in more if x)
        elif val[:1] in "\"'" and val:
            q = val[0]
            val = " ".join([val] + [x for x in more if x])
            s = re.match(r'"((?:[^"\\]|\\.)*)"|\'((?:[^\']|\'\')*)\'', val)
            if not s:
                raise Problem(f"the '{kv[1]}' setting has an unclosed {q} quote")
            val = re.sub(r'\\(["\\/])', r"\1", s[1]) if s[1] is not None else s[2].replace("''", "'")
        elif val[:1] in "[{":
            continue
        else:
            val = re.sub(r"(?:^|\s)#.*$", "", val)
            if val:
                val = " ".join([val] + [x for x in more if x and not x.startswith("#")])
        if val and val not in ("null", "~"):
            data.setdefault(key, val.strip())
    return data, src[m.end():]


def pick(data, names):
    return next((data[n] for n in names if data.get(n)), None)


def day(value, what):
    for v, fmt in ((value[:10], "%Y-%m-%d"), (value, "%B %d, %Y"), (value, "%b %d, %Y"), (value, "%Y/%m/%d")):
        try:
            return datetime.datetime.strptime(v, fmt).date().isoformat()
        except ValueError:
            pass
    raise Problem(f"cannot read the {what} '{value}'; write it like 2027-01-31")


def git_days(path):
    """First and last commit day of a file, or today when it is not committed yet."""
    log = subprocess.run(["git", "log", "--format=%as", "--", path], capture_output=True, text=True).stdout.split()
    today = datetime.date.today().isoformat()
    return (log[-1], log[0]) if log else (today, today)


def plain(fragment):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br>", " ", fragment))).split())


class Clean(HTMLParser):
    """Checks every tag of an article, fixes its links and adds the site's classes."""

    def __init__(self, resolve):
        super().__init__(convert_charrefs=False)
        self.out, self.stack, self.ids, self.resolve, self.h1 = [], [], {}, resolve, None

    def fail(self, msg):
        raise Problem(msg)

    def handle_starttag(self, tag, attrs):
        if tag not in INLINE and tag not in BLOCK:
            self.fail(f"<{tag}> is not allowed in an article")
        given = {}
        for k, v in attrs:
            if k.startswith("on"):
                self.fail(f"<{tag} {k}=...> is not allowed in an article")
            if k in ATTRS.get(tag, ()):
                given[k] = v or ""
        if tag == "a":
            if "a" in self.stack:
                self.fail("a link is inside another link")
            if "href" in given:
                given["href"] = self.resolve(given["href"], False)
        if tag == "img":
            given["src"] = self.resolve(given.get("src", ""), True)
            if not given.get("alt", "").strip():
                self.fail(f"the image {given['src']} has no description (alt text)")
            given["loading"] = "lazy"
        if tag == "h1":
            if self.h1 is not None or "".join(self.out).strip():
                tag = "h2"
        if tag == "table":
            self.out.append('<div class="table-scroll">')
        if tag == "ul" and not {"ul", "ol"} & set(self.stack):
            given["class"] = "checks"
        if given.get("align") in ("left", "right", "center"):
            given["style"] = "text-align:" + given["align"]
        given.pop("align", None)
        if tag not in VOID:
            self.stack.append(tag)
        if tag in UNWRAP:
            return
        if re.fullmatch("h[1-6]", tag):
            self.mark = len(self.out)
        self.out.append(f"<{tag}" + "".join(f' {k}="{html.escape(v)}"' if v or k != "open" else " open" for k, v in given.items()) + ">")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag == "h1" and self.stack[-1:] == ["h2"]:
            tag = "h2"
        if not self.stack or self.stack[-1] != tag:
            self.fail(f"</{tag}> does not match " + (f"the open <{self.stack[-1]}>" if self.stack else "any open tag"))
        self.stack.pop()
        if tag in UNWRAP:
            return
        if re.fullmatch("h[1-6]", tag):
            inner = "".join(self.out[self.mark + 1:])
            if tag == "h1":
                self.h1 = inner
                del self.out[self.mark:]
                return
            base = re.sub(r"[^a-z0-9]+", "-", plain(inner).lower()).strip("-") or "section"
            self.ids[base] = self.ids.get(base, 0) + 1
            anchor = base if self.ids[base] == 1 else f"{base}-{self.ids[base]}"
            self.out[self.mark] = f'<{tag} id="{anchor}">'
        self.out.append(f"</{tag}>")
        if tag == "table":
            self.out.append("</div>")

    def handle_data(self, data):
        self.out.append(data.replace("<", "&lt;").replace(">", "&gt;"))

    def handle_entityref(self, name):
        self.out.append(f"&{name};")

    def handle_charref(self, name):
        self.out.append(f"&#{name};")

    def handle_decl(self, decl):
        self.fail("a full HTML document was pasted in; an article should hold only its text")

    def unknown_decl(self, data):
        self.fail("unreadable HTML in the article")

    def handle_pi(self, data):
        self.fail("unreadable HTML in the article")

    def result(self):
        self.close()
        if self.stack:
            self.fail(f"<{self.stack[-1]}> is opened but never closed")
        return "".join(self.out).strip()


def slug_of(path, data):
    name = os.path.splitext(os.path.relpath(path, CONTENT))[0].replace(os.sep, "/")
    if name.endswith("/index"):
        name = name[:-6]
    name = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", name.split("/")[-1])
    name = (data.get("slug") or name).strip("/").split("/")[-1]
    slug = re.sub(r"[\s_]+", "-", name.lower().removesuffix(".html"))
    if not re.fullmatch(r"[a-z0-9]+(?:-+[a-z0-9]+)*", slug):
        raise Problem(f"'{slug}' cannot be a page address; use letters, numbers and hyphens")
    return slug


def site_files():
    """The files of the website as it is today."""
    files = subprocess.run(["git", "ls-files", "-z", "-co", "--exclude-standard"], capture_output=True, text=True, check=True).stdout.split("\0")
    return sorted({f for f in files if f and os.path.isfile(f) and not any(f == p or (p.endswith("/") and f.startswith(p)) for p in PRIVATE)})


def resolver(files, slugs):
    host = re.sub(r"^https?://(www\.)?", "", D)
    own = re.compile(r"(?:https?:)?//(?:www\.)?" + re.escape(host) + r"(?=[/?#]|$)", re.I)

    def resolve(url, image):
        url = html.unescape(url).strip()
        local = own.sub("", url, count=1) if own.match(url) else url
        if local == url:
            if re.match(r"https?://[^/\s]+", url, re.I) or (not image and re.match(r"(mailto|tel):.|#", url, re.I)):
                return url
            if url.startswith("//") or re.match(r"[a-z][a-z0-9+.-]*:", re.sub(r"[\x00-\x20]", "", url), re.I):
                raise Problem(f"the address '{url}' is not allowed")
            if not url:
                raise Problem("a link or image has no address")
        path, tail = re.match(r"([^?#]*)(.*)", local, re.S).groups()
        path = re.sub(r"^(?:\.{0,2}/)+", "", path).rstrip("/")
        if image:
            if path in files:
                return path
            raise Problem(f"the image '{url}' is not in the repository; add it to img/ or use its full https address")
        if path in ("", "index", "index.html"):
            return "index.html" + tail
        last = re.sub(r"\.mdx?$", "", path.split("/")[-1])
        for option in (path, path + ".html"):
            if option in files:
                return option + tail
        if slugs.get(last) or last in slugs.values():
            return (slugs.get(last) or last) + ".html" + tail
        raise Problem(f"the link '{url}' does not match any page on this site")
    return resolve


def load(path):
    data, body = front_matter(Path(path).read_text(encoding="utf-8"))
    hidden = data.get("draft", "").lower() in ("true", "yes") or data.get("published", "").lower() in ("false", "no")
    return data, body, hidden


def article(path, data, body, slug, resolve, warn):
    if path.endswith(".mdx"):
        body = re.sub(r"\{/\*.*?\*/\}", "", body, flags=re.S)
        prose = re.sub(r"(```|~~~).*?\1|`[^`]*`", "", body, flags=re.S)
        if re.search(r"^(import|export)\s", prose, re.M) or re.search(r"(?<!\\)\{", prose):
            raise Problem("this .mdx file contains code (import, export or {...}); this site only takes text")
    cleaner = Clean(resolve)
    cleaner.feed(render(body))
    content = cleaner.result()
    title = pick(data, TITLE) or (plain(cleaner.h1) if cleaner.h1 else None)
    if not title:
        raise Problem("there is no title: add 'title:' to the settings block or a # heading")
    if not plain(content):
        raise Problem("the article has no text")
    h1 = cleaner.h1 or html.escape(title, quote=False)
    seo = pick(data, SEO_TITLE) or title
    if "rochlin" not in seo.lower() and len(seo + CFG["title_suffix"]) <= 65:
        seo += CFG["title_suffix"]
    lead = re.match(r"<p>((?:(?!<img|</p>).)*)</p>\s*", content, re.S)
    lead_html = f'<p class="lead">{lead[1]}</p>' if lead else ""
    if lead and plain(content[lead.end():]):
        content = content[lead.end():]
    else:
        lead_html = ""
    desc = pick(data, DESC)
    if not desc:
        text = plain(lead[1]) if lead else plain(content)
        desc = text if len(text) <= 155 else text[:155].rsplit(" ", 1)[0].rstrip(",;:")
        warn(f"{path}: no description, so the opening words are used for search results")
    first, last = git_days(path)
    given = pick({k: v for k, v in data.items() if v.lower() not in ("true", "false")}, DATE)
    published = day(given, "date") if given else first
    updated = pick(data, UPDATED)
    modified = max(published, day(updated, "updated date") if updated else last)
    css = '\n<link rel="stylesheet" href="article.css?v=' + hashlib.md5(Path("article.css").read_bytes()).hexdigest()[:8] + '">'
    page = add_pages.page(
        slug + ".html", seo, desc, pick(data, CRUMB) or plain(h1), plain(h1),
        f'<section class="pagehead"><div class="wrap">{{CRUMBS}}<p class="kicker">{CFG["kicker"]}</p><h1>{h1}</h1>{lead_html}</div></section>\n'
        f'<section class="band"><div class="wrap article">\n@@ARTICLE@@\n<p class="note">{CFG["note"]}</p>\n</div></section>\n{{CTA}}\n',
        published, modified, css)
    return page.replace("@@ARTICLE@@", content), modified


def build(out):
    """Builds the site into out. Returns (pages, skipped drafts, warnings); raises Problem."""
    files = site_files()
    paths = sorted(p for ext in ("md", "mdx") for p in glob.glob(f"{CONTENT}/**/*.{ext}", recursive=True)
                   if os.path.basename(p).lower() not in ("readme.md", "readme.mdx"))
    problems, loaded, slugs, drafts, warnings = [], [], {}, [], []
    for path in paths:
        try:
            data, body, hidden = load(path)
            if hidden:
                drafts.append(path)
                continue
            slug = slug_of(path, data)
            if slug + ".html" in files:
                raise Problem(f"/{slug}.html is already a page on this site; give the article another file name or slug")
            if slug in slugs.values():
                raise Problem(f"another article already uses /{slug}.html")
            stem = os.path.splitext(path)[0].removesuffix("/index")
            slugs[os.path.basename(stem)] = slug
            loaded.append((path, data, body, slug))
        except (Problem, UnicodeDecodeError) as e:
            problems.append(f"{path}: {e}")
    resolve, pages = resolver(set(files), slugs), []
    for path, data, body, slug in loaded:
        try:
            pages.append((path, slug + ".html", *article(path, data, body, slug, resolve, warnings.append)))
        except (Problem, MarkdownError) as e:
            problems.append(f"{path}: {e}")
    if problems:
        raise Problem("\n".join(problems))
    sitemap = Path("sitemap.xml").read_text(encoding="utf-8")
    add = "".join(f"  <url><loc>{D}/{fn}</loc><lastmod>{mod}</lastmod></url>\n" for _, fn, _, mod in pages)
    if "</urlset>" not in sitemap:
        raise Problem("sitemap.xml has no </urlset>")
    if os.path.exists(out):
        if os.listdir(out) and not os.path.exists(os.path.join(out, ".built")):
            raise Problem(f"{out} already has other files in it; choose an empty folder")
        shutil.rmtree(out)
    for f in files:
        os.makedirs(os.path.dirname(os.path.join(out, f)) or out, exist_ok=True)
        shutil.copyfile(f, os.path.join(out, f))
    for _, fn, page, _ in pages:
        with open(os.path.join(out, fn), "w", encoding="utf-8") as f:
            f.write(page)
    with open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap.replace("</urlset>", add + "</urlset>"))
    Path(out, ".built").touch()
    return [(p, fn) for p, fn, _, _ in pages], drafts, warnings


def main():
    ap = argparse.ArgumentParser(description="Build the site with its Markdown articles.")
    ap.add_argument("--out", default="_site")
    out = ap.parse_args().out
    github = os.environ.get("GITHUB_ACTIONS") == "true"
    try:
        pages, drafts, warnings = build(out)
    except Problem as e:
        for line in str(e).split("\n"):
            print(f"::error::{line}" if github else f"PROBLEM  {line}")
        sys.exit("Nothing was built. Fix the problems above.")
    for w in warnings:
        print(f"::warning::{w}" if github else f"note     {w}")
    for d in drafts:
        print(f"draft    {d} (not published)")
    for p, fn in pages:
        print(f"article  {p} -> {D}/{fn}")
    print(f"Built {out} with {len(pages)} article(s).")


if __name__ == "__main__":
    main()
