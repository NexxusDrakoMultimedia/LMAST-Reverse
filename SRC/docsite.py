# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""The docs site: every guide and DOC/ file as an HTML page, with a sidebar and a search
over every section, as a static folder to host (lmaster.nexxusdrako.au, Nexxus's choice,
2026-11-19) or to open from disk. Standard library only.

The pages mirror the repo: README.md is index.html, INSTALL.md is INSTALL.html,
DOC/SAVE_FORMAT.md is DOC/SAVE_FORMAT.html. Cloudflare serves each file without its
.html (/DOC/SAVE_FORMAT, and index.html as /) and redirects the .html address there, so
every link, canonical address, JSON-LD id and sitemap entry uses the served address
(served()). Opened from disk, site.js puts the .html back on the links.
A heading's id is doclint.slug's (GitHub's anchor, repeats numbered -1, -2), so every
#anchor the docs link keeps working. A link to anything else in the repo (a tool in SRC/, a
CSV) goes to the file on GitHub.

The Markdown is the docs' own subset: ATX headings, paragraphs, bullet, numbered and
checkbox lists (nested by indentation, with code blocks inside), tables, fenced code,
blockquotes, rules, and inline code, bold, italics (*text*), links and <url> links. All
other text is escaped, so placeholders such as <save> show as written; HTML comments (the
SPDX lines) are dropped.

The search index is search.js (the sections' titles and text, as a script, so the search
works from file:// too, where a browser won't fetch a JSON file).

Usage:
    python SRC/docsite.py build <out folder>    # write the site (the folder is emptied first)
    python SRC/docsite.py check                 # convert every page and check every link; !! on a problem
"""
import html
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doclint                                                    # noqa: E402

ROOT = doclint.ROOT
REPO_URL = "https://github.com/NexxusDrakoMultimedia/LMAST-Reverse/blob/master/"
SITE_TITLE = "LMAST-Reverse"
SITE_URL = "https://lmaster.nexxusdrako.au/"
# The link-preview card: the Nexxus Drako Multimedia one, from the main site (1200x630).
SHARE_IMAGE = "https://nexxusdrako.au/assets/brand/og-1200x630.png"
# Nexxus Drako Multimedia as nexxusdrako.au's own JSON-LD gives it (same @id, so one entity).
ORGANIZATION = {
    "@type": "Organization", "@id": "https://nexxusdrako.au/#organization",
    "name": "Nexxus Drako Multimedia", "url": "https://nexxusdrako.au/",
    "logo": {"@type": "ImageObject", "url": "https://nexxusdrako.au/assets/brand/ndm-horizontal-gold.webp",
             "width": 900, "height": 300},
    "sameAs": ["https://github.com/NexxusDrakoMultimedia", "https://twitch.tv/nexxus_drako",
               "https://youtube.com/@nexxusdrako", "https://bsky.app/profile/nexxusdrako.au",
               "https://www.linkedin.com/company/nexxus-drako-multimedia"]}
DESCRIPTION_MAX = 155                      # search results cut a longer description
DESCRIPTION_MIN = 110                      # and site audits call a shorter one too short
TITLE_MAX = 60                             # and a longer title
# The guides, in the sidebar's order (the rest of the top folder's Markdown follows them).
GUIDES = ("README.md", "INSTALL.md", "USAGE.md", "GOALS.md", "TODO.md", "TESTING.md",
          "DONE.md", "CONTRIBUTING.md", "CONTRIBUTORS.md", "AGENTS.md")
SKIP = {"CLAUDE.md"}                       # a pointer to AGENTS.md for one tool


# --- the pages ---------------------------------------------------------------------------------

def pages():
    """The Markdown files the site holds, guides first, then DOC/ by name."""
    md = [p for p in doclint.tracked(".md") if p not in SKIP]
    top = [p for p in md if "/" not in p]
    guides = [g for g in GUIDES if g in top] + sorted(p for p in top if p not in GUIDES)
    return guides + sorted(p for p in md if p.startswith("DOC/"))


def page_path(rel):
    """The site's file for a Markdown file: README.md is the front page."""
    return "index.html" if rel == "README.md" else rel[:-3] + ".html"


def served(path):
    """The address a site file is served at, from the site's root: index.html is the root
    ("" here, "/" in a full address), any other X.html is X."""
    if path == "index.html" or path.endswith("/index.html"):
        return path[:-len("index.html")]
    return path[:-5] if path.endswith(".html") else path


def relative(dest, here):
    """The served address of site file `dest` from the page at site file `here`."""
    out = os.path.relpath(dest, os.path.dirname(here) or ".").replace("\\", "/")
    out = served(out)
    return out if out else "./"


def title_of(lines, rel):
    for line in lines:
        m = re.match(r"^#\s+(.*?)\s*#*\s*$", line)
        if m:
            return strip_markup(m.group(1))
    return os.path.basename(rel)[:-3]


def strip_markup(text):
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return text.replace("`", "").replace("**", "").replace("*", "")


def description(lines, title):
    """The page's meta description: the text under its title, up to the next heading (list
    items included, code and tables left out), as plain text, cut at a sentence (or failing
    that a word) to fit DESCRIPTION_MAX."""
    para, seen_title, fenced = [], False, False
    for line in lines:
        text = line.strip()
        if not seen_title:
            seen_title = bool(re.match(r"^#\s", text))
            continue
        if text.startswith("```"):
            fenced = not fenced
            continue
        if fenced or not text or text.startswith(("<!--", "|", ">")):
            continue
        if text.startswith("#"):
            break
        para.append(re.sub(r"^([-*+]|\d+\.)\s+(\[[ xX]\]\s+)?", "", text))
        if sum(len(p) + 1 for p in para) > DESCRIPTION_MAX * 2:
            break
    text = re.sub(r"<(https?://[^>\s]+)>", r"\1", " ".join(para))
    text = re.sub(r"\s+", " ", strip_markup(text)).strip()
    if not text:
        return "%s, from the %s docs: notes and tools for Let's Make a Soccer Team!" % (title, SITE_TITLE)
    if len(text) <= DESCRIPTION_MAX:
        return text
    fit = ""
    # Split at full stops only: the game's name ends in "!" mid-sentence.
    for sentence in re.split(r"(?<=\.)\s+(?=[A-Z])", text):
        if len(fit) + len(sentence) + 1 > DESCRIPTION_MAX:
            break
        fit = (fit + " " + sentence).strip()
    if len(fit) >= DESCRIPTION_MIN:
        return fit
    return text[:DESCRIPTION_MAX - 3].rsplit(" ", 1)[0].rstrip(",;:") + "..."


def page_title(title):
    """The <title>: the page's title and the site's, or the page's alone when both won't fit;
    a page title that is itself too long gives the part before its colon (the heading and
    og:title keep it whole)."""
    head = title.split(": ", 1)[0]
    for t in ("%s - %s" % (title, SITE_TITLE), title, "%s - %s" % (head, SITE_TITLE), head):
        if len(t) <= TITLE_MAX:
            return t
    return title[:TITLE_MAX - 3].rsplit(" ", 1)[0] + "..."



def head_meta(title, here, desc):
    """Search and link-preview details: description, canonical address, Open Graph and X card
    tags, and JSON-LD naming the page, the site and Nexxus Drako Multimedia."""
    url = SITE_URL + served(here)
    org = {"@id": ORGANIZATION["@id"]}
    graph = [
        ORGANIZATION,
        {"@type": "WebSite", "@id": SITE_URL + "#website", "url": SITE_URL, "name": SITE_TITLE,
         "inLanguage": "en-AU", "publisher": org},
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title,
         "description": desc, "inLanguage": "en-AU", "isPartOf": {"@id": SITE_URL + "#website"},
         "publisher": org},
    ]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    tags = [('name="description"', desc), ('property="og:type"', "website"),
            ('property="og:site_name"', SITE_TITLE), ('property="og:locale"', "en_AU"),
            ('property="og:title"', title), ('property="og:description"', desc),
            ('property="og:url"', url), ('property="og:image"', SHARE_IMAGE),
            ('property="og:image:width"', "1200"), ('property="og:image:height"', "630"),
            ('name="twitter:card"', "summary_large_image"), ('name="twitter:title"', title),
            ('name="twitter:description"', desc), ('name="twitter:image"', SHARE_IMAGE)]
    out = ['<meta %s content="%s">' % (k, html.escape(v, quote=True)) for k, v in tags]
    out.insert(1, '<link rel="canonical" href="%s">' % html.escape(url, quote=True))
    out.append('<script type="application/ld+json">%s</script>' % ld.replace("</", "<\\/"))
    return "\n".join(out)


def sitemap(rels):
    """sitemap.xml: every page's address."""
    urls = "".join("  <url><loc>%s</loc></url>\n" % html.escape(
        SITE_URL + served(page_path(rel))) for rel in rels)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)


# --- inline markup -----------------------------------------------------------------------------

INLINE = re.compile(r"(?P<ticks>`+)(?P<code>.+?)(?P=ticks)"
                    r"|\[(?P<text>(?:[^\[\]`]|`[^`]*`)*)\]\((?P<target>[^)\s]+)(?:\s+\"[^\"]*\")?\)")


class Page:
    """One Markdown file being turned into HTML: the file's path, and the links it makes
    (for check)."""

    def __init__(self, rel, known):
        self.rel, self.known = rel, known
        self.base = os.path.dirname(rel)
        self.links = []                    # (line, target page or None, anchor, raw target)
        self.line = 0

    def href(self, target):
        """A link's href on the site, noting the link for check."""
        if re.match(r"^(https?:|mailto:|ftp:)", target):
            return target
        path, _, anchor = target.partition("#")
        if not path:
            self.links.append((self.line, self.rel, anchor, target))
            return "#" + anchor
        dest = os.path.normpath(os.path.join(self.base, path)).replace("\\", "/")
        if dest in self.known:
            self.links.append((self.line, dest, anchor, target))
            return relative(page_path(dest), page_path(self.rel)) + ("#" + anchor if anchor else "")
        self.links.append((self.line, None, anchor, target))
        return REPO_URL + dest + ("#" + anchor if anchor else "")

    def inline(self, text):
        """Inline Markdown to HTML; everything else escaped. Links and code spans are found in
        one pass, left to right, so a link whose text is code ([`X.md`](X.md), the docs' usual
        form) stays a link, and nothing inside a code span is markup."""
        text = re.sub(r"<!--.*?-->", "", text)
        # Code spans and links become placeholders, so bold and italics can span them
        # (**Confirmed from the game code (`SAVEPRG.REL`):**), then go back in.
        held, out, pos = [], [], 0
        for m in INLINE.finditer(text):
            out.append(text[pos:m.start()].replace("\0", ""))
            if m.group("code") is not None:
                body = m.group("code")
                held.append("<code>%s</code>" % html.escape(body.strip(" ") if body.strip() else body))
            else:
                held.append('<a href="%s">%s</a>' % (
                    html.escape(self.href(m.group("target")), quote=True), self.inline(m.group("text"))))
            out.append("\0%d\0" % (len(held) - 1))
            pos = m.end()
        out.append(text[pos:].replace("\0", ""))
        return re.sub(r"\0(\d+)\0", lambda m: held[int(m.group(1))], self._emph("".join(out)))

    def _emph(self, text):
        out, pos = [], 0
        for m in re.finditer(r"<(https?://[^>\s]+)>", text):
            out.append(self._bold(text[pos:m.start()]))
            url = html.escape(m.group(1), quote=True)
            out.append('<a href="%s">%s</a>' % (url, url))
            pos = m.end()
        out.append(self._bold(text[pos:]))
        return "".join(out)

    @staticmethod
    def _bold(text):
        text = html.escape(text, quote=False)
        text = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![\w*])\*(?=\S)([^*]+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", text)
        return text.replace("\\|", "|")

    # --- blocks ------------------------------------------------------------------------------

    def convert(self, lines):
        """[(level, id, text)] headings and the body's HTML."""
        self.headings, self.seen = [], {}
        return self.blocks(lines, 0, len(lines), 0)

    def heading_id(self, text):
        base = doclint.slug(text)
        n = self.seen.get(base, 0)
        self.seen[base] = n + 1
        return base if n == 0 else "%s-%d" % (base, n)

    def blocks(self, lines, i, end, indent):
        """HTML for lines[i:end], each with `indent` spaces removed."""
        out = []
        while i < end:
            raw = lines[i]
            line = raw[indent:] if raw[:indent].strip() == "" else raw.lstrip()
            self.line = i + 1
            stripped = line.strip()
            if not stripped or re.fullmatch(r"<!--.*-->", stripped):
                i += 1
                continue
            if stripped.startswith("```"):
                lang = stripped[3:].strip()
                j = i + 1
                body = []
                while j < end and not lines[j].strip().startswith("```"):
                    body.append(lines[j][indent:] if lines[j][:indent].strip() == "" else lines[j])
                    j += 1
                out.append('<pre%s><code>%s</code></pre>' % (
                    ' class="lang-%s"' % html.escape(lang) if lang else "", html.escape("\n".join(body))))
                i = j + 1
                continue
            m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
            if m:
                level, text = len(m.group(1)), m.group(2)
                hid = self.heading_id(text)
                self.headings.append((level, hid, strip_markup(text)))
                out.append('<h%d id="%s">%s<a class="anchor" href="#%s">#</a></h%d>' % (
                    level, hid, self.inline(text), hid, level))
                i += 1
                continue
            if re.fullmatch(r"-{3,}|\*{3,}", stripped):
                out.append("<hr>")
                i += 1
                continue
            if stripped.startswith("|"):
                j = i
                rows = []
                while j < end and lines[j].strip().startswith("|"):
                    rows.append(lines[j].strip())
                    j += 1
                out.append(self.table(rows))
                i = j
                continue
            if stripped.startswith(">"):
                j = i
                quote = []
                while j < end and lines[j].strip().startswith(">"):
                    quote.append(re.sub(r"^\s*>\s?", "", lines[j]))
                    j += 1
                out.append("<blockquote>%s</blockquote>" % self.blocks(quote, 0, len(quote), 0))
                i = j
                continue
            lm = LIST_ITEM.match(line)
            if lm:
                html_, i = self.list_block(lines, i, end, indent)
                out.append(html_)
                continue
            # A paragraph: until a blank line or another block starts.
            j = i
            para = []
            while j < end:
                nxt = lines[j][indent:] if lines[j][:indent].strip() == "" else lines[j].lstrip()
                s = nxt.strip()
                if not s or (j > i and (s.startswith(("```", "#", "|", ">")) or LIST_ITEM.match(nxt)
                                        or re.fullmatch(r"-{3,}", s))):
                    break
                para.append(s)
                j += 1
            out.append("<p>%s</p>" % self.inline(" ".join(para)))
            i = j
        return "\n".join(out)

    def list_block(self, lines, i, end, indent):
        """One list (bullets or numbers) from lines[i]; returns (HTML, next line)."""
        first = LIST_ITEM.match(lines[i][indent:])
        ordered = first.group(2)[0].isdigit()
        items = []
        j = i
        while j < end:
            line = lines[j][indent:] if lines[j][:indent].strip() == "" else None
            m = LIST_ITEM.match(line) if line is not None else None
            if not m or len(m.group(1)) != len(first.group(1)) or m.group(2)[0].isdigit() != ordered:
                break
            # The item's body: its first line and every following line indented past the marker
            # (or blank, if more indented text follows).
            body_indent = indent + len(m.group(0))
            body = [" " * body_indent + line[len(m.group(0)):]]
            k = j + 1
            while k < end:
                s = lines[k]
                if not s.strip():
                    nxt = next((x for x in lines[k + 1:end] if x.strip()), "")
                    if len(nxt) - len(nxt.lstrip()) >= body_indent - 1 and not LIST_ITEM.match(
                            nxt[indent:]) or (len(nxt) - len(nxt.lstrip()) > indent + len(m.group(1))):
                        body.append("")
                        k += 1
                        continue
                    break
                lead = len(s) - len(s.lstrip())
                if lead <= indent + len(m.group(1)) and (LIST_ITEM.match(s[indent:]) or lead <= indent):
                    break
                body.append(s)
                k += 1
            items.append((m, body, body_indent))
            j = k
            while j < end and not lines[j].strip():
                nxt = next((x for x in lines[j:end] if x.strip()), "")
                nm = LIST_ITEM.match(nxt[indent:]) if nxt[:indent].strip() == "" else None
                if nm and len(nm.group(1)) == len(first.group(1)):
                    j += 1
                else:
                    break
        parts = []
        for m, body, body_indent in items:
            box = ""
            check = re.match(r"^\[([ xX])\]\s+", body[0][body_indent:])
            if check:
                box = '<input type="checkbox" disabled%s> ' % (" checked" if check.group(1) != " " else "")
                body[0] = " " * body_indent + body[0][body_indent + check.end():]
            inner = self.blocks(body, 0, len(body), body_indent)
            # A one-paragraph item loses its <p>.
            if inner.startswith("<p>") and inner.count("<p>") == 1 and "\n" not in inner.split("</p>", 1)[0]:
                inner = inner[3:].replace("</p>", "", 1)
            parts.append("<li%s>%s%s</li>" % (' class="task"' if check else "", box, inner))
        start = ""
        if ordered and first.group(2)[:-1] != "1":
            start = ' start="%s"' % first.group(2)[:-1]
        tag = "ol" if ordered else "ul"
        return "<%s%s>%s</%s>" % (tag, start, "".join(parts), tag), j

    def table(self, rows):
        def cells(row):
            row = row.strip()
            if row.startswith("|"):
                row = row[1:]
            if row.endswith("|") and not row.endswith("\\|"):
                row = row[:-1]
            # split on | not inside a code span and not escaped
            out, cur, code = [], [], False
            k = 0
            while k < len(row):
                c = row[k]
                if c == "\\" and k + 1 < len(row) and row[k + 1] == "|":
                    cur.append("\\|")
                    k += 2
                    continue
                if c == "`":
                    code = not code
                if c == "|" and not code:
                    out.append("".join(cur).strip())
                    cur = []
                else:
                    cur.append(c)
                k += 1
            out.append("".join(cur).strip())
            return out
        head = cells(rows[0])
        body = rows[2:] if len(rows) > 1 and re.fullmatch(r"[|:\-\s]+", rows[1]) else rows[1:]
        h = "".join("<th>%s</th>" % self.inline(c) for c in head)
        b = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % self.inline(c) for c in cells(r))
                    for r in body)
        return '<div class="table"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (h, b)


LIST_ITEM = re.compile(r"^( *)([-*+]|\d+\.)\s+")


# --- the site ----------------------------------------------------------------------------------

# The look: the Nexxus Drako Multimedia design system (maroon and gold, dark first; Orbitron
# for display, Exo 2 for text; flat fields, a 2px focus ring), tuned for reading: display type
# only for the site name and page titles, sentence-case section headings in the accent colour,
# underlined links, a monospace face for code, and one raised panel colour (the docs' own: the
# design system has no token for it). Contrast: every text colour 4.5:1 or better on its ground
# in both themes (the design system's figures; surface-raised is within 0.5% of surface).
FONTS = ("https://fonts.googleapis.com/css2?family=Exo+2:wght@400;600;700"
         "&family=Orbitron:wght@400;700&display=swap")

CSS = """
:root, [data-theme="dark"] {
  --maroon: #7f0000; --gold: #ffd900;
  --surface: #000000; --surface-raised: #121010; --surface-brand: var(--maroon);
  --ink: #ffffff; --ink-muted: #b3a8a8; --accent: var(--gold); --on-brand: var(--gold);
  --on-gold: var(--maroon); --line: #7a6d6d; --line-soft: #2e2828; --focus: var(--gold);
  --link: var(--gold); --danger: #ff5c5c; color-scheme: dark; }
[data-theme="light"] {
  --surface: #ffffff; --surface-raised: #f6f3f3; --ink: #000000; --ink-muted: #5c5050;
  --accent: var(--maroon); --line: #857878; --line-soft: #e4dcdc; --focus: var(--maroon);
  --link: var(--maroon); --danger: #c41e1e; color-scheme: light; }
@media (prefers-color-scheme: light) { :root:not([data-theme]) {
  --surface: #ffffff; --surface-raised: #f6f3f3; --ink: #000000; --ink-muted: #5c5050;
  --accent: var(--maroon); --line: #857878; --line-soft: #e4dcdc; --focus: var(--maroon);
  --link: var(--maroon); --danger: #c41e1e; color-scheme: light; } }
* { box-sizing: border-box; }
html { scroll-padding-top: 16px; }
body { margin: 0; background: var(--surface); color: var(--ink);
       font: 16px/24px "Exo 2", system-ui, sans-serif; }
a { color: var(--link); text-decoration: underline; text-underline-offset: 2px;
    text-decoration-thickness: 1px; }
a:hover { text-decoration-thickness: 2px; }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
#side { position: fixed; top: 0; bottom: 0; left: 0; width: 300px; display: flex;
        flex-direction: column; background: var(--surface-raised); border-right: 1px solid var(--line-soft); }
.brand { background: var(--surface-brand); padding: 16px; }
.brand a { color: var(--on-brand); text-decoration: none; font: 700 17px/22px "HK Modular", Orbitron, sans-serif;
           letter-spacing: 0.03em; text-transform: uppercase; }
.brand .sub { color: #ffffff; font-size: 13px; line-height: 18px; margin-top: 4px; }
.tools { padding: 12px 14px 8px; display: flex; gap: 8px; }
#q { flex: 1; min-width: 0; padding: 7px 10px; border: 1px solid var(--line); border-radius: 4px;
     background: var(--surface); color: var(--ink); font: 14px "Exo 2", sans-serif; }
#theme { border: 1px solid var(--line); border-radius: 4px; background: var(--surface); color: var(--ink);
         font: 600 12px "Exo 2", sans-serif; padding: 0 10px; cursor: pointer; }
#scroll { overflow-y: auto; padding: 0 14px 20px; flex: 1; }
#side h2 { font: 600 12px/16px "Exo 2", sans-serif; letter-spacing: 0.06em; text-transform: uppercase;
           color: var(--ink-muted); margin: 18px 0 6px; border: 0; padding: 0; }
#side ul { list-style: none; margin: 0; padding: 0; }
#nav li a { display: block; padding: 3px 8px; border-radius: 4px; color: var(--ink); text-decoration: none;
            font-size: 14px; line-height: 20px; }
#nav li a:hover { background: var(--line-soft); }
#nav li a.here { background: var(--gold); color: var(--on-gold); font-weight: 600; }
#hits a { display: block; padding: 6px 8px; border-radius: 4px; color: var(--ink); text-decoration: none; }
#hits a:hover, #hits a:focus-visible { background: var(--line-soft); }
#hits .t { font-weight: 600; } #hits .where, #hits .snip { font-size: 13px; line-height: 18px; color: var(--ink-muted); }
#hits mark, mark { background: var(--gold); color: var(--on-gold); border-radius: 2px; }
#menu { display: none; }
main { margin-left: 300px; padding: 32px 48px 64px; }
.page { display: flex; gap: 40px; align-items: flex-start; }
article { flex: 1; min-width: 0; max-width: 980px; }
#toc { position: sticky; top: 24px; width: 230px; flex: none; font-size: 13px; line-height: 18px;
       max-height: calc(100vh - 48px); overflow-y: auto; }
#toc h2 { font: 600 12px/16px "Exo 2", sans-serif; letter-spacing: 0.06em; text-transform: uppercase;
          color: var(--ink-muted); margin: 0 0 8px; border: 0; padding: 0; }
#toc ul { list-style: none; margin: 0; padding: 0; border-left: 1px solid var(--line-soft); }
#toc li a { display: block; padding: 3px 0 3px 12px; color: var(--ink-muted); text-decoration: none; }
#toc li.l3 a { padding-left: 24px; }
#toc li a:hover, #toc li a.on { color: var(--accent); }
#toc li a.on { box-shadow: inset 2px 0 0 var(--accent); }
h1 { font: 400 40px/44px "HK Modular", Orbitron, sans-serif; letter-spacing: 0.02em; text-transform: uppercase;
     color: var(--accent); margin: 0 0 24px; overflow-wrap: anywhere; }
h2, h3, h4, h5, h6 { color: var(--accent); font-family: "Exo 2", sans-serif; font-weight: 700; margin: 40px 0 12px; }
h2 { font-size: 26px; line-height: 32px; border-bottom: 1px solid var(--line-soft); padding-bottom: 8px; }
h3 { font-size: 20px; line-height: 26px; } h4 { font-size: 17px; line-height: 24px; }
.anchor { margin-left: 8px; color: var(--ink-muted); text-decoration: none; font-weight: 400; opacity: 0; }
h1:hover .anchor, h2:hover .anchor, h3:hover .anchor, h4:hover .anchor, .anchor:focus-visible { opacity: 1; }
p, ul, ol, .table, pre, blockquote { margin: 0 0 16px; }
li { margin: 4px 0; } li.task { list-style: none; margin-left: -22px; }
li.task input { accent-color: var(--gold); margin: 0 6px 0 0; vertical-align: -2px; }
code { font: 14px/20px ui-monospace, "Cascadia Mono", Consolas, monospace; background: var(--surface-raised);
       border: 1px solid var(--line-soft); padding: 1px 5px; border-radius: 4px; overflow-wrap: anywhere; }
pre { position: relative; background: var(--surface-raised); border: 1px solid var(--line-soft);
      padding: 14px 16px; border-radius: 8px; overflow-x: auto; }
pre code { background: none; border: 0; padding: 0; overflow-wrap: normal; }
h1 code, h2 code, h3 code, h4 code, h5 code, h6 code { font: inherit; color: inherit; background: none;
       border: 0; padding: 0; letter-spacing: inherit; }
.copy { position: absolute; top: 8px; right: 8px; border: 1px solid var(--line); border-radius: 4px;
        background: var(--surface); color: var(--ink-muted); font: 600 12px "Exo 2", sans-serif;
        padding: 2px 8px; cursor: pointer; opacity: 0; }
pre:hover .copy, .copy:focus-visible { opacity: 1; }
.table { overflow-x: auto; border: 1px solid var(--line-soft); border-radius: 8px; }
table { border-collapse: collapse; font-size: 14px; line-height: 20px; width: 100%; }
th, td { border-bottom: 1px solid var(--line-soft); padding: 8px 12px; vertical-align: top; text-align: left; }
th { background: var(--surface-raised); font-weight: 700; color: var(--accent); }
tbody tr:last-child td { border-bottom: 0; }
td + td, th + th { border-left: 1px solid var(--line-soft); }
blockquote { padding: 4px 16px; border: 1px solid var(--line-soft); border-radius: 8px;
             background: var(--surface-raised); color: var(--ink); }
hr { border: 0; border-top: 1px solid var(--line-soft); margin: 32px 0; }
footer { margin-top: 64px; border-top: 1px solid var(--line-soft); padding-top: 32px; color: var(--ink-muted);
         font-size: 14px; line-height: 20px; max-width: 980px; }
footer p { margin: 0 0 12px; }
footer .values { color: var(--ink); }
/* The three statements side by side in values.md's order, stacked on small screens, each under its
   `heading` title with its flag or badge 48px high and its credit in 12px ink-muted (the design
   system's values.md). They stack wherever the "On this page" list hides too (1180px): below that
   the article is under 800px wide, too narrow for three columns of running text. */
.statements { display: grid; grid-template-columns: repeat(3, 1fr); gap: 40px; margin-bottom: 32px; }
.statements h2 { font: 400 24px/30px "HK Modular", Orbitron, sans-serif; letter-spacing: 0.03em;
                 text-transform: uppercase; color: var(--accent); border: 0; padding: 0; margin: 0 0 16px; }
.statements img { display: block; height: 48px; width: auto; }
.statements .flag { outline: 1px solid var(--line); outline-offset: 0; }   /* the flag's edge on any ground */
/* The 0RWX badge comes in a light version (black ink) and a dark one (white ink): show the one that
   suits the theme in force, the reader's choice or else the system's. */
.statements .badge-light { display: none; }
[data-theme="light"] .statements .badge-light { display: block; }
[data-theme="light"] .statements .badge-dark { display: none; }
@media (prefers-color-scheme: light) {
  :root:not([data-theme]) .statements .badge-light { display: block; }
  :root:not([data-theme]) .statements .badge-dark { display: none; } }
.statements .credit { font-size: 12px; line-height: 16px; color: var(--ink-muted); margin: 8px 0 16px; }
.statements .values { font-size: 14px; line-height: 20px; color: var(--ink); }
footer .copyright { border-top: 1px solid var(--line-soft); padding-top: 16px; }
@media (max-width: 1180px) { .statements { grid-template-columns: 1fr; gap: 32px; } }
@media (max-width: 1180px) { #toc { display: none; } }
@media (max-width: 860px) {
  #side { position: static; width: auto; border-right: 0; border-bottom: 1px solid var(--line-soft); }
  #menu { display: inline-block; margin-left: auto; border: 1px solid var(--on-brand); border-radius: 4px;
          background: transparent; color: var(--on-brand); font: 600 12px "Exo 2", sans-serif; padding: 4px 10px; }
  .brand { display: flex; align-items: center; gap: 12px; }
  #scroll { display: none; max-height: 60vh; } body.open #scroll { display: block; }
  main { margin-left: 0; padding: 20px 16px 48px; } h1 { font-size: 28px; line-height: 32px; } }
"""

SITE_JS = r"""
(function () {
  var root = document.body.getAttribute('data-root');
  // The links are the served addresses (/DOC/X, the root as ../); opened from disk there
  // is no server to find X.html for X, so put the file name back.
  var disk = location.protocol === 'file:';
  function file(h) {
    if (!disk || /^[a-z]+:|^#/.test(h)) return h;
    var i = h.indexOf('#'), path = i < 0 ? h : h.slice(0, i), hash = i < 0 ? '' : h.slice(i);
    if (/\.[a-z]+$/i.test(path)) return h;
    return (path === '' || /\/$/.test(path) ? path + 'index' : path) + '.html' + hash; }
  function link(path, anchor) {
    var h = root + path;
    return file((h || './') + (anchor ? '#' + anchor : '')); }
  if (disk) Array.prototype.forEach.call(document.querySelectorAll('a[href]'), function (a) {
    a.setAttribute('href', file(a.getAttribute('href'))); });
  // The theme: the reader's choice, kept; else the system's.
  var toggle = document.getElementById('theme');
  function stored() { try { return localStorage.getItem('docs-theme'); } catch (e) { return null; } }
  function apply(t) { if (t) document.documentElement.setAttribute('data-theme', t);
    else document.documentElement.removeAttribute('data-theme');
    var dark = t ? t === 'dark' : !matchMedia('(prefers-color-scheme: light)').matches;
    toggle.textContent = dark ? 'Light' : 'Dark';
    toggle.setAttribute('aria-label', dark ? 'Use the light theme' : 'Use the dark theme'); }
  apply(stored());
  toggle.addEventListener('click', function () {
    var dark = document.documentElement.getAttribute('data-theme') === 'dark' ||
      (!document.documentElement.getAttribute('data-theme') && !matchMedia('(prefers-color-scheme: light)').matches);
    var t = dark ? 'light' : 'dark';
    try { localStorage.setItem('docs-theme', t); } catch (e) {}
    apply(t); });
  // The phone menu.
  var menu = document.getElementById('menu');
  menu.addEventListener('click', function () {
    var open = document.body.classList.toggle('open');
    menu.setAttribute('aria-expanded', open ? 'true' : 'false'); });
  // Copy buttons on code blocks.
  document.querySelectorAll('pre').forEach(function (pre) {
    var b = document.createElement('button'); b.className = 'copy'; b.type = 'button'; b.textContent = 'Copy';
    b.addEventListener('click', function () {
      var text = pre.querySelector('code').innerText;
      (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(function () {
        b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy'; }, 1500); },
        function () { b.textContent = 'Select and copy'; }); });
    pre.appendChild(b); });
  // On this page: mark the section being read.
  var links = Array.prototype.slice.call(document.querySelectorAll('#toc a'));
  if (links.length && 'IntersectionObserver' in window) {
    var byId = {}; links.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting && byId[e.target.id]) {
        links.forEach(function (a) { a.classList.remove('on'); }); byId[e.target.id].classList.add('on'); } }); },
      {rootMargin: '0px 0px -75% 0px'});
    Object.keys(byId).forEach(function (id) { var h = document.getElementById(id); if (h) obs.observe(h); }); }
  // Search.
  var q = document.getElementById('q'), hits = document.getElementById('hits'), nav = document.getElementById('nav');
  function esc(s) { return s.replace(/[&<>"]/g, function (c) {
    return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function mark(s, words) { s = esc(s);
    words.forEach(function (w) { if (w) s = s.split(esc(w)).join('<mark>' + esc(w) + '</mark>'); }); return s; }
  function run() {
    var text = q.value.trim().toLowerCase();
    if (text.length < 2) { hits.innerHTML = ''; nav.hidden = false; return; }
    if (typeof SEARCH === 'undefined') { hits.innerHTML = '<div class="where">The search index did not load.</div>'; return; }
    var words = text.split(/\s+/), found = [];
    for (var i = 0; i < SEARCH.length; i++) {
      var e = SEARCH[i], t = e[2].toLowerCase(), b = e[3].toLowerCase(), score = 0, ok = true;
      for (var k = 0; k < words.length; k++) { var w = words[k];
        if (t.indexOf(w) >= 0) score += 10; else if (b.indexOf(w) >= 0) score += 1; else { ok = false; break; } }
      if (ok) found.push([score, e]); }
    found.sort(function (a, b) { return b[0] - a[0]; });
    var out = [];
    found.slice(0, 60).forEach(function (f) {
      var e = f[1], b = e[3], p = b.toLowerCase().indexOf(words[0]), snip = '';
      if (p >= 0) snip = (p > 60 ? '...' : '') + b.substring(Math.max(0, p - 60), p + 140) + '...';
      out.push('<a href="' + link(e[0], e[1]) + '"><div class="t">' + mark(e[2], words) +
               '</div><div class="where">' + esc(e[4]) + '</div>' +
               (snip ? '<div class="snip">' + mark(snip, words) + '</div>' : '') + '</a>'); });
    hits.innerHTML = out.length ? out.join('') : '<div class="where">Nothing found.</div>';
    nav.hidden = true; }
  q.addEventListener('input', run);
  q.addEventListener('keydown', function (ev) {
    if (ev.key === 'Enter') { var first = hits.querySelector('a'); if (first) location.href = first.href; }
    if (ev.key === 'Escape') { q.value = ''; run(); q.blur(); } });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === '/' && document.activeElement !== q && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) {
      ev.preventDefault(); document.body.classList.add('open'); q.focus(); } });
  var param = new URLSearchParams(location.search).get('q');
  if (param) { q.value = param; run(); }
})();
"""

# The three statements every public Nexxus Drako Multimedia surface carries, word for word (the
# design system's values.md: the Acknowledgement's long form for a website footer, the queer-by-design
# statement ("actively backed. Not tolerated, backed.", the design system's wording since it
# dropped em dashes, 2026-12-01), and the AI usage disclosure's long form at this project's level).
# Each flag's credit line is the one values.md gives, with its links.
ABORIGINAL_CREDIT = ('Australian Aboriginal flag designed by <a href="https://en.wikipedia.org/wiki/'
                     'Harold_Thomas_(artist)">Harold Thomas</a>. Vector by Trisreed via <a href="https://'
                     'commons.wikimedia.org/wiki/File:Australian_Aboriginal_Flag.svg">Wikimedia Commons</a>, '
                     'copyrighted free use.')
FLAG_CREDIT = ('Intersex-Inclusive Progress Pride flag designed by <a href="https://en.wikipedia.org/wiki/'
               'Valentino_Vecchietti">Valentino Vecchietti</a>. Vector by Nikki via <a href="https://'
               'commons.wikimedia.org/wiki/File:Intersex-inclusive_pride_flag.svg">Wikimedia Commons</a>, '
               '<a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>.')
# The Intersex-Inclusive Progress Pride flag (Valentino Vecchietti, 2021), the official artwork as
# Wikimedia Commons holds it (File:Intersex-inclusive_pride_flag.svg, CC0 1.0), unchanged: shown beside
# the statement, never redrawn or tinted (the design system's values.md).
FLAG = "intersex-inclusive-pride-flag.svg"
# The Australian Aboriginal flag (Harold Thomas, 1971), beside the Acknowledgement of Country: the
# Wikimedia Commons file in the official on-screen colours (File:Australian_Aboriginal_Flag.svg),
# unchanged. The Australian Government holds its copyright and allows any use, websites included
# (Commonwealth of Australia, 2022); only making physical flags for sale stays licensed.
ABORIGINAL_FLAG = "australian-aboriginal-flag.svg"
ACKNOWLEDGEMENT = ("Nexxus Drako Multimedia is created on the stolen lands of the Jagera and Turrbal "
                   "peoples, in what is now called Brisbane. Sovereignty was never ceded. This always "
                   "was, and always will be, Aboriginal land. I pay my respects to Jagera and Turrbal "
                   "Elders past and present, to all Aboriginal and Torres Strait Islander peoples, and "
                   "to Australian South Sea Islander peoples. "
                   "Colonisation didn't end; it's ongoing, and I back First Nations-led fights for land "
                   "back, treaty and truth-telling.")
QUEER = ("Nexxus Drako Multimedia is queer-run and queer-made. Trans, nonbinary, intersex, asexual, "
         "aromantic, bi, pan, lesbian, gay and every other queer voice is welcome here, and actively "
         "backed. Not tolerated, backed. Transphobia, intersexphobia, homophobia, biphobia, acephobia "
         "and any other bigotry get you removed, no warnings and no debate. Trans rights are human rights.")
# The AI usage disclosure (values.md's long form, at EXECUTE): the same words as the README's
# Disclaimer. HTML, for the 0RWX link and the bold level.
AI_DISCLOSURE = (
    'This project follows the <a href="https://0rwx.com/">0RWX</a> framework at level '
    '<strong>EXECUTE (AI:X)</strong>, which 0RWX calls AI made. Claude (by Anthropic) did most of '
    'the making here: the reverse engineering, the tools and the docs. I (Nexxus) set the direction, '
    'run the in-game tests and review every change.',
    "I'm not anti-AI, and I'm not pro-AI either. I'm pro choice: you get to decide what you're "
    "comfortable with, and this disclosure is here to help you do that. If generative AI really "
    "isn't your thing, that's fair, and this project probably isn't for you. And if you're bringing "
    "far-right politics along, this isn't the place for you either.")
# The official AI:X badge, linked from 0rwx.com, not copied (CC0, Namtao Productions): the light
# version draws in black, for light grounds, the dark one in white, for black (values.md's badge
# rules, with its alt text: the badge code and what 0RWX calls the level).
AI_BADGE = "https://0rwx.com/static/AI-X-%s.svg"
AI_BADGE_ALT = "0RWX AI:X, AI made"
# The badge's credit line, with the links values.md gives it.
AI_CREDIT = ('<a href="https://0rwx.com/">0RWX</a> badge by <a href="https://www.namtao.com/">Namtao '
             'Productions</a>, <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>.')


def sidebar(here, entries):
    """The sidebar's HTML for the page at site path `here`."""
    groups = [("Guides", [e for e in entries if "/" not in e[0]]),
              ("Formats and systems", [e for e in entries if e[0].startswith("DOC/")])]
    out = ['<div class="brand"><div><a href="%s">%s</a>'
           '<div class="sub">Let\'s Make a Soccer Team! (PS2), reverse engineered</div></div>'
           '<button id="menu" type="button" aria-expanded="false" aria-controls="scroll">Menu</button></div>'
           % (relative("index.html", here), SITE_TITLE),
           '<div class="tools"><input id="q" type="search" placeholder="Search the docs ( / )" '
           'aria-label="Search the docs" autocomplete="off">'
           '<button id="theme" type="button">Light</button></div>',
           '<div id="scroll"><div id="hits" role="list"></div><div id="nav">']
    for name, items in groups:
        out.append("<h2>%s</h2><ul>" % name)
        for rel, title in items:
            path = page_path(rel)
            out.append('<li><a href="%s"%s title="%s">%s</a></li>' % (
                relative(path, here), ' class="here" aria-current="page"' if path == here else "",
                html.escape(rel), html.escape(title)))
        out.append("</ul>")
    out.append("</div></div>")
    return "\n".join(out)


def toc(headings):
    """The "On this page" list: the page's level 2 and 3 headings, when it has three or more."""
    items = [(lv, hid, text) for lv, hid, text in headings if lv in (2, 3)]
    if len(items) < 3:
        return ""
    lis = "".join('<li class="l%d"><a href="#%s">%s</a></li>' % (lv, hid, html.escape(text))
                  for lv, hid, text in items)
    return '<nav id="toc" aria-label="On this page"><h2>On this page</h2><ul>%s</ul></nav>' % lis


def page_html(rel, title, body, here, entries, headings, desc):
    up = "../" * here.count("/")
    return """<!doctype html>
<html lang="en-AU"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
%s
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="%s">
<link rel="stylesheet" href="%sstyle.css">
<script>try{var t=localStorage.getItem('docs-theme');if(t)document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>
</head><body data-root="%s">
<nav id="side" aria-label="Docs">%s</nav>
<main><div class="page"><article>%s</article>%s</div>
<footer>
<div class="statements">
<section aria-labelledby="ack-title"><h2 id="ack-title">Acknowledgement of Country</h2>
<img class="flag" src="%s%s" alt="Australian Aboriginal flag" width="80" height="48">
<p class="credit">%s</p>
<p class="values">%s</p></section>
<section aria-labelledby="queer-title"><h2 id="queer-title">Queer by design</h2>
<img class="flag" src="%s%s" alt="Intersex-Inclusive Progress Pride flag" width="76" height="48">
<p class="credit">%s</p>
<p class="values">%s</p></section>
<section aria-labelledby="ai-title"><h2 id="ai-title">AI usage disclosure</h2>
<img class="badge-dark" src="%s" alt="%s" width="48" height="48">
<img class="badge-light" src="%s" alt="%s" width="48" height="48">
<p class="credit">%s</p>
<p class="values">%s</p>
<p class="values">%s</p></section>
</div>
<p class="copyright">%s, from <a href="%s%s">%s</a> on GitHub. GPL-3.0-or-later. A Nexxus Drako Multimedia project.</p>
</footer>
</main>
<script src="%ssearch.js"></script><script src="%ssite.js"></script>
</body></html>
""" % (html.escape(page_title(title)), head_meta(title, here, desc), FONTS, up, up, sidebar(here, entries), body, toc(headings),
       up, ABORIGINAL_FLAG, ABORIGINAL_CREDIT, html.escape(ACKNOWLEDGEMENT),
       up, FLAG, FLAG_CREDIT, html.escape(QUEER),
       AI_BADGE % "dark", AI_BADGE_ALT, AI_BADGE % "light", AI_BADGE_ALT, AI_CREDIT,
       AI_DISCLOSURE[0], html.escape(AI_DISCLOSURE[1]),
       html.escape(title), REPO_URL, rel, html.escape(rel), up, up)


def plain(md_lines):
    """Plain text of Markdown lines, for the search index."""
    text = " ".join(l for l in md_lines if not l.strip().startswith(("```", "<!--")))
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*|#>]", " ", text)
    text = re.sub(r"\s*-{3,}\s*", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def sections(rel, lines, page, title):
    """Search entries [page path, anchor, heading, text, doc title] for each heading's section."""
    out, cur, buf = [], ("", title), []
    ids = iter(page.headings)
    fenced = False
    for line in lines:
        if line.lstrip().startswith("```"):
            fenced = not fenced
        m = None if fenced else re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if m:
            if buf:
                out.append([served(page_path(rel)), cur[0], cur[1], plain(buf)[:4000], title])
            _, hid, text = next(ids)
            cur, buf = (hid, text), []
        else:
            buf.append(line)
    if buf:
        out.append([served(page_path(rel)), cur[0], cur[1], plain(buf)[:4000], title])
    return out


def build(out_dir=None):
    """Convert every page; write the site when `out_dir` is given. Returns (pages, problems)."""
    rels = pages()
    known = set(rels)
    lines = {rel: doclint.read_lines(rel) for rel in rels}
    entries = [(rel, title_of(lines[rel], rel)) for rel in rels]
    converted, index, anchors = {}, [], {}
    for rel, title in entries:
        page = Page(rel, known)
        body = page.convert(lines[rel])
        converted[rel] = (page, title, body)
        anchors[rel] = {hid for _, hid, _ in page.headings}
        index += sections(rel, lines[rel], page, title)
    problems = []
    for rel, (page, _, _) in converted.items():
        for line, dest, anchor, raw in page.links:
            if dest is None:
                path = os.path.normpath(os.path.join(page.base, raw.partition("#")[0]))
                if not os.path.exists(os.path.join(ROOT, path)):
                    problems.append("%s:%d  !! link to %s: no such file" % (rel, line, raw))
            elif anchor and anchor not in anchors[dest]:
                problems.append("%s:%d  !! link to %s: no heading %s on the page" % (rel, line, raw, anchor))
    if out_dir:
        if os.path.isdir(out_dir):
            shutil.rmtree(out_dir)
        for rel, (page, title, body) in converted.items():
            here = page_path(rel)
            path = os.path.join(out_dir, here)
            os.makedirs(os.path.dirname(path) or out_dir, exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(page_html(rel, title, body, here, entries, page.headings,
                                  description(lines[rel], title)))
        for name in (ABORIGINAL_FLAG, FLAG):
            shutil.copyfile(os.path.join(ROOT, "SRC", name), os.path.join(out_dir, name))
        with open(os.path.join(out_dir, "style.css"), "w", encoding="utf-8", newline="\n") as f:
            f.write(CSS.lstrip())
        with open(os.path.join(out_dir, "site.js"), "w", encoding="utf-8", newline="\n") as f:
            f.write(SITE_JS.lstrip())
        with open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
            f.write(sitemap(rels))
        with open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % SITE_URL)
        with open(os.path.join(out_dir, "search.js"), "w", encoding="utf-8", newline="\n") as f:
            f.write("var SEARCH = %s;\n" % json.dumps(index, ensure_ascii=False, separators=(",", ":")))
    return converted, index, problems


# --- commands ----------------------------------------------------------------------------------

def cmd_build(out_dir):
    converted, index, problems = build(out_dir)
    for p in problems:
        print(p)
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out_dir) for f in fs)
    print("%s: %d pages, %d search entries, %d KB" % (out_dir, len(converted), len(index), size // 1024))
    return 1 if problems else 0


def cmd_check():
    converted, index, problems = build()
    for p in problems:
        print(p)
    # No counts: they change with every doc edit, and the regression check is about breakage.
    print("every page converts%s" % (", %d broken links  !!" % len(problems) if problems
                                     else "; every link and #anchor resolves"))
    return 1 if problems else 0


def main(argv):
    if len(argv) == 3 and argv[1] == "build":
        return cmd_build(argv[2])
    if len(argv) == 2 and argv[1] == "check":
        return cmd_check()
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
