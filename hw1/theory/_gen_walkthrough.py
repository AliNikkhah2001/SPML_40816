#!/usr/bin/env python3
"""Emit MD + TeX + HTML walkthrough from walkthrough_content.json.

Run:  python3 _gen_walkthrough.py   (then latexmk -pdf hw1-theory-qa.tex)
Math in the HTML is typeset at build time (inline SVG, no JavaScript needed): run `npm install` once in this
folder (mathjax-full, see package.json); without node the page falls back to runtime MathJax.
"""
from __future__ import annotations

import json
from pathlib import Path

from walkgen_common import PREAMBLE, render_html, render_markdown, render_tex

THEORY = Path(__file__).resolve().parent
ROOT = THEORY.parent
CONTENT = THEORY / "walkthrough_content.json"

CFG = {
    "md_title": "SPML 40816 — Homework 1 theoretical solutions",
    "intro_md": "Solutions for Problems 1–5. Each part states what is asked, works a small example, derives the result step by step with the reason for each step, checks a corner case, and ends with the conclusion. Handout: `SPML-HW1-Theoretical.pdf` (due 6 Azar).",
    "intro_tex": "Solutions for Problems 1--5. Each part states what is asked, works a small example, derives the result step by step with the reason for each step, checks a corner case, and ends with the conclusion.",
    "tex_title": r"Homework 1 -- Theoretical solutions\\[0.35em]\large SPML 40816 -- Security and Privacy in Machine Learning",
    "tex_author": "Problems 1--5",
    "tex_date": "Fall 2026 -- due 6 Azar",
    "tex_extra": [],
    "html_title": "Homework 1 — Theoretical solutions · SPML 40816",
    "css": "../assets/student-theory.css",
    "mathjax_local": "../assets/vendor/mathjax/es5/tex-chtml.js",
    "nav": [("../index.html", "Course", False), ("../homeworks/index.html", "Homeworks", False),
            ("./index.html", "Homework 1", False), ("./theory-solutions.html", "Theory solutions", True)],
    "crumb": "Homework 1 · theoretical solutions · due 6 Azar",
    "h1": "Homework 1 — Theoretical solutions",
    "lede_html": ('Solutions for Problems 1–5. Each part states what is asked, works a small example, '
                  'derives the result step by step with the reason for each step, checks a corner case, and ends with the conclusion. '
                  'PDF: <a href="theory/hw1-theory-qa.pdf">hw1-theory-qa.pdf</a> · '
                  'LaTeX: <a href="theory/hw1-theory-qa.tex">hw1-theory-qa.tex</a> · '
                  'Markdown: <a href="theory/solutions-walkthrough.md">solutions-walkthrough.md</a>.'),
    "meta_html": ["SPML 40816 · Fall 2026",
                  'Handout: <a href="SPML-HW1-Theoretical.pdf">SPML-HW1-Theoretical.pdf</a>'],
}


def main() -> None:
    problems = json.loads(CONTENT.read_text(encoding="utf-8"))
    (THEORY / "solutions-walkthrough.md").write_text(render_markdown(CFG, problems), encoding="utf-8")
    (THEORY / "student-walkthrough-preamble.tex").write_text(PREAMBLE, encoding="utf-8")
    (THEORY / "hw1-theory-qa.tex").write_text(render_tex(CFG, problems), encoding="utf-8")
    (ROOT / "theory-solutions.html").write_text(render_html(CFG, problems), encoding="utf-8")
    print("parts:", sum(len(p["parts"]) for p in problems))


if __name__ == "__main__":
    main()
