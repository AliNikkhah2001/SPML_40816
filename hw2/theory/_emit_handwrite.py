#!/usr/bin/env python3
"""Emit handwriting-oriented condensed SPML HW2 theory solutions (HTML + LaTeX/PDF).

Keeps the full mathematical answer for every part (derivation steps + boxed
conclusion) but drops study-only material: orientation, notation/watch/in-words/
visual hints, warm-up examples, italic why-asides, and corner-case commentary.

Run:  python3 _emit_handwrite.py
      tectonic hw2-theory-handwrite.tex   (or: pdflatex -interaction=nonstopmode hw2-theory-handwrite.tex)
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from handwrite_data import OVERRIDES
from walkgen_common import html_text, mathjax_head, prerender_math, tex_text

THEORY = Path(__file__).resolve().parent
ROOT = THEORY.parent
CONTENT = THEORY / "walkthrough_content.json"

OUT_TEX = THEORY / "hw2-theory-handwrite.tex"
OUT_PDF_NAME = "hw2-theory-handwrite.pdf"
OUT_HTML = ROOT / "theory-solutions-handwrite.html"
OUT_MD = THEORY / "solutions-handwrite.md"
OUT_PRE = THEORY / "student-handwrite-preamble.tex"

CSS = "../assets/student-theory.css"
MATHJAX_LOCAL = "../assets/vendor/mathjax/es5/tex-chtml.js"

COURSE = "SPML 40816 · Security and Privacy in Machine Learning"
HW = "Homework 2"
TERM = "Fall 2026 · due 20 Azar (11 Dec)"

INTRO = (
    "Handwriting sheet for Homework 2 theory (the handout says: write your solutions by hand, "
    "show how you got your answers, state your assumptions). Every part is Q / Write (numbered steps, "
    "each with its reason, every proof it needs) / Answer. Study-only material (orientation, warm-ups, "
    "corner-case essays) is left to the detailed walkthrough."
)

_PLAIN = re.compile(r"\s*Plain language:[^.]*\.(?:\s*|$)")


def _clean_step(text: str) -> str:
    t = _PLAIN.sub(" ", text)
    return re.sub(r"\s+", " ", t).strip()


def _part_payload(part: dict) -> dict:
    ov = OVERRIDES.get(part["n"], {})
    steps = ov.get("steps")
    if steps is None:
        raise SystemExit(f"missing handwrite override for part {part['n']}")
    return {
        "n": part["n"],
        "label": part.get("label", part["n"]),
        "q": part["q"],
        "steps": steps,
        "final": ov.get("final", part["final"]),
        "note": ov.get("note"),
    }


PREAMBLE = r"""% Compact preamble for the handwriting sheet (not the study walkthrough).
\usepackage[margin=1.55cm]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb,amsthm,bm}
\usepackage{microtype}
\usepackage{enumitem}
\usepackage{xcolor}
\usepackage{hyperref}
\hypersetup{colorlinks=true,linkcolor=black,urlcolor=blue!50!black}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.35em}
\setlist[enumerate]{leftmargin=1.35em,itemsep=0.25em,topsep=0.2em,parsep=0pt}
\newcommand{\finalans}[1]{\par\smallskip\noindent\fbox{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule}{\textbf{Answer.}\enspace #1}}\par\smallskip}
\providecommand{\R}{\mathbb{R}}
\providecommand{\E}{\mathbb{E}}
\providecommand{\Prb}{\mathbb{P}}
\providecommand{\Ind}{\mathbf{1}}
\providecommand{\eps}{\varepsilon}
\providecommand{\Var}{\mathrm{Var}}
\providecommand{\KL}{\mathrm{KL}}
\providecommand{\N}{\mathcal{N}}
\providecommand{\norm}[1]{\lVert #1\rVert}
\providecommand{\diag}{\operatorname{diag}}
\providecommand{\tr}{\operatorname{tr}}
\allowdisplaybreaks
\emergencystretch=2em
"""


def emit_md(problems: list) -> str:
    lines = [
        f"# {COURSE} — {HW} · handwriting sheet",
        "",
        f"*{TERM}*",
        "",
        INTRO,
        "",
    ]
    for prob in problems:
        pts = f" ({prob['points']} points)" if prob.get("points") else ""
        lines += [f"## {prob['title']}{pts}", "", prob.get("prompt", ""), ""]
        for part in prob["parts"]:
            p = _part_payload(part)
            lines += [
                f"### {p['label']}",
                "",
                f"**Question.** {p['q']}",
                "",
                "**Write.**",
                "",
            ]
            for i, step in enumerate(p["steps"], 1):
                lines += [f"{i}. {step}", ""]
            if p.get("note"):
                lines += [f"*Note.* {p['note']}", ""]
            lines += [f"**Answer.** {p['final']}", ""]
    return "\n".join(lines)


def emit_tex(problems: list) -> str:
    out = [
        r"\documentclass[10pt,a4paper]{article}",
        r"\input{student-handwrite-preamble}",
        rf"\title{{{HW} -- handwriting sheet\\[0.25em]\large {tex_text(COURSE)}}}",
        r"\author{Full answers, condensed for copying onto paper}",
        rf"\date{{{tex_text(TERM)}}}",
        r"\begin{document}",
        r"\maketitle",
        r"\noindent " + tex_text(INTRO),
        "",
        r"{\small Detailed walkthrough (study version): "
        r"\texttt{theory-solutions.html} / \texttt{hw2-theory-qa.pdf}.}",
        "",
    ]
    for prob in problems:
        pts = f" ({prob['points']} points)" if prob.get("points") else ""
        sec = tex_text(prob["title"]) + pts
        out.append(rf"\section*{{{sec}}}\addcontentsline{{toc}}{{section}}{{{sec}}}")
        if prob.get("prompt"):
            out += [r"{\small " + tex_text(prob["prompt"]) + "}", ""]
        for part in prob["parts"]:
            p = _part_payload(part)
            out.append(rf"\subsection*{{{tex_text(p['label'])}}}")
            out.append(r"\noindent\textbf{Q.}\enspace " + tex_text(p["q"]))
            out.append(r"\begin{enumerate}")
            for step in p["steps"]:
                out.append(r"\item " + tex_text(step))
            out.append(r"\end{enumerate}")
            if p.get("note"):
                out.append(r"{\small\textit{Note.}\enspace " + tex_text(p["note"]) + "}")
            out.append(r"\finalans{" + tex_text(p["final"]) + "}")
            out.append("")
    out += [r"\end{document}", ""]
    return "\n".join(out)


def emit_html(problems: list) -> str:
    toc, body = [], []
    for prob in problems:
        short = prob["title"].split(". ", 1)[-1]
        toc.append(f'<li><a href="#{prob["id"]}">{html_text(short)}</a></li>')
        body.append(f'<section id="{prob["id"]}">')
        pts = (
            f' <span class="pts">({prob["points"]} points)</span>'
            if prob.get("points") else ""
        )
        body.append(f'<h2>{html_text(prob["title"])}{pts}</h2>')
        if prob.get("prompt"):
            body.append(f'<p class="setup">{html_text(prob["prompt"])}</p>')
        for part in prob["parts"]:
            p = _part_payload(part)
            pid = f'hw-{p["n"].replace(".", "-")}'
            body.append(f'<article class="part" id="{pid}">')
            body.append(
                f'<h3><span class="pid">{html_text(p["n"])}</span> '
                f'{html_text(p["label"])}</h3>'
            )
            body.append(f'<p class="q"><strong>Q.</strong> {html_text(p["q"])}</p>')
            body.append('<ol class="write">')
            for step in p["steps"]:
                body.append(f"<li>{html_text(step)}</li>")
            body.append("</ol>")
            if p.get("note"):
                body.append(f'<p class="note"><em>Note.</em> {html_text(p["note"])}</p>')
            body.append(
                f'<div class="answer"><strong>Answer.</strong> {html_text(p["final"])}</div>'
            )
            body.append("</article>")
        body.append("</section>")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(HW)} — Handwriting sheet · {html.escape(COURSE)}</title>
<link rel="stylesheet" href="{CSS}">
{mathjax_head(MATHJAX_LOCAL)}
<style>
  body.theory-hw .wrap {{ max-width: 52rem; }}
  .banner {{
    margin: .6rem 0 1rem; padding: .65rem .85rem;
    background: #f7f4ee; border: 1px solid #d2c7b0; border-radius: 5px;
    font-size: .95rem;
  }}
  .pts {{ color: var(--muted,#666); font-weight: 400; font-size: .75em; }}
  .setup {{ color: var(--muted,#555); font-size: .92rem; }}
  article.part {{
    margin: .9rem 0 1.15rem; padding-bottom: .85rem;
    border-bottom: 1px dashed var(--line,#ccc);
  }}
  article.part h3 {{ margin: 0 0 .35rem; font-size: 1.05rem; }}
  .pid {{ color: #6a5430; margin-right: .25rem; }}
  .q {{ margin: .25rem 0 .45rem; }}
  ol.write {{ margin: .25rem 0 .5rem 1.2rem; padding: 0; }}
  ol.write > li {{ margin: .35rem 0; }}
  .note {{ font-size: .92rem; color: #5a4a32; }}
  .answer {{
    margin: .55rem 0 0; padding: .55rem .75rem;
    background: #eef6ee; border: 1px solid #b7d0b7; border-radius: 4px;
  }}
  @media print {{
    nav.site, .banner a {{ display: none !important; }}
    article.part {{ break-inside: avoid; }}
    body {{ font-size: 10.5pt; }}
  }}
</style>
</head>
<body class="theory-hw">
<div class="wrap">
  <nav class="site" aria-label="Site">
    <a href="../index.html">Course</a>
    <a href="../homeworks/index.html">Homeworks</a>
    <a href="./index.html">Homework 2</a>
    <a href="./theory-solutions.html">Detailed walkthrough</a>
    <a href="./theory-solutions-handwrite.html" aria-current="page">Handwriting sheet</a>
    <a href="./theory/{OUT_PDF_NAME}">Handwrite PDF</a>
  </nav>
  <p class="crumb">{html.escape(COURSE)} · {html.escape(HW)} · handwriting · {html.escape(TERM)}</p>
  <h1>Homework 2 — Handwriting sheet</h1>
  <div class="banner">{html_text(INTRO)}
    PDF: <a href="./theory/{OUT_PDF_NAME}">{OUT_PDF_NAME}</a> ·
    LaTeX: <a href="./theory/hw2-theory-handwrite.tex">hw2-theory-handwrite.tex</a> ·
    Detailed: <a href="./theory-solutions.html">theory-solutions.html</a>.
  </div>
  <div class="meta-bar">
    <span>{html.escape(TERM)}</span>
    <span>15 sub-parts · full answers · no study boxes</span>
    <span>Handout: <a href="./SPML-HW2-Theoretical.pdf">SPML-HW2-Theoretical.pdf</a></span>
  </div>
  <nav aria-label="Contents">
    <h2>Contents</h2>
    <ol>{''.join(toc)}</ol>
  </nav>
  {''.join(body)}
</div>
</body>
</html>
"""


def main() -> None:
    problems = json.loads(CONTENT.read_text(encoding="utf-8"))
    OUT_PRE.write_text(PREAMBLE, encoding="utf-8")
    OUT_MD.write_text(emit_md(problems), encoding="utf-8")
    OUT_TEX.write_text(emit_tex(problems), encoding="utf-8")
    OUT_HTML.write_text(prerender_math(emit_html(problems)), encoding="utf-8")
    n = sum(len(p["parts"]) for p in problems)
    print(f"Wrote {OUT_MD}")
    print(f"Wrote {OUT_PRE}")
    print(f"Wrote {OUT_TEX}")
    print(f"Wrote {OUT_HTML}")
    print(f"parts: {n}; overrides: {len(OVERRIDES)}")


if __name__ == "__main__":
    main()
