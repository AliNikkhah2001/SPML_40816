# SPML interactive teaching deck

Full-width HTML slide session for **Security and Privacy in Machine Learning (40816)**.  
Bottom-up path: math → calculus → probability → convex opt → ML → adversarial (HW1).

## Run on localhost

From the course root (`SPML_40816`):

```bash
python3 -m http.server 8080
```

Open [http://127.0.0.1:8080/teach/](http://127.0.0.1:8080/teach/).

(Fetching JSON modules requires a local server; `file://` may be blocked by the browser.)

## Controls

| Action | How |
|---|---|
| Next / previous | Buttons, `→` / `←`, `Space` / `PageDown` |
| Jump topic | Left table of contents |
| Sources | Top bar → **Sources** (`resources/catalog.html`) |
| Mobile TOC | **Contents** button |

## Add a new topic

1. Create `content/modules/NN-short-name.json`:

```json
{
  "id": "NN-short-name",
  "title": "My topic",
  "slides": [
    {
      "title": "Slide title",
      "lead": "One-line hook (optional)",
      "html": "<p>Math with $x$ and $$y=Wx$$.</p>",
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
3. Put PDFs in `resources/` and refresh the browser.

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
  css/teach.css
  js/teach.js             # loader + navigation + plots
  content/manifest.json   # hierarchical TOC
  content/modules/*.json  # slide bodies
  resources/              # downloaded books, papers, slides
  README.md
```

## Legal note

Only author-hosted / CUP-permitted / arXiv PDFs are stored locally. See `resources/catalog.html` for provenance and re-download commands.
