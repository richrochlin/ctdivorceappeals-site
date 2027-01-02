"""Small Markdown-to-HTML converter (standard library only).

Covers what articles use: headings, paragraphs, bold/italic/strikethrough, links
(inline, reference, bare), images, nested lists, quotes, tables, code, rules, and raw
HTML. Raw HTML is passed through here; build_articles.py then checks every tag.
Anything it cannot convert raises MarkdownError instead of publishing something odd."""
import html, re


class MarkdownError(ValueError):
    pass


BLOCK_TAGS = ("address article aside blockquote br center details div dl dt dd fieldset figcaption figure footer form "
              "h1 h2 h3 h4 h5 h6 header hr iframe li link main meta nav object embed ol p pre script section style "
              "summary svg table tbody td tfoot th thead tr ul video audio img").split()
HTML_BLOCK = re.compile(r"\s*</?(?:%s)(?=[\s/>])|\s*<!--" % "|".join(BLOCK_TAGS), re.I)
FENCE = re.compile(r"( {0,3})(`{3,}|~{3,})\s*([^`]*)$")
HEADING = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
RULE = re.compile(r" {0,3}(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})$")
ITEM = re.compile(r"( *)([-*+]|\d{1,9}[.)])( +|$)(.*)$")
TABLE_RULE = re.compile(r" {0,3}\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$")
REF = re.compile(r" {0,3}\[([^\]^][^\]]*)\]:[ \t]*<?([^\s>]+)>?(?:[ \t]+(?:\"([^\"]*)\"|'([^']*)'|\(([^)]*)\)))?[ \t]*$")
ENTITY = r"&(?!(?:#\d{1,7}|#[xX][0-9a-fA-F]{1,6}|[a-zA-Z][a-zA-Z0-9]{1,31});)"


def attr(s):
    return re.sub(ENTITY, "&amp;", s).replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def text(s):
    return re.sub(ENTITY, "&amp;", s).replace("<", "&lt;").replace(">", "&gt;")


def render(src):
    lines = src.replace("\r\n", "\n").replace("\r", "\n").replace("\0", "").expandtabs(4).split("\n")
    refs, kept, fence = {}, [], None
    for ln in lines:
        m = FENCE.match(ln)
        if m and (fence is None or (m[2][0] == fence[0] and len(m[2]) >= len(fence) and not m[3])):
            fence = m[2] if fence is None else None
        r = REF.match(ln) if fence is None else None
        if r:
            refs.setdefault(" ".join(r[1].lower().split()), (r[2], r[3] or r[4] or r[5]))
        else:
            kept.append(ln)
    if fence:
        raise MarkdownError("a code block (```) is opened but never closed")
    return blocks(kept, refs, 0)


def inline(s, refs):
    stash = []

    def keep(out, raw=None):
        stash.append((out, out if raw is None else raw))
        return f"\0{len(stash) - 1}\0"

    def restore(t, which=0):
        while "\0" in t:
            t = re.sub("\0(\\d+)\0", lambda m: stash[int(m[1])][which], t)
        return t

    def first(m):
        if m[1] is not None:
            return keep("<br>\n", "") if m[1] == "\n" else keep(text(m[1]), m[1])
        code = m[3].replace("\n", " ")
        if code.startswith(" ") and code.endswith(" ") and code.strip():
            code = code[1:-1]
        return keep("<code>" + html.escape(code, quote=False) + "</code>", m[0])

    s = re.sub(r"\\([!-/:-@\[-`{-~\n])|(?<!`)(`+)(?!`)(.+?)(?<!`)\2(?!`)", first, s, flags=re.S)
    s = re.sub(r"<((?:https?://|mailto:)[^\s<>]+)>",
               lambda m: keep(f'<a href="{attr(m[1])}">{text(re.sub("^mailto:", "", m[1]))}</a>'), s)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"</?[a-zA-Z][a-zA-Z0-9.-]*(?:\s+(?:\"[^\"]*\"|'[^']*'|[^\"'<>])*)?/?>", lambda m: keep(restore(m[0], 1)), s)
    if re.search(r"\[\^[^\]]+\]", s):
        raise MarkdownError("footnotes ([^1]) are not supported; link the source in the sentence instead")

    def target(url, title):
        url = restore(url, 1).strip("<>").replace(" ", "%20")
        title = restore(title, 1) if title else None
        return attr(url), f' title="{attr(title)}"' if title else ""

    def link(m):
        bang, label, url, title = m[1], m[2], m[3], m[4] or m[5]
        u, t = target(url, title)
        if bang:
            return keep(f'<img src="{u}" alt="{attr(restore(label, 1))}"{t}>')
        return keep(f'<a href="{u}"{t}>') + label + keep("</a>")

    def reflink(m):
        key = " ".join(restore(m[3] or m[2], 1).lower().split())
        if key not in refs:
            return m[0]
        u, t = target(*refs[key])
        if m[1]:
            return keep(f'<img src="{u}" alt="{attr(restore(m[2], 1))}"{t}>')
        return keep(f'<a href="{u}"{t}>') + m[2] + keep("</a>")

    label = r"((?:[^\[\]]|\[[^\[\]]*\])*)"
    dest = r"\(\s*(<[^<>\n]*>|[^\s()]*(?:\([^\s()]*\)[^\s()]*)*)(?:\s+(?:\"([^\"]*)\"|'([^']*)'))?\s*\)"
    s = re.sub(r"(!)\[" + label + r"\]" + dest, link, s)
    s = re.sub(r"()\[" + label + r"\]" + dest, link, s)
    s = re.sub(r"(!?)\[([^\[\]]+)\](?:\[([^\[\]]*)\])?", reflink, s)

    def bare(m):
        url = m[0]
        tail = ""
        while url and (url[-1] in ".,;:!?'\"*_~" or (url[-1] == ")" and url.count(")") > url.count("("))):
            url, tail = url[:-1], url[-1] + tail
        return keep(f'<a href="{attr(url)}">{text(url)}</a>') + tail

    # A bare address inside a link's own text stays text: links cannot nest.
    parts = re.split("(\0\\d+\0)", s)
    depth = 0
    for i, p in enumerate(parts):
        if re.fullmatch("\0\\d+\0", p):
            tag = stash[int(p[1:-1])][0].lower()
            if re.match(r"<a[\s>]", tag) and "</a>" not in tag:
                depth += 1
            elif tag.startswith("</a"):
                depth -= 1
        elif depth <= 0:
            parts[i] = re.sub(r"(?<![\w/])https?://[^\s<>\0]+", bare, p)
    s = text("".join(parts))
    s = re.sub(r" {2,}\n", "<br>\n", s)
    for pat, rep in (
            (r"\*\*\*(?=\S)(.+?)(?<=\S)\*\*\*", r"<strong><em>\1</em></strong>"),
            (r"\*\*(?=\S)(.+?)(?<=\S)\*\*(?!\*)", r"<strong>\1</strong>"),
            (r"(?<!\w)__(?=\S)(.+?)(?<=\S)__(?!\w)", r"<strong>\1</strong>"),
            (r"(?<!\*)\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?!\*)", r"<em>\1</em>"),
            (r"(?<!\w)_(?=[^\s_])(.+?)(?<=\S)_(?!\w)", r"<em>\1</em>"),
            (r"~~(?=\S)(.+?)(?<=\S)~~", r"<del>\1</del>")):
        s = re.sub(pat, rep, s, flags=re.S)
    return restore(s)


def cells(row):
    row = row.strip()
    row = row[1:] if row.startswith("|") else row
    row = row[:-1] if row.endswith("|") and not row.endswith("\\|") else row
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row)]


def starts_block(ln, para=False):
    """Does this line end a paragraph?"""
    m = ITEM.match(ln)
    return bool(FENCE.match(ln) or HEADING.match(ln) or RULE.match(ln) or HTML_BLOCK.match(ln)
                or re.match(r" {0,3}>", ln)
                or (m and m[4].strip() and len(m[1]) < 4 and (m[2] in "-*+" or m[2][:-1] == "1")))


def blocks(lines, refs, depth, tight=False):
    if depth > 12:
        raise MarkdownError("lists or quotes are nested too deeply")
    out, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        m = FENCE.match(ln)
        if m:
            code, i = [], i + 1
            while i < n and not re.match(r" {0,3}%s{%d,}\s*$" % (re.escape(m[2][0]), len(m[2])), lines[i]):
                code.append(re.sub(r"^ {0,%d}" % len(m[1]), "", lines[i]))
                i += 1
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(code), quote=False) + "\n</code></pre>")
            continue
        m = HEADING.match(ln)
        if m:
            out.append(f"<h{len(m[1])}>{inline((m[2] or '').strip(), refs)}</h{len(m[1])}>")
            i += 1
            continue
        if RULE.match(ln):
            out.append("<hr>")
            i += 1
            continue
        if HTML_BLOCK.match(ln):
            raw = []
            if ln.strip().startswith("<!--"):
                while i < n:
                    raw.append(lines[i])
                    i += 1
                    if "-->" in raw[-1]:
                        break
                out.append(re.sub(r"<!--.*?-->", "", "\n".join(raw), flags=re.S).strip())
                continue
            while i < n and lines[i].strip():
                raw.append(lines[i])
                i += 1
            out.append("\n".join(raw))
            continue
        if re.match(r" {0,3}>", ln):
            quote = []
            while i < n and lines[i].strip() and (re.match(r" {0,3}>", lines[i]) or not starts_block(lines[i])):
                quote.append(re.sub(r"^ {0,3}> ?", "", lines[i]))
                i += 1
            out.append("<blockquote>\n" + blocks(quote, refs, depth + 1) + "\n</blockquote>")
            continue
        m = ITEM.match(ln)
        if m and len(m[1]) < 4:
            base, ordered = len(m[1]), m[2][-1] in ".)"
            kind, items, loose = m[2][-1], [], False
            while i < n:
                m = ITEM.match(lines[i])
                if not m or m[2][-1] != kind or len(m[1]) > base + 1 or len(m[1]) < base or RULE.match(lines[i]):
                    break
                # Content column; also accept the common 2-space nesting under "1."
                width = len(m[1]) + len(m[2]) + (len(m[3]) if 1 <= len(m[3]) <= 4 and m[4].strip() else 1)
                if not items:
                    start = m[2][:-1]
                item, i, blank = [m[4]], i + 1, False
                while i < n:
                    cur = lines[i]
                    if not cur.strip():
                        blank = True
                        item.append("")
                        i += 1
                        continue
                    indent = len(cur) - len(cur.lstrip())
                    if indent >= min(width, base + 2):
                        item.append(cur[min(indent, width):])
                        if blank:
                            loose = loose or (indent < width + 2 and not ITEM.match(cur))
                    elif not blank and not starts_block(cur) and not ITEM.match(cur):
                        item.append(cur.strip())
                    else:
                        break
                    blank = False
                    i += 1
                items.append(item)
                if blank and i < n:
                    nxt = ITEM.match(lines[i])
                    loose = loose or bool(nxt and nxt[2][-1] == kind and base <= len(nxt[1]) <= base + 1)
            tag = "ol" if ordered else "ul"
            first = f' start="{int(start)}"' if ordered and int(start) != 1 else ""
            out.append(f"<{tag}{first}>\n" + "\n".join(
                "<li>" + blocks(it, refs, depth + 1, not loose) + "</li>" for it in items) + f"\n</{tag}>")
            continue
        if "|" in ln and i + 1 < n and "-" in lines[i + 1] and TABLE_RULE.match(lines[i + 1]) \
                and len(cells(ln)) == len(cells(lines[i + 1])):
            head = cells(ln)
            align = ["center" if c[0] == ":" and c[-1] == ":" else "right" if c[-1] == ":" else "" for c in cells(lines[i + 1])]
            al = [f' align="{a}"' if a else "" for a in align]
            i += 2
            rows = []
            while i < n and lines[i].strip() and not starts_block(lines[i]):
                r = cells(lines[i])
                if len(r) > len(head):
                    raise MarkdownError(f"a table row has {len(r)} cells but the heading has {len(head)}: {lines[i].strip()}")
                rows.append(r + [""] * (len(head) - len(r)))
                i += 1
            row = lambda r, t: "<tr>" + "".join(f"<{t}{a}>{inline(c, refs)}</{t}>" for c, a in zip(r, al)) + "</tr>"
            top = "<thead>\n" + row(head, "th") + "\n</thead>\n" if any(head) else ""
            out.append("<table>\n" + top + "<tbody>\n"
                       + "\n".join(row(r, "td") for r in rows) + "\n</tbody>\n</table>")
            continue
        if ln.startswith("    "):
            code = []
            while i < n and (lines[i].startswith("    ") or not lines[i].strip()):
                code.append(lines[i][4:])
                i += 1
            out.append("<pre><code>" + html.escape("\n".join(code).rstrip(), quote=False) + "\n</code></pre>")
            continue
        para, level = [ln], 0
        i += 1
        while i < n and lines[i].strip():
            u = re.match(r" {0,3}(=+|-+)[ \t]*$", lines[i])
            if u:
                level = 1 if u[1][0] == "=" else 2
                i += 1
                break
            if starts_block(lines[i]):
                break
            para.append(lines[i])
            i += 1
        body = inline("\n".join(p.lstrip() for p in para).rstrip(), refs)
        out.append(f"<h{level}>{body}</h{level}>" if level else body if tight else f"<p>{body}</p>")
    return "\n".join(o for o in out if o)
