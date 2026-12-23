# Cloudwalker Labs brand

The **Hiker** carries a light blue cloud as a backpack. The figure is navy on
light backgrounds and white on dark backgrounds.

## Files

| File | Use |
|---|---|
| `logo-mark.svg` | Default two-colour mark. Follows the browser's colour scheme. |
| `logo-mark-night.svg` | The mark in night navy, for one-colour print. |
| `logo-mark-white.svg` | The mark in white, for dark or photo backgrounds. |
| `logo-lockup.svg` | Mark + "cloudwalker labs", for light backgrounds. |
| `logo-lockup-white.svg` | Mark + name, for dark backgrounds. |
| `logo-wordmark.svg` | The name on its own. |
| `colors.css` | Brand colours included in the site's stylesheet at build time. |
| `favicon/` | Browser and app icons (see below). |
| `generate.py` | Rebuilds every SVG above from one definition of the mark. |

The wordmark is set in [Space Grotesk](https://fonts.google.com/specimen/Space+Grotesk)
(SIL Open Font License): "cloudwalker" in Bold, "labs" in Medium, tracking −0.02em.
In the SVGs the letters are converted to outlines, so they render the same without the font installed.

## Colours

| Name | Hex | Use |
|---|---|---|
| Cloud | `#6094D8` | Backpack, browser theme and accents |
| Sky | `#386DB2` | Light-mode links and primary buttons in both themes |
| Sky light | `#7FB0F5` | Dark-mode links |
| Sky wash | `#EEF3FB` | Tinted surfaces |
| Night | `#12203A` | Hiker, text and dark backgrounds |
| Slate | `#5A6A86` | Secondary text |
| Ground | `#F5F7FA` | Page background |

## Favicon

The site build copies the icons from `favicon/` to the site root. The page
template references them in `<head>`.

```html
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#6094D8">
```

`favicon.svg` uses the same adaptive artwork as `logo-mark.svg`.
`favicon.ico` holds 16, 32 and 48 px versions for older browsers.
The Apple touch icon and web app icons use a padded white background.

## Rebuilding

Edit `mark_body` in `generate.py`, then run these commands from the repository root.

```sh
python3 -m venv .venv && .venv/bin/pip install fonttools
# Space Grotesk variable font: https://github.com/google/fonts/tree/main/ofl/spacegrotesk
.venv/bin/python brand/generate.py 'path/to/SpaceGrotesk[wght].ttf' brand

# PNG and ICO files (needs librsvg and ImageMagick)
cd brand/favicon
for n in 16 32 48; do rsvg-convert -w $n -h $n favicon.svg -o icon-$n.png; done
for n in 192 512; do rsvg-convert -w $n -h $n app-icon.svg -o icon-$n.png; done
rsvg-convert -w 180 -h 180 app-icon.svg -o apple-touch-icon.png
magick icon-16.png icon-32.png icon-48.png favicon.ico
mv icon-16.png favicon-16x16.png; mv icon-32.png favicon-32x32.png; rm icon-48.png
```
