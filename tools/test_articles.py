"""Tests for the Markdown articles. Run from the repo root: python3 tools/test_articles.py
Works in a temporary copy, so the repository is never changed."""
import glob, json, os, re, shutil, subprocess, sys, tempfile, unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_articles as B
from markdown_lite import MarkdownError, render

ART = B.CONTENT


def read(path):
    return Path(path).read_text(encoding="utf-8")


class Balanced(HTMLParser):
    """Fails on any tag that is not closed in order; also collects links and images."""
    VOID = {"meta", "link", "img", "br", "hr", "input"}

    def __init__(self, page):
        super().__init__()
        self.stack, self.refs, self.tags = [], [], []
        self.feed(page)
        self.close()
        assert not self.stack, self.stack

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.refs += [v for k, v in attrs if k in ("href", "src")]
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        assert self.stack and self.stack.pop() == tag, tag


class Site(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "repo")
        shutil.copytree(ROOT, self.repo, ignore=shutil.ignore_patterns("_site", "__pycache__"))
        os.chdir(self.repo)
        subprocess.run([sys.executable, "tools/add_pages.py"], check=True)  # guide pages use the current template
        shutil.rmtree("content", ignore_errors=True)
        os.makedirs(ART)

    def tearDown(self):
        os.chdir(ROOT)
        shutil.rmtree(self.tmp)

    def put(self, name, text):
        os.makedirs(os.path.dirname(f"{ART}/{name}"), exist_ok=True)
        with open(f"{ART}/{name}", "w", encoding="utf-8") as f:
            f.write(text)

    def samples(self):
        for p in glob.glob("tools/testdata/*.md*"):
            self.put(os.path.basename(p), read(p).replace("https://DOMAIN", B.D))

    def refuse(self, name, text, message):
        self.put(name, text)
        with self.assertRaises(B.Problem) as e:
            B.build("_site")
        self.assertIn(message, str(e.exception))
        self.assertFalse(os.path.exists("_site"))
        os.remove(f"{ART}/{name}")

    def test_existing_site_is_untouched(self):
        before = {f: Path(f).read_bytes() for f in B.site_files()}
        pages = [f for f in before if f.endswith(".html")]
        self.assertGreater(len(pages), 10)
        B.build("_site")  # no articles: every file, sitemap included, is the same
        for f, data in before.items():
            self.assertEqual(Path("_site", f).read_bytes(), data, f)
        self.samples()
        B.build("_site")  # with articles: only the sitemap changes
        for f, data in before.items():
            if f != "sitemap.xml":
                self.assertEqual(Path("_site", f).read_bytes(), data, f)
            self.assertEqual(Path(f).read_bytes(), data, f"repository file {f}")
        built = {os.path.relpath(os.path.join(d, f), "_site") for d, _, fs in os.walk("_site") for f in fs}
        self.assertEqual(built - set(before), {"sample-timeline.html", "sample-html.html", "sample-plain.html", ".built"})

    def test_sitemap(self):
        old = read("sitemap.xml")
        self.samples()
        B.build("_site")
        new = read("_site/sitemap.xml")
        self.assertTrue(new.startswith(old.split("</urlset>")[0]))
        added = re.findall(r"<loc>(.*?)</loc><lastmod>(.*?)</lastmod>", new[len(old.split("</urlset>")[0]):])
        self.assertEqual(sorted(u for u, _ in added), [f"{B.D}/sample-{n}.html" for n in ("html", "plain", "timeline")])
        self.assertIn((f"{B.D}/sample-html.html", "2027-02-01"), added)
        import xml.dom.minidom
        locs = [x.firstChild.data for x in xml.dom.minidom.parseString(new).getElementsByTagName("loc")]
        self.assertEqual(len(locs), len(set(locs)))

    def test_pages_match_the_site(self):
        self.samples()
        pages, _, warnings = B.build("_site")
        guide = read(os.path.basename(sorted(glob.glob("tools/pages/*.html"))[0]))
        block = lambda page, a, b: page[page.index(a):page.index(b)]
        for _, fn in pages:
            page = read(f"_site/{fn}")
            seen = Balanced(page)
            self.assertEqual(seen.tags.count("h1"), 1)
            self.assertEqual(seen.tags.count("main"), 1)
            for a, b in (('<header class="top"', "<main>"), ("<footer>", "</html>"), ('<section class="band cta-band">', "</main>"),
                         ('<meta name="geo.region"', '<link rel="stylesheet"')):
                self.assertEqual(block(page, a, b), block(guide, a, b), (fn, a))
            self.assertIn(f'<link rel="canonical" href="{B.D}/{fn}">', page)
            self.assertIn('<link rel="stylesheet" href="article.css?v=', page)
            self.assertIn(B.CFG["note"], page)
            for ref in seen.refs:
                if not re.match(r"https?:|tel:|mailto:|#", ref):
                    self.assertTrue(os.path.exists("_site/" + re.split("[?#]", ref)[0]), (fn, ref))
            data = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page)]
            self.assertEqual([d["@type"] for d in data], ["BreadcrumbList", "Article"])
            self.assertEqual(data[1]["url"], f"{B.D}/{fn}")
        self.assertEqual(len(warnings), 1)
        self.assertIn("sample-plain", warnings[0])

    def test_full_sample(self):
        self.samples()
        B.build("_site")
        page = read("_site/sample-timeline.html")
        for part in (
                "<title>Sample Article for Testing | Rich Rochlin</title>",
                '<meta name="description" content="A test article. It isn\'t published &amp; never appears on the site.">',
                "<h1>How long does a <em>sample</em> take?</h1>",
                '<p class="lead">The short answer comes <strong>first</strong>, with a <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=461" title="Practice Book">source</a>.</p></div></section>',
                '<h2 id="what-happens-when">What happens &amp; when</h2>', '<h2 id="what-happens-when-2">',
                '<a href="faq.html">our FAQ</a>', '<a href="contact.html#offices">', '<a href="sample-html.html">', '<a href="about.html">about Rich</a>',
                '<ul class="checks">\n<li><strong>Cost:</strong> $50 * 2 is not italic, and snake_case_words stay as typed.</li>',
                "C.G.S. § 46b-56 (c)", '203AP127.pdf</a>.</li>',
                "<blockquote>\n<p>A quote that runs\nover two lines.</p>\n</blockquote>",
                '<td style="text-align:center">20 days</td><td style="text-align:right">$250</td>', "<td>Reply | answer</td>",
                "<summary>Is this real?</summary>\n<p>No. It is a <strong>test</strong>.</p>\n</details>",
                '<img src="img/share.jpg" alt="A courthouse" loading="lazy">', "<hr>", "<code>1 &lt; 2</code>",
                '"datePublished": "2027-01-04"'):
            self.assertIn(part, page)

    def test_html_and_plain_samples(self):
        self.samples()
        B.build("_site")
        page = read("_site/sample-html.html")
        self.assertIn('content="A test article whose body is HTML instead of Markdown."', page)
        self.assertIn('"datePublished": "2027-01-05", "dateModified": "2027-02-01"', page)
        self.assertIn('<h2 id="first-heading">First heading</h2>', page)
        self.assertIn('<a href="https://www.jud.ct.gov/">source</a>', page)
        page = read("_site/sample-plain.html")
        self.assertIn("<title>Sample with no settings block | Rich Rochlin</title>", page)
        self.assertNotIn("note to self", page)
        desc = re.search(r'name="description" content="(.*?)"', page)[1]
        self.assertTrue(desc.startswith("This file starts with") and len(desc) <= 155)

    def test_drafts_are_held_back(self):
        self.put("held.md", "---\ntitle: Held\ndraft: true\n---\nText.\n")
        pages, drafts, _ = B.build("_site")
        self.assertEqual((pages, drafts), ([], [f"{ART}/held.md"]))
        self.assertNotIn("held", read("_site/sitemap.xml"))

    def test_problems_stop_the_build(self):
        ok = "---\ntitle: T\ndescription: D\n---\n"
        for name, text, message in (
                ("faq.md", ok + "Text.", "already a page on this site"),
                ("a.md", ok + "See [x](/no-such-page).", "does not match any page"),
                ("a.md", ok + "![x](pics/none.png)", "not in the repository"),
                ("a.md", ok + "![](/img/share.jpg)", "no description"),
                ("a.md", ok + "<script>alert(1)</script>", "<script> is not allowed"),
                ("a.md", ok + 'Hi <b onclick="x()">there</b>', "not allowed"),
                ("a.md", ok + "[x](javascript:alert(1))", "not allowed"),
                ("a.md", ok + "[x](java&#10;script:alert(1))", "not allowed"),
                ("a.md", ok + "<iframe src='https://x.com'></iframe>", "<iframe> is not allowed"),
                ("a.md", ok + "<p>open", "never closed"),
                ("a.md", ok + "<div><p>x</div>", "does not match"),
                ("a.md", ok + "```\ncode", "never closed"),
                ("a.md", ok + "Claim.[^1]\n\n[^1]: Source", "footnotes"),
                ("a.md", "---\ntitle: T\n\nText.", "never closed"),
                ("a.md", "---\ntitle: \"T\n---\nText.", "unclosed"),
                ("a.md", "+++\ntitle = 'T'\n+++\nText.", "TOML"),
                ("a.md", "Just text.", "no title"),
                ("a.md", ok, "no text"),
                ("a.md", "---\ntitle: T\ndate: someday\n---\nText.", "cannot read the date"),
                ("Bad!Name.md", ok + "Text.", "cannot be a page address"),
                ("a.mdx", ok + "import X from './x'\n\n<X />", "contains code"),
                ("a.mdx", ok + "Total: {price}", "contains code"),
                ("a.md", ok + "<MyCard>Hi</MyCard>", "<mycard> is not allowed")):
            with self.subTest(text=text[-40:]):
                self.refuse(name, text, message)

    def test_same_address_twice(self):
        self.put("one.md", "---\ntitle: T\nslug: same\n---\nText.")
        self.refuse("two.md", "---\ntitle: T\nslug: /blog/same/\n---\nText.", "already uses")

    def test_dates_come_from_the_file_history(self):
        self.put("dated.md", "---\ntitle: T\n---\nText.")
        git = lambda day, *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *a],
                                             check=True, capture_output=True, env={**os.environ, "GIT_AUTHOR_DATE": day, "GIT_COMMITTER_DATE": day})
        git("2027-03-01T12:00:00Z", "add", "-A")
        git("2027-03-01T12:00:00Z", "commit", "--no-verify", "-m", "add")
        self.put("dated.md", "---\ntitle: T\n---\nNew text.")
        git("2027-03-09T12:00:00Z", "commit", "--no-verify", "-am", "edit")
        B.build("_site")
        self.assertIn('"datePublished": "2027-03-01", "dateModified": "2027-03-09"', read("_site/dated.html"))

    def test_folders(self):
        self.put("blog/deep-topic/index.md", "---\ntitle: T\n---\nText. [x](../wide-topic.md)")
        self.put("blog/wide-topic.md", "---\ntitle: T\n---\nText. [x](/blog/deep-topic/)")
        self.assertEqual(sorted(fn for _, fn in B.build("_site")[0]), ["deep-topic.html", "wide-topic.html"])
        self.assertIn('href="wide-topic.html"', read("_site/deep-topic.html"))
        self.assertIn('href="deep-topic.html"', read("_site/wide-topic.html"))


class Markdown(unittest.TestCase):
    def test_cases(self):
        for src, want in (
                ("a *b* **c** ***d*** ~~e~~", "<p>a <em>b</em> <strong>c</strong> <strong><em>d</em></strong> <del>e</del></p>"),
                ("_a_ __b__ c_d_e", "<p><em>a</em> <strong>b</strong> c_d_e</p>"),
                (r"\*a\* \[b\] \# AT&T &amp; 3 < 4", "<p>*a* [b] # AT&amp;T &amp; 3 &lt; 4</p>"),
                ("[a](b_c_d.html) [e](<f g>) [h](i(j))", '<p><a href="b_c_d.html">a</a> <a href="f%20g">e</a> <a href="i(j)">h</a></p>'),
                ("[a *b*](c 'd')", '<p><a href="c" title="d">a <em>b</em></a></p>'),
                ("[https://a.com](https://a.com)", '<p><a href="https://a.com">https://a.com</a></p>'),
                ("(https://a.com/b_(c)).", '<p>(<a href="https://a.com/b_(c)">https://a.com/b_(c)</a>).</p>'),
                ("[x] and [y][z]\n\n[z]: /w", '<p>[x] and <a href="/w">y</a></p>'),
                ("``a ` b`` `<i>`", "<p><code>a ` b</code> <code>&lt;i&gt;</code></p>"),
                ("a  \nb\\\nc", "<p>a<br>\nb<br>\nc</p>"),
                ("T\n===\n\nS\n---", "<h1>T</h1>\n<h2>S</h2>"),
                ("## A ##\ntext", "<h2>A</h2>\n<p>text</p>"),
                ("- a\n- b\n\ntext", "<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n<p>text</p>"),
                ("- a\n\n- b", "<ul>\n<li><p>a</p></li>\n<li><p>b</p></li>\n</ul>"),
                ("3. a\n4. b", '<ol start="3">\n<li>a</li>\n<li>b</li>\n</ol>'),
                ("1. a\n\n   more\n2. b", "<ol>\n<li><p>a</p>\n<p>more</p></li>\n<li><p>b</p></li>\n</ol>"),
                ("1. a\n  - b\n2. c", "<ol>\n<li>a\n<ul>\n<li>b</li>\n</ul></li>\n<li>c</li>\n</ol>"),
                ("In 2019.\n2019. was", "<p>In 2019.\n2019. was</p>"),
                ("```html\n<b>\n\n# x\n```", "<pre><code>&lt;b&gt;\n\n# x\n</code></pre>"),
                ("* * *", "<hr>")):
            with self.subTest(src=src):
                self.assertEqual(render(src), want)

    def test_wide_table_row(self):
        with self.assertRaises(MarkdownError):
            render("|a|b|\n|-|-|\n|1|2|3|")


if __name__ == "__main__":
    unittest.main(warnings="ignore")
