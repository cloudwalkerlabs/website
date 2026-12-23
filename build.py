#!/usr/bin/env python3
"""Build the Cloudwalker Labs site into _site/.

Products come from the GitHub organisation's public repositories: name,
description, metadata and README are fetched from the GitHub API at build
time, so no product copy lives in this repo. Standard library only
(Python 3.11+). Set GITHUB_TOKEN to raise the API rate limit.
"""

import datetime
import html
import json
import os
import re
import shutil
import tomllib
import urllib.error
import urllib.request
from pathlib import Path
from string import Template
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
API = "https://api.github.com"
CONFIG = tomllib.loads((ROOT / "site.toml").read_text())
ORG = CONFIG["org"]
BASE = Template((ROOT / "templates" / "base.html").read_text())


# --- GitHub API ---------------------------------------------------------------

def api(path, accept="application/vnd.github+json", body=None):
    """GET (or POST `body` as JSON). Returns parsed JSON, text, or None on 404."""
    req = urllib.request.Request(
        API + path,
        data=json.dumps(body).encode() if body is not None else None,
        method="POST" if body is not None else "GET",
    )
    req.add_header("Accept", accept)
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", f"{ORG}-website-build")
    if token := os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            text = res.read().decode()
            is_json = "json" in res.headers.get("Content-Type", "")
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return None
        raise
    return json.loads(text) if is_json else text


def render_markdown(text):
    """Render GitHub-flavoured Markdown with GitHub's own renderer."""
    return api("/markdown", accept="text/html", body={"text": text, "mode": "gfm"})


# --- README clean-up ------------------------------------------------------------

LINK_ATTR = re.compile(r'\b(href|src)="([^"]*)"')
FIRST_H1 = re.compile(r'^\s*<div class="markdown-heading"[^>]*>\s*<h1\b.*?</div>', re.S)


def absolutize(fragment, repo):
    """Point the README's relative links and images at the repo on GitHub."""
    branch = repo["default_branch"]
    blob = f"https://github.com/{repo['full_name']}/blob/{branch}/"
    raw = f"https://raw.githubusercontent.com/{repo['full_name']}/{branch}/"

    def fix(match):
        attr, url = match.groups()
        if not url or url.startswith(("#", "http:", "https:", "mailto:", "data:", "//")):
            return match.group(0)
        new = urljoin(raw if attr == "src" else blob, html.unescape(url))
        return f'{attr}="{html.escape(new)}"'

    return LINK_ATTR.sub(fix, fragment)


def readme_html(repo):
    rendered = api(f"/repos/{repo['full_name']}/readme", accept="application/vnd.github.html")
    if not rendered:
        return ""
    # Keep what is inside GitHub's <article> wrapper.
    start = rendered.find(">", rendered.find("<article")) + 1
    end = rendered.rfind("</article>")
    body = rendered[start:end] if start > 0 and end > start else rendered
    # The page already shows the product name as its heading.
    body = FIRST_H1.sub("", body, count=1)
    return absolutize(body, repo)


# --- Page helpers ---------------------------------------------------------------

def esc(text):
    return html.escape(text or "")


def nice_date(iso):
    return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%-d %b %Y")


def wordmark():
    """The brand wordmark, recoloured to follow the text colour (light and dark)."""
    svg = (ROOT / "brand" / "logo-wordmark.svg").read_text()
    svg = re.sub(r"<title>.*?</title>", "", svg)
    svg = svg.replace('role="img" aria-label="Cloudwalker Labs"', 'aria-hidden="true" class="wordmark"')
    svg = svg.replace('fill="#12203A"', 'fill="currentColor"')
    return svg.replace('fill="#5A6A86"', 'fill="currentColor" opacity="0.6"')


WORDMARK = wordmark()
YEAR = datetime.date.today().year


def page(path, title, description, content, current=""):
    """Write one page at `path` (relative to _site, e.g. 'about/index.html')."""
    depth = path.count("/")
    root = "../" * depth or "./"
    nav = []
    for key, label, href in [
        ("products", "Products", f"{root}#products"),
        ("about", "About", f"{root}about/"),
    ]:
        cur = ' aria-current="page"' if key == current else ""
        nav.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    nav.append(f'<li><a href="https://github.com/{ORG}">GitHub</a></li>')
    out = OUT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(BASE.substitute(
        title=esc(title), description=esc(description), root=root,
        wordmark=WORDMARK, nav="\n".join(nav), content=content, year=YEAR, org=ORG,
    ))
    print("wrote", out.relative_to(ROOT))


# --- Products ---------------------------------------------------------------------

def products():
    repos = api(f"/orgs/{ORG}/repos?type=public&per_page=100") or []
    skip = set(CONFIG.get("exclude", []))
    repos = [r for r in repos if not r["private"] and not r["fork"] and r["name"] not in skip]
    for repo in repos:
        release = api(f"/repos/{repo['full_name']}/releases/latest")
        repo["release"] = release["tag_name"] if release else None
        repo["release_url"] = release["html_url"] if release else None
    # Most recently worked on first; archived ones last.
    repos.sort(key=lambda r: r["pushed_at"], reverse=True)
    repos.sort(key=lambda r: r["archived"])
    return repos


def meta_items(repo):
    items = []
    if repo["archived"]:
        items.append('<mark>Archived</mark>')
    if repo["language"]:
        items.append(esc(repo["language"]))
    if repo["release"]:
        items.append(esc(repo["release"]))
    return items


def product_card(repo):
    meta = " · ".join(meta_items(repo))
    return f"""<article class="card">
<h3><a href="products/{esc(repo['name'])}/">{esc(repo['name'])}</a></h3>
<p>{esc(repo['description'])}</p>
<footer><small>{meta}</small></footer>
</article>"""


def product_page(repo):
    buttons = [f'<a role="button" href="{esc(repo["html_url"])}">Source on GitHub</a>']
    if repo.get("homepage"):
        buttons.append(f'<a role="button" class="secondary outline" href="{esc(repo["homepage"])}">Website</a>')
    if repo["release_url"]:
        buttons.append(f'<a role="button" class="secondary outline" href="{esc(repo["release_url"])}">'
                       f'Download {esc(repo["release"])}</a>')
    meta = meta_items(repo)
    if repo.get("license") and repo["license"].get("spdx_id") not in (None, "NOASSERTION"):
        meta.append(esc(repo["license"]["spdx_id"]))
    meta.append(f"Updated {nice_date(repo['pushed_at'])}")
    readme = readme_html(repo)
    content = f"""<p><a href="../../#products" class="back">← All products</a></p>
<hgroup class="product-head">
<h1>{esc(repo['name'])}</h1>
<p>{esc(repo['description'])}</p>
</hgroup>
<p class="meta"><small>{" · ".join(meta)}</small></p>
<div class="actions">{"".join(buttons)}</div>
<hr>
<div class="readme">{readme}</div>"""
    page(f"products/{repo['name']}/index.html", f"{repo['name']} · Cloudwalker Labs",
         repo["description"] or repo["name"], content, current="products")


def home(repos):
    cards = "\n".join(product_card(r) for r in repos)
    content = f"""<section class="hero">
<img src="logo-mark.svg" alt="" width="112" height="112">
<h1>{esc(CONFIG['tagline'])}</h1>
<p>{esc(CONFIG['intro'])}</p>
</section>
<section id="products">
<h2>Products</h2>
<div class="cards">
{cards}
</div>
</section>"""
    page("index.html", "Cloudwalker Labs", CONFIG["tagline"], content)


def about():
    rendered = render_markdown((ROOT / "content" / "about.md").read_text())
    page("about/index.html", "About · Cloudwalker Labs", "About Cloudwalker Labs",
         f'<div class="prose">{rendered}</div>', current="about")


def static_files():
    shutil.copytree(ROOT / "static", OUT, dirs_exist_ok=True)
    colours = (ROOT / "brand" / "colors.css").read_text()
    styles = (ROOT / "static" / "style.css").read_text()
    (OUT / "style.css").write_text(f"{colours}\n{styles}")
    shutil.copytree(ROOT / "brand" / "favicon", OUT, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("app-icon.svg"))
    shutil.copy(ROOT / "brand" / "logo-mark.svg", OUT / "logo-mark.svg")
    (OUT / ".nojekyll").touch()


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    static_files()
    repos = products()
    home(repos)
    for repo in repos:
        product_page(repo)
    about()


if __name__ == "__main__":
    main()
