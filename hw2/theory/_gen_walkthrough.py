#!/usr/bin/env python3
"""Emit MD + TeX + HTML for the SPML HW2 theory solutions.

Source of truth: content_data.py (content_p1..p4.py).  This script dumps it to
walkthrough_content.json (hints notation/watch/in_words/visual/further are inline keys),
then renders:
    solutions-walkthrough.md, hw2-theory-qa.tex, ../theory-solutions.html

Run:  python3 _gen_walkthrough.py
      (cd theory && pdflatex -interaction=nonstopmode hw2-theory-qa.tex   # or tectonic)
Math in the HTML is typeset at build time (inline SVG, no JavaScript): run `npm install` once in this
folder (mathjax-full, see package.json); without node the page falls back to runtime MathJax.
"""
from __future__ import annotations

import json
from pathlib import Path

from content_data import PROBLEMS
from interactive_overlays import apply_overlays
from walkgen_common import PREAMBLE, render_html, render_markdown, render_tex

THEORY = Path(__file__).resolve().parent
ROOT = THEORY.parent
CONTENT = THEORY / "walkthrough_content.json"

INTRO = (
    "Solutions for Problems 1–4 (all 15 sub-parts of the handout). Each part states what is asked; "
    "gives a notation hint and a watch-the-notation box; paraphrases the idea in words; sometimes adds a picture; "
    "adds a Mermaid idea-map, a live interactive diagram, and a tiny Python playground when it helps see the claim; "
    "works a small numeric example; derives the result step by step with the reason for each step (every named "
    "tool is stated with its formula and why its hypotheses hold); checks corner cases; ends with the conclusion and "
    "a further-study block. The handout asks for solutions written by hand: the submission artifact is the "
    "handwriting sheet, this walkthrough is the study version."
)

CFG = {
    "md_title": "SPML 40816 — Homework 2 theoretical solutions",
    "intro_md": INTRO + " Handout: `SPML-HW2-Theoretical.pdf` (due 20 Azar = 11 December 2026).",
    "intro_tex": INTRO.replace("–", "--"),
    "tex_title": r"Homework 2 -- Theoretical solutions\\[0.35em]\large SPML 40816 -- Security and Privacy in Machine Learning",
    "tex_author": "Problems 1--4",
    "tex_date": "Fall 2026 -- due 20 Azar (11 December)",
    "tex_extra": [],
    "html_title": "Homework 2 — Theoretical solutions · SPML 40816",
    "css": "../assets/student-theory.css",
    "mathjax_local": "../assets/vendor/mathjax/es5/tex-chtml.js",
    "nav": [("../index.html", "Course", False), ("../homeworks/index.html", "Homeworks", False),
            ("./index.html", "Homework 2", False), ("./theory-solutions.html", "Detailed walkthrough", True),
            ("./theory-solutions-handwrite.html", "Handwriting sheet", False)],
    "crumb": "Homework 2 · theoretical solutions · due 20 Azar",
    "h1": "Homework 2 — Theoretical solutions",
    "lede_html": (INTRO + " "
                  'PDF: <a href="theory/hw2-theory-qa.pdf">hw2-theory-qa.pdf</a> · '
                  'LaTeX: <a href="theory/hw2-theory-qa.tex">hw2-theory-qa.tex</a> · '
                  'Markdown: <a href="theory/solutions-walkthrough.md">solutions-walkthrough.md</a> · '
                  'Handwriting sheet: <a href="theory-solutions-handwrite.html">HTML</a> · '
                  '<a href="theory/hw2-theory-handwrite.pdf">PDF</a> · '
                  'Similar playgrounds: <a href="theory-playgrounds.html">theory-playgrounds.html</a> · '
                  'Checks: <a href="theory/verify_theory.py">verify_theory.py</a> · '
                  'Gates: <a href="theory/GATES.md">GATES.md</a>.'),
    "meta_html": ["SPML 40816 · Fall 2026",
                  'Handout: <a href="SPML-HW2-Theoretical.pdf">SPML-HW2-Theoretical.pdf</a>',
                  "Certified robustness · adversarial training · ZOO · NES"],
    "viz_css": "theory/theory-viz.css",
    "viz_js": "theory/theory-viz.js",
}


def main() -> None:
    problems = apply_overlays([json.loads(json.dumps(p)) for p in PROBLEMS])
    CONTENT.write_text(json.dumps(problems, ensure_ascii=False, indent=1), encoding="utf-8")
    (THEORY / "solutions-walkthrough.md").write_text(render_markdown(CFG, problems), encoding="utf-8")
    (THEORY / "student-walkthrough-preamble.tex").write_text(PREAMBLE, encoding="utf-8")
    (THEORY / "hw2-theory-qa.tex").write_text(render_tex(CFG, problems), encoding="utf-8")
    (ROOT / "theory-solutions.html").write_text(render_html(CFG, problems), encoding="utf-8")
    print("parts:", sum(len(p["parts"]) for p in problems))
    print("with notation/watch/in_words/further:",
          sum(1 for p in problems for part in p["parts"]
              if part.get("notation") and part.get("watch") and part.get("in_words") and part.get("further")))
    print("with mermaid/viz/playground:",
          sum(1 for p in problems for part in p["parts"]
              if part.get("mermaid") and part.get("viz") and part.get("playground")))


if __name__ == "__main__":
    main()
