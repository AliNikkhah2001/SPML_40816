"""Shared helpers for the theory walkthrough generators.

* prose cleanup outside math (TeX quotes/dashes -> typographic characters),
* HTML escaping of every text field (so `<` inside $...$ is not eaten by the
  HTML parser; MathJax reads the decoded DOM text),
* build-time typesetting of every formula to inline SVG (`prerender_math`, needs node and
  `npm install` in this folder), so the HTML shows its math with JavaScript disabled,
* a runtime MathJax loader (vendored copy, then three CDNs) that is only used when node is
  not available at build time,
* a self-contained LaTeX preamble written next to each .tex file.
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

MATH_RE = re.compile(
    r"(\$\$.+?\$\$|\\\[.+?\\\]|\\\(.+?\\\)|(?<!\\)\$.+?(?<!\\)\$)", re.DOTALL
)

_PROSE = [
    ("``", "\u201c"),
    ("''", "\u201d"),
    ("---", "\u2014"),
    ("--", "\u2013"),
    ("\\H{o}", "\u0151"),
    ("\\'e", "\u00e9"),
    ("\\'a", "\u00e1"),
    ("\\\"o", "\u00f6"),
    ("i.i.d.\\ ", "i.i.d. "),
    ("e.g.\\ ", "e.g. "),
    ("i.e.\\ ", "i.e. "),
    ("Dr.\\ ", "Dr. "),
    ("\\ ", " "),
    ("~", "\u00a0"),
]


def split_math(s: str):
    """Yield (is_math, segment) pairs."""
    pos = 0
    for m in MATH_RE.finditer(s):
        if m.start() > pos:
            yield False, s[pos:m.start()]
        yield True, m.group(0)
        pos = m.end()
    if pos < len(s):
        yield False, s[pos:]


def prose_clean(s: str) -> str:
    out = []
    for is_math, seg in split_math(s):
        if not is_math:
            for a, b in _PROSE:
                seg = seg.replace(a, b)
        out.append(seg)
    return "".join(out)


_EM = re.compile(r"(?<![\w*])\*(?![\s*])(.+?)(?<![\s*])\*(?![\w*])", re.DOTALL)
_CODE = re.compile(r"`([^`\n]+)`")
_BF = re.compile(r"\*\*(.+?)\*\*", re.DOTALL)


def _protect_math(s: str):
    """Replace every math segment by a placeholder; return (text, list_of_math)."""
    maths, out = [], []
    for is_math, seg in split_math(s):
        if is_math:
            out.append("\x00%d\x00" % len(maths))
            maths.append(seg)
        else:
            out.append(seg)
    return "".join(out), maths


def _restore_math(s: str, maths, fn) -> str:
    return re.sub("\x00(\\d+)\x00", lambda m: fn(maths[int(m.group(1))]), s)


def html_text(s: str) -> str:
    """Prose cleanup + inline markup (**bold**, *italic*) + HTML escaping (math kept verbatim, escaped)."""
    t, maths = _protect_math(s)
    t = html.escape(prose_clean(t), quote=False)
    t = _BF.sub(r"<strong>\1</strong>", t)
    t = _EM.sub(r"<em>\1</em>", t)
    t = _CODE.sub(r"<code>\1</code>", t)
    return _restore_math(t, maths, lambda m: html.escape(m, quote=False))


_TEX_UNI = {
    "\u2014": "---", "\u2013": "--", "\u2019": "'", "\u2018": "`",
    "\u201c": "``", "\u201d": "''", "\u2026": "\\ldots{}", "\u00a0": "~",
    "\u0151": "\\H{o}", "\u00e9": "\\'e", "\u00e1": "\\'a", "\u00f6": "\\\"o",
}
_TEX_UNI_MATH = {
    "\u21d2": r"\Rightarrow", "\u2192": r"\to", "\u2194": r"\leftrightarrow",
    "\u2260": r"\neq", "\u00b7": r"\cdot", "\u00d7": r"\times",
    "\u2248": r"\approx", "\u2265": r"\ge", "\u2264": r"\le",
    "\u2282": r"\subset", "\u221e": r"\infty", "\u2113": r"\ell",
    "\u2212": "-", "\u221a": r"\sqrt{}", "\u2208": r"\in", "\u2713": r"\checkmark",
}


def _tex_lists(t: str) -> str:
    """Lines '* item' (a run of them) -> itemize environment."""
    out, run = [], []
    def flush():
        if run:
            out.append("\\begin{itemize}\\setlength\\itemsep{2pt}")
            out.extend("\\item " + r for r in run)
            out.append("\\end{itemize}")
            run.clear()
    for line in t.split("\n"):
        if line.startswith("* "):
            run.append(line[2:])
        else:
            flush(); out.append(line)
    flush()
    return "\n".join(out)


def tex_text(s: str) -> str:
    t, maths = _protect_math(s)
    t = _tex_lists(t)
    for a, b in _TEX_UNI.items():
        t = t.replace(a, b)
    for a, b in _TEX_UNI_MATH.items():
        t = t.replace(a, "$" + b + "$")
    t = t.replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")
    t = _BF.sub(r"\\textbf{\1}", t)
    t = _EM.sub(r"\\emph{\1}", t)
    t = _CODE.sub(lambda m: "\\texttt{" + m.group(1).replace("_", "\\_") + "}", t)

    def fix(seg: str) -> str:
        for a, b in _TEX_UNI_MATH.items():
            seg = seg.replace(a, b + " " if b.startswith("\\") else b)
        if seg.startswith("$$"):
            seg = "\\[" + seg[2:-2] + "\\]"
        return seg
    return _restore_math(t, maths, fix)


MATHJAX_MACROS = {
    "R": r"\mathbb{R}", "E": r"\mathbb{E}", "Prb": r"\mathbb{P}",
    "eps": r"\varepsilon", "KL": r"\mathrm{KL}", "N": r"\mathcal{N}",
    "Var": r"\mathrm{Var}", "Ind": r"\mathbf{1}", "tr": r"\operatorname{tr}",
    "diag": r"\operatorname{diag}",
}


def all_macros() -> dict:
    m = dict(MATHJAX_MACROS)
    m["norm"] = ["\\lVert #1\\rVert", 1]
    return m


def prerender_math(page: str, strict: bool = True) -> str:
    """Typeset every formula in `page` to inline SVG with prerender_math.js (node + mathjax-full).

    The result needs no JavaScript to show its math.  If node or mathjax-full is missing, the page is
    returned unchanged (it then relies on the runtime MathJax loader) and a warning is printed.
    A formula that fails to typeset raises RuntimeError when `strict` is true.
    """
    here = Path(__file__).resolve().parent
    node = shutil.which("node")
    script = here / "prerender_math.js"
    if node is None or not script.exists():
        print("WARNING: node not found; math left for runtime MathJax", file=sys.stderr)
        return page
    env = dict(os.environ)
    env["MJ_MACROS"] = json.dumps(all_macros())
    env["MJ_NODE_PATH"] = os.pathsep.join(
        [str(here / "node_modules"), str(here.parent / "node_modules"), env.get("MJ_NODE_PATH", "")])
    r = subprocess.run([node, str(script)], input=page.encode("utf-8"), capture_output=True, env=env)
    err = r.stderr.decode("utf-8", "replace")
    if r.returncode == 0:
        sys.stderr.write(err)
        return r.stdout.decode("utf-8")
    if "cannot load mathjax-full" in err:
        print("WARNING: mathjax-full not installed (npm install in %s); math left for runtime MathJax" % here,
              file=sys.stderr)
        return page
    if strict:
        raise RuntimeError("math pre-rendering failed:\n" + err)
    return page


def mathjax_head(local_src: str) -> str:
    """MathJax 3 config + loader with fallbacks (local copy, jsdelivr, unpkg, cdnjs)."""
    import json

    macros = json.dumps(all_macros())
    srcs = json.dumps([
        local_src,
        "https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js",
        "https://unpkg.com/mathjax@3.2.2/es5/tex-chtml.js",
        "https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-chtml.js",
    ])
    return f"""<!--MJ-RUNTIME--><script>
window.MathJax = {{
  tex: {{
    inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
    displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']],
    processEscapes: true,
    macros: {macros}
  }},
  options: {{ skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }}
}};
(function () {{
  var srcs = {srcs};
  var i = 0;
  function load() {{
    if (i >= srcs.length) return;
    var s = document.createElement('script');
    s.src = srcs[i++];
    s.async = true;
    s.onerror = function () {{ s.remove(); load(); }};
    document.head.appendChild(s);
  }}
  load();
}})();
</script><!--/MJ-RUNTIME-->"""


PREAMBLE = r"""% Self-contained preamble for the theory walkthrough PDFs.
\usepackage[margin=2.3cm]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb,amsthm,bm}
\usepackage{microtype}
\usepackage{xcolor}
\usepackage{graphicx}
\usepackage{enumitem}
\usepackage[most]{tcolorbox}
\usepackage{hyperref}
\hypersetup{colorlinks=true,linkcolor=black,urlcolor=blue!50!black}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.5em}
\definecolor{qcol}{HTML}{8A5A12}
\definecolor{qsoft}{HTML}{FBF3E4}
\definecolor{scol}{HTML}{3E4A59}
\definecolor{ssoft}{HTML}{FFFFFF}
\definecolor{intuit}{HTML}{1D6A5A}
\definecolor{thinksoft}{HTML}{E7F0F7}
\definecolor{thinkcol}{HTML}{1F4E79}
\definecolor{exsoft}{HTML}{E5F4EF}
\definecolor{cornersoft}{HTML}{F6EBE7}
\definecolor{cornercol}{HTML}{8D3B2E}
\newtcolorbox{hwqbox}[1][]{breakable,enhanced,colback=qsoft,colframe=qcol,
  coltitle=white,fonttitle=\bfseries,title={Question},arc=2pt,boxrule=0.6pt,
  left=6pt,right=6pt,top=4pt,bottom=4pt,#1}
\newtcolorbox{hwsolbox}[1][]{breakable,enhanced,colback=ssoft,colframe=scol,
  coltitle=white,fonttitle=\bfseries,title={Solution},arc=2pt,boxrule=0.6pt,
  left=6pt,right=6pt,top=4pt,bottom=4pt,#1}
\newtcolorbox{thinkbox}[1][]{breakable,enhanced,colback=thinksoft,colframe=thinkcol,
  boxrule=0.4pt,arc=1pt,left=5pt,right=5pt,top=3pt,bottom=3pt,
  fontupper=\small,title={What is being asked},fonttitle=\bfseries\small,coltitle=white,#1}
\newtcolorbox{exbox}[1][]{breakable,enhanced,colback=exsoft,colframe=intuit,
  boxrule=0.4pt,arc=1pt,left=5pt,right=5pt,top=3pt,bottom=3pt,
  fontupper=\small,title={Warm-up},fonttitle=\bfseries\small,coltitle=white,#1}
\definecolor{notesoft}{HTML}{F7F4EE}
\definecolor{notecol}{HTML}{6A5430}
\definecolor{wordsoft}{HTML}{EEF6F4}
\definecolor{wordcol}{HTML}{2F5E52}
\definecolor{watchsoft}{HTML}{FAF6F0}
\definecolor{watchcol}{HTML}{8A5A12}
\definecolor{vissoft}{HTML}{F0F3F8}
\definecolor{viscol}{HTML}{3E4A59}
\newtcolorbox{notationbox}[1][]{breakable,enhanced,colback=notesoft,colframe=notecol,
  boxrule=0.4pt,arc=1pt,left=5pt,right=5pt,top=3pt,bottom=3pt,
  fontupper=\small,title={Notation hint},fonttitle=\bfseries\small,coltitle=white,#1}
\newtcolorbox{watchbox}[1][]{breakable,enhanced,colback=watchsoft,colframe=watchcol,
  boxrule=0.5pt,arc=1pt,left=5pt,right=5pt,top=3pt,bottom=3pt,
  fontupper=\small\itshape,title={Watch the notation},fonttitle=\bfseries\small,coltitle=white,#1}
\newtcolorbox{inwordsbox}[1][]{breakable,enhanced,colback=wordsoft,colframe=wordcol,
  boxrule=0.4pt,arc=1pt,left=5pt,right=5pt,top=3pt,bottom=3pt,
  fontupper=\small,title={In words},fonttitle=\bfseries\small,coltitle=white,#1}
\newtcolorbox{visualbox}[1][]{breakable,enhanced,colback=vissoft,colframe=viscol,
  boxrule=0.4pt,arc=1pt,left=5pt,right=5pt,top=3pt,bottom=3pt,
  fontupper=\small,title={Picture / real-world},fonttitle=\bfseries\small,coltitle=white,#1}
\newtcolorbox{cornerbox}[1][]{breakable,enhanced,colback=cornersoft,colframe=cornercol,
  boxrule=0.4pt,arc=1pt,left=5pt,right=5pt,top=3pt,bottom=3pt,
  fontupper=\small,title={Corner case},fonttitle=\bfseries\small,coltitle=white,#1}
\definecolor{furthersoft}{HTML}{F3F1F8}
\definecolor{furthercol}{HTML}{4A4660}
\newtcolorbox{furtherbox}[1][]{breakable,enhanced,colback=furthersoft,colframe=furthercol,
  boxrule=0.4pt,arc=1pt,left=5pt,right=5pt,top=3pt,bottom=3pt,
  fontupper=\small,title={Further},fonttitle=\bfseries\small,coltitle=white,#1}
\newcommand{\stephead}[1]{\par\medskip\noindent\textbf{\textcolor{scol}{#1.}}\enspace}
\newcommand{\why}[1]{\par\noindent{\small\itshape\textcolor{intuit}{#1}}\par}
\newcommand{\finalans}[1]{\par\medskip\noindent\textbf{Putting it together:}\enspace #1\par}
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


# ---------------------------------------------------------------------------
# Renderer for the {id,title,points,prompt,parts:[{n,q,think,notation?,watch?,
# in_words?,visual?,example,steps,corner,final}]} schema (SPML HW1, DGM HW2).
# ---------------------------------------------------------------------------

def _paras_html(s: str) -> str:
    out = []
    for p in [p.strip() for p in re.split(r"\n\s*\n", s) if p.strip()]:
        lines = p.split("\n")
        if all(l.startswith("* ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{html_text(l[2:])}</li>" for l in lines) + "</ul>")
        else:
            out.append(f"<p>{html_text(p)}</p>")
    return "".join(out)


def _part_hint_blocks_md(part: dict) -> list:
    L = []
    if part.get("notation"):
        L += [f"**Notation hint.** {part['notation']}", ""]
    if part.get("watch"):
        L += [f"*Watch the notation.* {part['watch']}", ""]
    if part.get("in_words"):
        L += [f"**In words.** {part['in_words']}", ""]
    if part.get("visual"):
        L += [f"**Picture / real-world.** {part['visual']}", ""]
    return L


def _part_hint_blocks_tex(part: dict) -> list:
    L = []
    if part.get("notation"):
        L += [r"\begin{notationbox}", tex_text(part["notation"]), r"\end{notationbox}"]
    if part.get("watch"):
        L += [r"\begin{watchbox}", tex_text(part["watch"]), r"\end{watchbox}"]
    if part.get("in_words"):
        L += [r"\begin{inwordsbox}", tex_text(part["in_words"]), r"\end{inwordsbox}"]
    if part.get("visual"):
        L += [r"\begin{visualbox}", tex_text(part["visual"]), r"\end{visualbox}"]
    return L


def _mermaid_html(mermaid) -> str:
    """One or more Mermaid diagrams as <pre class=\"mermaid\"> blocks."""
    blocks = mermaid if isinstance(mermaid, (list, tuple)) else [mermaid]
    out = ['<div class="mermaid-host"><p class="mermaid-caption">Idea map (Mermaid).</p>\n']
    for code in blocks:
        out.append(f'<pre class="mermaid">{html.escape(code.strip(), quote=False)}</pre>\n')
    out.append("</div>\n")
    return "".join(out)


def _viz_html(viz_id: str) -> str:
    return (
        f'<div class="viz-host" data-viz="{html.escape(viz_id)}" '
        f'aria-label="Interactive diagram: {html.escape(viz_id)}"></div>\n'
    )


def _playground_html(code: str) -> str:
    return (
        '<div class="playground-block"><p class="pg-caption">'
        "Edit the toy numbers and run — same identities as the warm-up.</p>\n"
        f'<pre class="playground">{html.escape(code.rstrip(), quote=False)}</pre>\n'
        "</div>\n"
    )


def _part_interactive_html(part: dict) -> list:
    L = []
    if part.get("mermaid"):
        L.append(_mermaid_html(part["mermaid"]))
    if part.get("viz"):
        L.append(_viz_html(part["viz"]))
    if part.get("playground"):
        L.append(_playground_html(part["playground"]))
    return L


def _part_hint_blocks_html(part: dict) -> list:
    L = []
    if part.get("notation"):
        L.append(f'<div class="notation">{_paras_html(part["notation"])}</div>\n')
    if part.get("watch"):
        L.append(f'<div class="watch">{_paras_html(part["watch"])}</div>\n')
    if part.get("in_words"):
        L.append(f'<div class="inwords">{_paras_html(part["in_words"])}</div>\n')
    if part.get("visual"):
        L.append(f'<div class="visual">{_paras_html(part["visual"])}</div>\n')
    return L


def _part_hint_blocks_md_interactive(part: dict) -> list:
    L = []
    if part.get("mermaid"):
        codes = part["mermaid"] if isinstance(part["mermaid"], (list, tuple)) else [part["mermaid"]]
        for code in codes:
            L += ["```mermaid", code.strip(), "```", ""]
    if part.get("viz"):
        L += [f"*Interactive diagram (HTML):* `{part['viz']}`", ""]
    if part.get("playground"):
        L += ["**Playground.**", "", "```python", part["playground"].rstrip(), "```", ""]
    return L


def render_markdown(cfg: dict, problems: list) -> str:
    L = [f"# {cfg['md_title']}", "", cfg["intro_md"], ""]
    for prob in problems:
        pts = f" ({prob['points']} points)" if prob.get("points") else ""
        L += [f"## {prob['title']}{pts}", "", prob["prompt"], ""]
        for part in prob["parts"]:
            L += [f"### {part.get('label', 'Part (' + part['n'] + ')')}", "",
                  f"**Question.** {part['q']}", "",
                  f"*What is being asked.* {part['think']}", ""]
            L += _part_hint_blocks_md(part)
            L += _part_hint_blocks_md_interactive(part)
            L += [f"**Warm-up.** {part['example']}", "", "**Derivation.**", ""]
            for i, step in enumerate(part["steps"], 1):
                L += [f"{i}. **{step['title']}.** {step['body']}", ""]
                if step.get("why"):
                    L += [f"   *{step['why']}*", ""]
            L += [f"**Corner case.** {part['corner']}", "",
                  f"**Putting it together.** {part['final']}", ""]
            if part.get("further"):
                L += [f"**Further.** {part['further']}", ""]
    return "\n".join(L)


def render_tex(cfg: dict, problems: list) -> str:
    L = [r"\documentclass[11pt,a4paper]{article}",
         r"\input{student-walkthrough-preamble}"]
    L += cfg.get("tex_extra", [])
    L += [rf"\title{{{cfg['tex_title']}}}", rf"\author{{{cfg['tex_author']}}}",
          rf"\date{{{cfg['tex_date']}}}", r"\begin{document}", r"\maketitle",
          r"\noindent " + tex_text(cfg["intro_tex"]), "", r"\tableofcontents", ""]
    for prob in problems:
        pts = f" ({prob['points']} points)" if prob.get("points") else ""
        sec = tex_text(prob['title']) + pts
        L.append(rf"\section*{{{sec}}}\addcontentsline{{toc}}{{section}}{{{sec}}}")
        L += [r"\begin{hwqbox}[title={Problem statement}]", tex_text(prob["prompt"]), r"\end{hwqbox}"]
        fig = prob.get("figure")
        if fig and fig.get("pdf"):
            L += [r"\begin{center}", rf"\includegraphics[width={fig.get('texwidth', '0.45')}\linewidth]{{{fig['pdf']}}}\\",
                  r"{\small " + tex_text(fig["caption"]) + "}", r"\end{center}"]
        for part in prob["parts"]:
            label = part.get("label", "Part (" + part["n"] + ")")
            L.append(rf"\subsection*{{{tex_text(label)}}}\addcontentsline{{toc}}{{subsection}}{{{tex_text(label)}}}")
            L += [r"\begin{hwqbox}", tex_text(part["q"]), r"\end{hwqbox}"]
            L += [r"\begin{hwsolbox}", r"\begin{thinkbox}", tex_text(part["think"]), r"\end{thinkbox}"]
            L += _part_hint_blocks_tex(part)
            L += [r"\begin{exbox}", tex_text(part["example"]), r"\end{exbox}"]
            for i, step in enumerate(part["steps"], 1):
                L.append(rf"\stephead{{{i}. {tex_text(step['title'])}}}")
                L.append(tex_text(step["body"]))
                if step.get("why"):
                    L.append(r"\why{" + tex_text(step["why"]) + "}")
            L += [r"\begin{cornerbox}", tex_text(part["corner"]), r"\end{cornerbox}",
                  r"\finalans{" + tex_text(part["final"]) + "}"]
            if part.get("further"):
                L += [r"\begin{furtherbox}", tex_text(part["further"]), r"\end{furtherbox}"]
            L += [r"\end{hwsolbox}"]
        L.append("")
    L += [r"\end{document}", ""]
    return "\n".join(L)


def render_html(cfg: dict, problems: list) -> str:
    o = [f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(cfg['html_title'])}</title>
<link rel="stylesheet" href="{cfg['css']}">
<link rel="stylesheet" href="{cfg.get('viz_css', 'theory/theory-viz.css')}">
{mathjax_head(cfg['mathjax_local'])}
<style>
  .fold-toolbar {{ display:flex; gap:10px; flex-wrap:wrap; margin:.6rem 0 1rem; }}
  .fold-toolbar button {{ font:inherit; font-size:14px; padding:.35rem .7rem; border:1px solid var(--line,#ccc); background:var(--paper,#fff); border-radius:4px; cursor:pointer; }}
  figure.fig {{ margin:12px 0 18px; text-align:center; }}
  figure.fig figcaption {{ font-size:13px; color:var(--muted,#666); }}
  .step .indent p {{ margin:.35rem 0; }}
</style>
</head>
<body class="theory-hw">
<div class="wrap">
<nav class="site" aria-label="Site">
"""]
    for href, label, cur in cfg["nav"]:
        aria = ' aria-current="page"' if cur else ""
        o.append(f'  <a href="{href}"{aria}>{html.escape(label)}</a>\n')
    o.append("</nav>\n")
    o.append(f'<p class="crumb">{html_text(cfg["crumb"])}</p>\n<h1>{html_text(cfg["h1"])}</h1>\n')
    o.append(f'<p class="lede">{cfg["lede_html"]}</p>\n')
    o.append('<div class="meta-bar">' + "".join(f"<span>{m}</span>" for m in cfg["meta_html"]) + "</div>\n")
    o.append('<div class="fold-toolbar"><button type="button" id="expand-all">Expand all</button>'
             '<button type="button" id="collapse-all">Collapse all</button></div>\n')
    o.append('<nav aria-label="Contents">\n<h2>Contents</h2>\n<ol>\n')
    for prob in problems:
        short = prob["title"].split(". ", 1)[-1]
        o.append(f'  <li><a href="#{prob["id"]}">{html_text(short)}</a></li>\n')
    o.append("</ol>\n</nav>\n")
    for prob in problems:
        o.append(f'<section id="{prob["id"]}">\n')
        pts = (f' <span style="color:var(--muted);font-size:0.7em">({prob["points"]} points)</span>'
               if prob.get("points") else "")
        o.append(f'<h2>{html_text(prob["title"])}{pts}</h2>\n')
        fig = prob.get("figure")
        if fig:
            o.append(f'<figure class="fig"><img src="{fig["src"]}" alt="{html.escape(fig["alt"])}" '
                     f'width="{fig["width"]}" height="{fig["height"]}">'
                     f'<figcaption>{html_text(fig["caption"])}</figcaption></figure>\n')
        o.append('<details class="qa" open>\n<summary><span class="kind">Question</span>'
                 '<span class="summary-title">Problem statement</span></summary>\n')
        o.append(f'<div class="qa-body">{_paras_html(prob["prompt"])}</div>\n</details>\n')
        for part in prob["parts"]:
            label = part.get("label", "Part (" + part["n"] + ")")
            pid = f'{prob["id"]}-{part["n"]}'.replace(".", "-")
            o.append(f'<details class="qa a" id="{pid}">\n<summary><span class="kind">Answer</span>'
                     f'<span class="summary-title">{html_text(label)}</span></summary>\n<div class="qa-body">\n')
            o.append(f'<div class="qpart"><p><strong>Question.</strong> {html_text(part["q"])}</p></div>\n')
            o.append(f'<div class="think">{_paras_html(part["think"])}</div>\n')
            o.extend(_part_hint_blocks_html(part))
            o.extend(_part_interactive_html(part))
            o.append(f'<div class="example">{_paras_html(part["example"])}</div>\n')
            for i, step in enumerate(part["steps"], 1):
                o.append(f'<div class="step">\n<span class="step-title">{i}. {html_text(step["title"])}</span>\n'
                         f'<div class="indent">{_paras_html(step["body"])}</div>\n')
                if step.get("why"):
                    o.append(f'<span class="why">{html_text(step["why"])}</span>\n')
                o.append("</div>\n")
            o.append(f'<div class="corner">{_paras_html(part["corner"])}</div>\n')
            o.append(f'<div class="final">{_paras_html(part["final"])}</div>\n')
            if part.get("further"):
                o.append(f'<div class="further">{_paras_html(part["further"])}</div>\n')
            o.append("</div>\n</details>\n")
        o.append("</section>\n")
    viz_js = cfg.get("viz_js", "theory/theory-viz.js")
    o.append(f'<script src="{html.escape(viz_js)}" defer></script>\n')
    o.append("""<script>
(function () {
  var all = function () { return Array.prototype.slice.call(document.querySelectorAll('details.qa')); };
  var e = document.getElementById('expand-all'), c = document.getElementById('collapse-all');
  if (e) e.addEventListener('click', function () { all().forEach(function (d) { d.open = true; }); });
  if (c) c.addEventListener('click', function () { all().forEach(function (d) { d.open = false; }); });
  if (location.hash) { var t = document.querySelector(location.hash); if (t && t.tagName === 'DETAILS') t.open = true; }
})();
</script>
</div>
</body>
</html>
""")
    return prerender_math("".join(o))
