# Cloudwalker Labs brand

The mark is **"the cloud walks"**: a cloud with two legs mid-stride underneath, in a single colour.

## Files

| File | Use |
|---|---|
| `logo-mark.svg` | The mark in sky blue. The default logo. |
| `logo-mark-night.svg` | The mark in night navy, for one-colour print. |
| `logo-mark-white.svg` | The mark in white, for dark or photo backgrounds. |
| `logo-lockup.svg` | Mark + "cloudwalker labs", for light backgrounds. |
| `logo-lockup-white.svg` | Mark + name, for dark backgrounds. |
| `logo-wordmark.svg` | The name on its own. |
| `colors.css` | Brand colours as CSS custom properties. |
| `favicon/` | Browser and app icons (see below). |
| `generate.py` | Rebuilds every SVG above from one definition of the mark. |

The wordmark is set in [Space Grotesk](https://fonts.google.com/specimen/Space+Grotesk)
(SIL Open Font License): "cloudwalker" in Bold, "labs" in Medium, tracking −0.02em.
In the SVGs the letters are converted to outlines, so they render the same without the font installed.

## Colours

| Name | Hex | Use |
|---|---|---|
| Sky | `#2B6CD9` | The mark, links, accents |
| Sky light | `#5B9BF0` | The mark on dark backgrounds |
| Sky wash | `#EEF3FB` | Tinted surfaces |
| Night | `#12203A` | Text, dark backgrounds |
| Slate | `#5A6A86` | Secondary text |
| Ground | `#F5F7FA` | Page background |

## Favicon

Copy the contents of `favicon/` to the site root and add to `<head>`:

```html
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#2B6CD9">
```

`favicon.svg` switches to the lighter blue when the browser is in dark mode.
`favicon.ico` holds 16, 32 and 48 px versions for older browsers.

## Rebuilding

Edit the mark in `generate.py` (`mark_body`), then:

```sh
python3 -m venv .venv && .venv/bin/pip install fonttools
# Space Grotesk variable font: https://github.com/google/fonts/tree/main/ofl/spacegrotesk
.venv/bin/python brand/generate.py path/to/SpaceGrotesk[wght].ttf brand

# PNG and ICO files (needs librsvg and ImageMagick)
cd brand/favicon
for n in 16 32 48 192 512; do rsvg-convert -w $n -h $n ../logo-mark.svg -o icon-$n.png; done
rsvg-convert -w 180 -h 180 app-icon.svg -o apple-touch-icon.png
magick icon-16.png icon-32.png icon-48.png favicon.ico
mv icon-16.png favicon-16x16.png; mv icon-32.png favicon-32x32.png; rm icon-48.png
```
