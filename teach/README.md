# SPML interactive teaching deck

Full-width HTML slide session for **Security and Privacy in Machine Learning (40816)**.  
Bottom-up path: math → calculus → probability → convex opt → ML → adversarial (HW1).

**Format.** Every module follows the shared
[Student Walkthrough](../../_shared/student-walkthrough/README.md)
standard (also summarized in the repo root [`AGENTS.md`](../../../../AGENTS.md)):
ask/orient → warm-up → derivation with *why* → how the idea arose →
corner/what-if → practice → HW1 theory or practical sample when relevant →
further study. Prefer more slides over one overloaded slide.

## Run on localhost

From the course root (`SPML_40816`):

```bash
python3 -m http.server 8080
```

Open [http://127.0.0.1:8080/teach/](http://127.0.0.1:8080/teach/).

(Fetching JSON modules requires a local server; `file://` may be blocked by the browser.)

From the semester `courses/` tree you can also serve everything and open
`SPML_40816/teach/`:

```bash
python3 -m http.server 8020 --directory /home/ali/Documents/university/courses
```

## Controls

| Action | How |
|---|---|
| Next / previous | Buttons, `→` / `←`, `Space` / `PageDown` |
| Jump topic | Left table of contents |
| Sources | Top bar → **Sources** (`resources/catalog.html`) |
| Mobile TOC | **Contents** button |

## Slide box vocabulary

Use the walkthrough-aligned classes in `css/teach.css`:

| Role | Class |
|------|--------|
| Ask / orient | `box think` or `box prereq` |
| Warm-up | `box example` / `box practice` |
| Why / intuition | `box intuition` |
| Corner / what-if | `box watch`, `box corner`, `box whatif` |
| Takeaway | `box result` |
| HW sample | `box hwq` / `box hwsol` |

Each box should include `<p class="box-title">…</p>` when practical.

## Add a new topic

1. Create `content/modules/NN-short-name.json`:

```json
{
  "id": "NN-short-name",
  "title": "My topic",
  "slides": [
    {
      "title": "What are we trying to understand?",
      "lead": "One-line hook (optional)",
      "html": "<aside class=\"box think\"><p class=\"box-title\">Ask</p><p>…</p></aside>",
      "plots": [{ "type": "lp-balls-2d", "caption": "optional" }],
      "sources": [
        { "label": "Local PDF", "path": "resources/papers/example.pdf", "pages": "1–5" }
      ],
      "videos": [
        { "label": "YouTube intuition", "url": "https://www.youtube.com/watch?v=..." }
      ]
    }
  ]
}
```

2. Register `{ "id": "NN-short-name" }` under a section in `content/manifest.json`.
3. Expand the module into the full Student Walkthrough sequence (see above).
4. Put PDFs in `resources/` and refresh the browser.

### Built-in plot types (`js/teach.js`)

- `lp-balls-2d`
- `logistic-loss`
- `volume-shell` (optional `d`)
- `fgsm-box`

Add new drawers in `drawPlot()`.

## Layout

```
teach/
  index.html              # player shell
  css/teach.css           # includes walkthrough box aliases
  js/teach.js             # loader + navigation + plots
  content/manifest.json   # hierarchical TOC
  content/modules/*.json  # slide bodies (Student Walkthrough)
  resources/              # downloaded books, papers, slides
  README.md
```

## Related course links

- Study map (ordered path): [`../study/`](../study/)
- HW1 detailed walkthrough: [`../hw1/theory-solutions.html`](../hw1/theory-solutions.html)
- Shared format spec: [`../../_shared/student-walkthrough/README.md`](../../_shared/student-walkthrough/README.md)

## Legal note

Only author-hosted / CUP-permitted / arXiv PDFs are stored locally. See `resources/catalog.html` for provenance and re-download commands.
