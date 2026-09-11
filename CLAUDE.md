# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A single-file portfolio site. No build step, no framework, no JS/CSS dependencies beyond two Google Fonts loaded via `<link>`. `index.html` contains all HTML, CSS, and JS inline. Two standalone Python scripts support it but are not part of the site's runtime.

## Commands

There is no build, lint, or test suite — it's static HTML/CSS/JS opened directly or served as-is.

```bash
# Local preview (avoids CORS issues once video files are added)
python3 -m http.server 8000        # http://localhost:8000

# Regenerate the concept graph from real GitHub repo data (requires network)
python3 graph_data.py <github-username>
# GITHUB_TOKEN env var raises the unauthenticated 60/hr rate limit to 5000/hr
# Prints a `var GRAPH = {...}` object — paste it over the placeholder GRAPH in index.html by hand

# Generate a palette-matched QR code for the deployed URL
pip install segno
python3 make_qr.py https://yourdomain.dev
# Writes portfolio-qr.svg and portfolio-qr.png
```

## Architecture

`index.html` is organized into four stacked sections, each self-contained:

```
hero bento          identity · video · photo · currently · contact
concept graph       bipartite, projects <-> concepts, force layout solved once
selected work       Equi-Metrics (hero) · Fih · Synthony
the longer version  expandable AMA rows
```

- **Theme toggle**: a sun/moon icon button inline above the hero bento. An inline script in `<head>` sets `data-theme` on `<html>` before first paint (from `localStorage`, falling back to `prefers-color-scheme`) to avoid a flash of the wrong theme; a click handler in the main script flips it and persists the choice. The concept graph and media placeholders hardcode their own dark background independent of the CSS theme variables, so they don't need theme-aware treatment.
- **Concept graph**: bipartite by construction — nodes are projects and concepts, edges mean a project actually uses that concept. It is *not* auto-synced with GitHub; `graph_data.py` fetches live repo topics/languages and prints a `GRAPH` object that must be manually pasted into `index.html`. The graph is only as good as the GitHub repos' topics — repos without topics fall back to a language breakdown.
  - The force layout uses a **fixed PRNG seed** (`SEED = 26974` in the script), not `Math.random()` — that seed was chosen by sweeping tens of thousands of candidates for the widest node/label clearance on this exact dataset, scored by the *weakest* of: distance from the SVG edge, closest node-to-node gap, and closest label-to-other-node-circle gap (see `marginsFor()` and the `separate()` collision pass right after `solve()`). If you significantly change `GRAPH` (add many nodes, much longer labels), re-run a seed sweep rather than assuming 26974 still holds; a couple of new nodes is fine as-is.
  - Concept nodes are colored by **position** in `GRAPH.concepts` (`.gn-c0`…`.gn-c7`, an 8-hue categorical palette validated against the tile's `#1E2B24` background), not by id — reordering/renaming concepts just works, adding a 9th wraps back to `.gn-c0`. Projects stay hardcoded off-white (`#E6EFE4`) so they read as a distinct category from concepts.
  - Nodes are **draggable** (pointer events, no re-simulation of the rest of the graph while dragging — only the dragged node and its own edges/label move live) and there's a **Reset layout** button that eases every node back to the solved `x0`/`y0` positions captured right after `solve()`+`separate()`.
- **AMA rows**: an accordion, single-open by default (multi-open is a one-line change noted in the script). Collapsed state shows logo/title/stack/dates on one line; expanded reveals Q&A and photos.
- Offscreen video/canvas loops are paused via `IntersectionObserver` to avoid wasted work below the fold.

## Design system

Defined as CSS custom properties at the top of `index.html`. The one rule that matters: **`--accent` (cyan, `#69FFF1`) means "active" and appears nowhere else** — not on buttons, not on headings. Introducing it elsewhere is the fastest way to make this look like a generic dark dev portfolio instead of this one.

The site supports light and dark themes via a `data-theme` attribute on `<html>`. `--paper`, `--leaf`, and `--accent` are fixed brand fills that don't change between themes; `--ground`, `--leaf-ink`, and `--focus` are theme-aware roles (page background, text-safe leaf green, and the focus-ring color respectively) because bright leaf/cyan text that reads fine on the dark `--paper` background goes nearly invisible on a light page. When adding new UI, pick colors from these theme-aware tokens rather than hardcoding a value that only works in one theme.

The inverse gotcha: elements with a permanently-dark background regardless of theme (`#graph`, `.shot`, `.media`) must NOT use the theme-aware `--ink`/`--ink-soft`/`--line-strong` vars for their own text/borders — those vars flip to dark colors in light mode and go dark-on-dark against a background that never changes. Hardcode the dark-mode value directly instead (see the comments above `#graph .gt` and `.shot` for the pattern).

Other constraints baked into the CSS that should not be casually reverted:
- No drop shadows — depth comes from the color ramp (`--paper` → `--panel` → `--moss`), not elevation.
- `--radius: 4px`, deliberately not the 12–16px default.
- Never pure `#fff` (reads as a rendering error against the greens); body text uses `--ink` (`#E6EFE4`).
- `--sage` (`#63A46C`) on `--paper` is ~4.7:1 contrast — fine for borders/logo chips, not for small body text.
- Bricolage Grotesque for headings/UI, Newsreader (serif) for prose — the serif is reserved for the AMA answers specifically because they read as real paragraphs.
- All non-triggered motion happens once on load; everything else fires only on click/hover, and `prefers-reduced-motion` is respected throughout.

When making visual/design changes to `index.html`, use the `frontend-design` skill installed in `.claude/skills/` — it encodes the studio-quality bar and anti-patterns this design system is already built around.

## Deploying

The repo must be named exactly `knguyen0923.github.io` for GitHub Pages to serve it at the domain root — any other name puts the site under a subpath and breaks relative paths like `clips/fih.mp4`. `index.html` must live at the repo root, not in a subfolder.

## Remaining work

Everything technical (theme toggle, interactive concept graph, favicon, OG/Twitter tags, meta description, skip link, resume link) is done. What's left is content only the site's owner can supply — search `index.html` for `[brackets]`/`REPLACE` to find every spot:

- [ ] Name, location, and the "open to" line in `.identity`/`.meta`
- [ ] "Currently reading" and "currently learning" in the Currently tile
- [ ] Real email address (currently `mailto:you@example.com`) and LinkedIn URL
- [ ] The Equi-Metrics benchmark number (search `ADD:`) — highest-leverage single edit per the README
- [ ] Real dates on all 3 AMA rows (Equi-Metrics, Fih, Synthony)
- [ ] The "what I'd do differently" answer for Synthony
- [ ] 4 video clips (search `VIDEO SLOT`) and the photo slots (search `PHOTO SLOT`)
- [ ] GitHub topics on each repo, then regenerate the concept graph: `python3 graph_data.py knguyen0923` (see README > Build checklist for suggested topics per repo)
- [ ] `og:url` meta tag — update once a final domain is chosen (currently defaults to `https://knguyen0923.github.io/`)
- [ ] `og:image` — currently commented out; add a real 1200×630 screenshot and uncomment the tag + switch `twitter:card` to `summary_large_image`
- [ ] Repo hygiene noted in the README (PikaRAG/RichardBit READMEs, dropping `coolmovie`/`softeng` from the graph)
