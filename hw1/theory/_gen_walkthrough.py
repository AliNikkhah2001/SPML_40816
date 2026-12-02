#!/usr/bin/env python3
"""Emit MD + TeX + HTML walkthrough from walkthrough_content.json."""
from __future__ import annotations

import json
from pathlib import Path

THEORY = Path(__file__).resolve().parent
ROOT = THEORY.parent
CONTENT = THEORY / "walkthrough_content.json"
ASSETS_CSS = "../assets/student-theory.css"


def write_markdown(problems: list, path: Path) -> None:
    lines: list[str] = [
        "# SPML 40816 — Homework 1 theoretical walkthrough",
        "",
        "Student-style solutions for Problems 1–5. Each part walks through *what is being asked*, a warm-up, a slow derivation with justifications, a corner case, and a final wrap-up.",
        "",
        "Handout: `SPML-HW1-Theoretical.pdf` · due 6 Azar.",
        "",
    ]
    for prob in problems:
        lines.append(f"## {prob['title']} ({prob['points']} points)")
        lines.append("")
        lines.append(prob["prompt"])
        lines.append("")
        for part in prob["parts"]:
            lines.append(f"### Part ({part['n']})")
            lines.append("")
            lines.append(f"**Question.** {part['q']}")
            lines.append("")
            lines.append(f"*What is this asking?* {part['think']}")
            lines.append("")
            lines.append(f"**Warm-up / simple case.** {part['example']}")
            lines.append("")
            lines.append("**Slow derivation.**")
            lines.append("")
            for i, step in enumerate(part["steps"], 1):
                lines.append(f"{i}. **{step['title']}.** {step['body']}")
                lines.append("")
                lines.append(f"   *{step['why']}*")
                lines.append("")
            lines.append(f"**Corner case.** {part['corner']}")
            lines.append("")
            lines.append(f"**Putting it together.** {part['final']}")
            lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def texify(s: str) -> str:
    """ASCII-friendly punctuation for pdfTeX / tectonic default fonts."""
    repl = {
        "—": "---",
        "–": "--",
        "’": "'",
        "‘": "'",
        "“": "``",
        "”": "''",
        "⇒": r"$\Rightarrow$",
        "→": r"$\to$",
        "↔": r"$\leftrightarrow$",
        "≠": r"$\neq$",
        "·": r"$\cdot$",
        "×": r"$\times$",
        "≈": r"$\approx$",
        "…": "...",
        "≥": r"$\ge$",
        "≤": r"$\le$",
        "⊂": r"$\subset$",
        "∞": r"$\infty$",
        "ℓ": r"$\ell$",
    }
    for a, b in repl.items():
        s = s.replace(a, b)
    import re

    # Convert $$...$$ to \[...\] (safer mid-paragraph for pdfTeX)
    s = re.sub(r"\$\$(.+?)\$\$", r"\\[\1\\]", s, flags=re.DOTALL)
    return s


def write_tex(problems: list, path: Path) -> None:
    lines: list[str] = [
        r"\documentclass[11pt,a4paper]{article}",
        r"\input{../../../_shared/latex/student-walkthrough-preamble.tex}",
        r"\usepackage{amsmath,amssymb,mathtools,bm}",
        r"\newcommand{\R}{\mathbb{R}}",
        r"\newcommand{\E}{\mathbb{E}}",
        r"\newcommand{\eps}{\varepsilon}",
        r"\newcommand{\norm}[1]{\lVert #1\rVert}",
        r"\title{Homework 1 -- Theoretical walkthrough\\[0.35em]\large SPML 40816 -- Security and Privacy in Machine Learning}",
        r"\author{Master's-student style solutions (Problems 1--5)}",
        r"\date{Fall 2026 -- due 6 Azar}",
        r"\begin{document}",
        r"\maketitle",
        r"\noindent\textit{Style:} for every part --- what is asked, a warm-up, a slow derivation with italic justifications, a corner case, then a wrap-up. Math matches the audited short solutions; the voice is expanded.",
        "",
    ]
    for prob in problems:
        lines.append(rf"\section{{{texify(prob['title'])} ({prob['points']})}}")
        lines.append(r"\begin{hwqbox}")
        lines.append(texify(prob["prompt"]))
        lines.append(r"\end{hwqbox}")
        for part in prob["parts"]:
            lines.append(rf"\subsection{{Part ({part['n']})}}")
            lines.append(r"\begin{hwqbox}[title={Question}]")
            lines.append(texify(part["q"]))
            lines.append(r"\end{hwqbox}")
            lines.append(r"\begin{hwsolbox}")
            lines.append(r"\begin{thinkbox}")
            lines.append(texify(part["think"]))
            lines.append(r"\end{thinkbox}")
            lines.append(r"\begin{exbox}")
            lines.append(texify(part["example"]))
            lines.append(r"\end{exbox}")
            for i, step in enumerate(part["steps"], 1):
                lines.append(rf"\stephead{{{i} {texify(step['title'])}}}")
                lines.append(texify(step["body"]))
                # Use a group paragraph instead of fragile \why{...$...$}
                lines.append(r"\par\noindent\textit{\textcolor{intuit}{" + texify(step["why"]) + r"}}\par")
            lines.append(r"\begin{cornerbox}")
            lines.append(texify(part["corner"]))
            lines.append(r"\end{cornerbox}")
            lines.append(r"\par\medskip\noindent\textbf{Putting it together:}\enspace " + texify(part["final"]) + r"\par")
            lines.append(r"\end{hwsolbox}")
        lines.append("")
    lines.append(r"\end{document}")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_html(problems: list, path: Path) -> None:
    out: list[str] = []
    out.append(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Homework 1 — Theory walkthrough · SPML 40816</title>
<link rel="stylesheet" href="{ASSETS_CSS}">
<script>
window.MathJax = {{
  tex: {{
    inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
    displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']],
    processEscapes: true
  }},
  options: {{ skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }}
}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>
</head>
<body class="theory-hw">
<div class="wrap">
<nav class="site" aria-label="Site">
  <a href="../">Course</a>
  <a href="../homeworks/">Homeworks</a>
  <a href="./">Homework 1</a>
  <a href="./theory-solutions.html" aria-current="page">Theory walkthrough</a>
</nav>
<p class="crumb">Homework 1 · detailed theoretical walkthrough · due 6 Azar</p>
<h1>Homework 1 — Theoretical walkthrough</h1>
<p class="lede">
Master's-student style solutions for Problems 1–5. Every part has a ``what is this asking?'' note, a warm-up, a slow derivation with italic justifications, a corner case, and a wrap-up.
PDF/TeX: <a href="theory/hw1-theory-qa.pdf"><code>theory/hw1-theory-qa.pdf</code></a>,
<a href="theory/hw1-theory-qa.tex"><code>theory/hw1-theory-qa.tex</code></a>,
<a href="theory/solutions-walkthrough.md"><code>theory/solutions-walkthrough.md</code></a>.
</p>
<div class="meta-bar">
  <span>SPML 40816 · Fall 2026</span>
  <span>Handout: <a href="SPML-HW1-Theoretical.pdf">SPML-HW1-Theoretical.pdf</a></span>
</div>
<nav aria-label="Contents">
<h2>Contents</h2>
<ol>
""")
    for prob in problems:
        short = prob["title"].split(". ", 1)[1]
        out.append(f'  <li><a href="#{prob["id"]}">{short}</a></li>\n')
    out.append("</ol>\n</nav>\n")

    for prob in problems:
        out.append(f'<section id="{prob["id"]}">\n')
        out.append(
            f'<h2>{prob["title"]} '
            f'<span style="color:var(--muted);font-size:0.7em">({prob["points"]} points)</span></h2>\n'
        )
        out.append('<details class="qa" open>\n')
        out.append(
            '<summary><span class="kind">Question</span>'
            '<span class="summary-title">Problem statement</span></summary>\n'
        )
        out.append(f'<div class="qa-body"><p>{prob["prompt"]}</p></div>\n</details>\n')
        for part in prob["parts"]:
            out.append('<details class="qa a">\n')
            out.append(
                f'<summary><span class="kind">Answer</span>'
                f'<span class="summary-title">Part ({part["n"]}) — walkthrough</span></summary>\n'
            )
            out.append('<div class="qa-body">\n')
            out.append(f'<p><strong>Question.</strong> {part["q"]}</p>\n')
            out.append(f'<div class="think">{part["think"]}</div>\n')
            out.append(f'<div class="example">{part["example"]}</div>\n')
            for i, step in enumerate(part["steps"], 1):
                out.append('<div class="step">\n')
                out.append(f'<span class="step-title">{i}. {step["title"]}</span>\n')
                out.append(f'<div class="indent">{step["body"]}</div>\n')
                out.append(f'<span class="why">{step["why"]}</span>\n')
                out.append("</div>\n")
            out.append(f'<div class="corner">{part["corner"]}</div>\n')
            out.append(f'<div class="final">{part["final"]}</div>\n')
            out.append("</div>\n</details>\n")
        out.append("</section>\n")

    out.append(
        '<p class="lede" style="margin-top:2rem">End of Homework 1 theoretical walkthrough.</p>\n'
        "</div>\n</body>\n</html>\n"
    )
    path.write_text("".join(out), encoding="utf-8")


def main() -> None:
    problems = json.loads(CONTENT.read_text(encoding="utf-8"))
    md_path = THEORY / "solutions-walkthrough.md"
    tex_path = THEORY / "hw1-theory-qa.tex"
    html_path = ROOT / "theory-solutions.html"
    write_markdown(problems, md_path)
    write_tex(problems, tex_path)
    write_html(problems, html_path)
    print(f"Wrote {md_path}")
    print(f"Wrote {tex_path}")
    print(f"Wrote {html_path}")
    print(f"Parts: {sum(len(p['parts']) for p in problems)}")


if __name__ == "__main__":
    main()
