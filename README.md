# Portfolio — Janos Lei A. Arana

**Live:** https://janos-arana.vercel.app

Personal portfolio site. Plain HTML, CSS and JavaScript — no build step.

## Structure

```
index.html        all content lives here
css/style.css     design tokens (dark/light), layout, components
js/main.js        theme, nav highlighting, Ctrl+K palette, typing test, GitHub graph
assets/           photo.jpg, favicon.svg, projects/*.jpg
```

## Editing content

- **Bio / hero** — `<section class="hero">` in `index.html`.
- **Projects** — duplicate an `<article class="project">` block.
- **Experience, skills, certs, orgs** — each is a plain list in its section.
- Anything still marked with `class="placeholder"` shows a yellow *placeholder* badge; remove the class once real content is in.
- **Hero photo (follows the cursor):** take 9 photos — `center, up, up-right, right, down-right, down, down-left, left, up-left`, named by where your eyes point *in the photo* — put them in one folder and run
  `python3 tools/make_gaze.py <folder> [--zoom 1.3] [--up 0.05]`.
  It writes `assets/gaze/*.webp` plus a contact sheet at `tools/src/gaze-contact-sheet.jpg` to check alignment. Until `center.webp` exists the site shows initials.

## Running locally

Open `index.html` in a browser, or serve the folder:

```
npx serve .
```

## Deploy

Push to `main`. Vercel is connected to this repo and deploys automatically; no framework preset or build command needed (static).

## Shortcuts

- `Ctrl/Cmd + K` — jump to a section
- `Ctrl/Cmd + J` — typing test
