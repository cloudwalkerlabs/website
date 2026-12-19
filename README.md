# Cloudwalker Labs website

The Cloudwalker Labs website: a home page listing our products, a page per product, and an About page.

Product pages are built from this organisation's public GitHub repositories. Each repo's
description, latest release and README are fetched at build time, so product copy lives
in its own repo, not here. To change what a product page says, edit that repo's README
or description.

## Layout

| Path | What it is |
|---|---|
| `build.py` | Builds the site into `_site/` (Python 3.11+, standard library only). |
| `site.toml` | The home page's tagline and intro, and repos to leave out. |
| `content/about.md` | The About page (Markdown). |
| `templates/base.html` | The page shell: header, nav, footer. |
| `static/style.css` | Brand colours and layout on top of [Pico CSS](https://picocss.com). |
| `brand/` | Logo, colours and favicons. See `brand/README.md`. |

No JavaScript is shipped to visitors.

## Build locally

```sh
GITHUB_TOKEN=$(gh auth token) python3 build.py
python3 -m http.server -d _site
```

The token is optional; without it the GitHub API allows 60 requests an hour.

## Publishing

Pushing to `main` builds and deploys to GitHub Pages (`.github/workflows/pages.yml`).
The site also rebuilds daily, so product READMEs and releases stay current; run the
workflow by hand from the Actions tab to refresh it sooner.
