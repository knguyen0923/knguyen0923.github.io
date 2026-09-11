# Portfolio

Single-file portfolio site. No build step, no framework, no dependencies
beyond two Google fonts. Open `index.html` in a browser and it runs.

---

## Files

| File | What it is |
|---|---|
| `index.html` | The whole site. HTML, CSS, and JS in one file. |
| `graph_data.py` | Regenerates the concept graph from the GitHub API. |
| `make_qr.py` | Generates a palette-matched QR code for the live URL. |
| `portfolio-qr-sample.svg` | Example QR output, encodes a placeholder domain. |

### Local preview

Opening the file directly works, but a local server avoids CORS
surprises once real video files are added:

```bash
python3 -m http.server 8000
# http://localhost:8000
```

VS Code's Live Server extension does the same thing with auto-reload.

---

## Design system

Five colors from a supplied palette, plus three derived steps needed to
build depth between them.

| Variable | Hex | Role |
|---|---|---|
| `--paper` | `#233329` | Page ground, darkest step |
| `--panel` | `#2B3B30` | Tile surface *(derived)* |
| `--moss` | `#3D4231` | Olive tile fill *(derived from `#6A7152`)* |
| `--sage` | `#63A46C` | Borders, logo chips, secondary UI |
| `--leaf` | `#63D471` | Links, outcome rules, primary button |
| `--accent` | `#69FFF1` | **Active state only** |
| `--ink` | `#E6EFE4` | Body text, warm off-white |
| `--ink-soft` | `#A9BCA9` | Secondary text |
| `--ink-faint` | `#7E8F7E` | Labels |

**The one rule worth keeping:** cyan means *active*. It appears on the
highlighted cluster in the concept graph and the keyboard-focus ring.
Nothing else. The moment it shows up on a button or a heading, the page
starts looking like every other dark dev portfolio.

Type is Bricolage Grotesque for headings and UI, Newsreader for prose.
The serif exists for the AMA answers specifically — they're real
paragraphs and read better as writing than as interface text.

Other constraints that are deliberate, not accidental:

- No drop shadows anywhere. Depth comes from color steps.
- `--radius` is `4px`, not the usual `12–16px`.
- Never pure `#fff` — it looks like a rendering error against green.
- `#63A46C` on `#233329` is ~4.7:1. Fine for borders and the logo chips
  where it currently lives. Don't move it onto small body text.
- Motion happens once on load, then only in response to a click or hover.
  `prefers-reduced-motion` is respected throughout.

---

## Build checklist

Ordered by how much each one moves the needle.

### 1. The Equi-Metrics number

You benchmarked XGBRanker, CatBoost, LightGBM, and a tuned neural net
against each other, which means you measured something. NDCG, top-3 hit
rate, whatever it was — put it in.

Search `index.html` for `ADD: the number`.

This is the single highest-value edit on the list. It's the difference
between "I trained some models" and "I trained some models and here is
how well they worked."

### 2. Fill the 14 placeholders

Everything still needing input is wrapped in `[square brackets]` or
flagged with a `REPLACE` comment. Search for `[` and `REPLACE`.

- Name, city, email, LinkedIn
- Currently: what you're reading and learning
- Real dates on the three AMA rows
- The AMA answers marked as prompts

The "what did I actually build" answers are already accurate — they came
from your READMEs. The "hardest problem" and "why I built it" answers are
prompts, because inventing those would have left you with plausible
fiction you'd need to find and delete before an interview.

### 3. Video

`Fih` is the best candidate. It's physical hardware that talks back and
has motors reacting to volume — that beats a screen recording, and nobody
else's portfolio has it.

Three slots exist. Search `VIDEO SLOT`. Uncomment the `<video>` tag and
drop files into `clips/`.

```bash
ffmpeg -i raw.mov -vf scale=1280:-2 -crf 28 -an clips/fih.mp4
ffmpeg -i raw.mov -vf "scale=1280:-2,select=eq(n\,0)" -vframes 1 clips/fih-poster.jpg
```

Target 10–20 seconds and under 2MB. Always set a `poster`. Below-the-fold
videos keep `preload="none"`. An `IntersectionObserver` at the bottom of
the file already pauses offscreen loops.

### 4. Add topics to your repos

The concept graph is currently hardcoded, because none of your repos have
topics and `graph_data.py` would fall back to a language chart.

Suggested topics:

- **Synthony** — `audio-processing` `music-transcription` `source-separation` `llm-agents` `fastapi`
- **Equi-Metrics** — `machine-learning` `ranking-models` `xgboost` `feature-engineering` `fastapi` `react`
- **Fih** — `esp32` `embedded` `voice-assistant` `text-to-speech` `gemini-api`
- **PikaRAG** — `rag` `llm` `retrieval` `discord-bot`

Then regenerate and paste the output over the `GRAPH` object:

```bash
python3 graph_data.py knguyen0923
```

Twenty minutes of work, and it improves GitHub search for you regardless
of the portfolio.

### 5. Repo hygiene

Two repos undercut you right now:

- **PikaRAG** — the README is one line identical to the description.
  The name promises RAG work; anyone who clicks through learns nothing.
- **RichardBit** — the README is empty. It contributes nothing to the
  graph except "TypeScript."

Also consider dropping `coolmovie` and `softeng` from the `links` array.
They're coursework, and they pull the graph toward "JavaScript web apps,"
which isn't the story the other four tell.

---

## Deploying

Name the repo exactly **`knguyen0923.github.io`**. That publishes at the
root. Any other name lands the site under a subpath, where relative paths
like `clips/fih.mp4` resolve differently and break things that worked
locally.

1. Create the public repo `knguyen0923.github.io`
2. `index.html` goes at the root, not in a folder
3. Push
4. Settings → Pages → deploy from `main`, root folder
5. Register a domain (~$12–15/yr; Cloudflare sells at cost)
6. Settings → Pages → Custom domain, then add the DNS records it shows
7. Tick **Enforce HTTPS** — mandatory for `.dev`
8. Open it on an actual phone and confirm the grid collapses and the
   theme toggle still works

For an instant preview before any of that, drag the folder onto
Netlify Drop.

Two extras while you're there: fill the repo's About field and website
field, and consider a repo named just `knguyen0923` — its README renders
at the top of your GitHub profile, which is currently bare.

---

## QR code

```bash
pip install segno
python3 make_qr.py https://yourdomain.dev
```

Writes SVG for print and PNG for screens, in deep green on white.

- Point it at a domain you own, never a shortener. You can't edit a
  printed code, but you can always change where your own domain redirects.
- Short URLs make smaller, more reliable codes. `yourname.dev` produced a
  25-module symbol; a long path pushes it to 33 or 41.
- Print the URL in text next to it. Plenty of people won't scan a square.
- Dark-on-light only. Cyan has nowhere near enough luminance contrast.

---

## Page structure

```
hero bento          identity · video · photo · currently · contact
concept graph       bipartite, projects ←→ concepts, force layout solved once
selected work       Equi-Metrics (hero) · Fih · Synthony
the longer version  expandable AMA rows
```

**Theme toggle** — sun/moon icon, top-right of the page. Defaults to the
visitor's OS light/dark preference, then remembers a manual override in
`localStorage`. The concept graph and media placeholders keep their own
fixed dark background regardless of theme.

**Concept graph** — bipartite by design. An edge means a project actually
uses that concept, so concepts spanning several projects size themselves
into hubs. The largest node is "Built for a hobby of mine," which spans
Synthony, PikaRAG, Equi-Metrics, and Fih. That's the most distinctive
claim on the page; most portfolios can't make it.

**AMA rows** — collapsed, each row shows logo, title, stack, and dates on
one scannable line so a recruiter gets the timeline without clicking.
Expanded, it opens into Q&A and photos. Keyboard accessible, single-open
by default (there's a comment in the script to allow multiple).

A commented-out employer row sits at the top of the AMA section, ready
for when you have an internship or job to add.

---

## Porting to Next.js later

Not necessary — this is fast as-is and has no build step. If you do:

- Grid spans map onto Tailwind `col-span-*` directly
- The AMA accordion becomes one component with `useState`
- The concept graph becomes `useEffect` + `useRef` on an SVG
- Astro is the better fit if it stays mostly static
