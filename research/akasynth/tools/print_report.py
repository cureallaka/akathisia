#!/usr/bin/env python3
"""print_report.py — render a markdown deliverable to PDF (the brief's 'printed' step).
Documented zero-dependency exception (PyMuPDF). Usage: python print_report.py <in.md> <out.pdf>"""
import os
import sys
import pymupdf


def md_to_html(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    in_table = False
    for ln in lines:
        s = ln.rstrip()
        if s.strip().startswith("|") and s.strip().endswith("|"):
            cells = [c.strip() for c in s.strip().strip("|").split("|")]
            if all(set(c) <= set("-: ") and c for c in cells):
                continue  # separator row
            if not in_table:
                out.append("<table>")
                in_table = True
            out.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
            continue
        if in_table:
            out.append("</table>")
            in_table = False
        esc = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if s.startswith("### "):
            out.append(f"<h3>{esc[4:]}</h3>")
        elif s.startswith("## "):
            out.append(f"<h2>{esc[3:]}</h2>")
        elif s.startswith("# "):
            out.append(f"<h1>{esc[2:]}</h1>")
        elif s.startswith("- "):
            out.append(f"<p>&bull; {esc[2:]}</p>")
        elif s.strip():
            out.append(f"<p>{esc}</p>")
    if in_table:
        out.append("</table>")
    return "\n".join(out)


def render(md_path: str, pdf_path: str) -> None:
    md = open(md_path, encoding="utf-8").read()
    for a, b in [("\u2212", "-"), ("\u2265", ">="), ("\u2264", "<="), ("\u2192", "->"),
                 ("\u2248", "~"), ("\u03b1", "alpha-"), ("\u03b2", "beta-"), ("\u00d7", "x")]:
        md = md.replace(a, b)
    html = "<body style='font-family: sans-serif; font-size: 9.5px;'>" + md_to_html(md) + "</body>"
    story = pymupdf.Story(html=html)
    writer = pymupdf.DocumentWriter(pdf_path)
    mediabox = pymupdf.paper_rect("letter")
    where = mediabox + (36, 44, -36, -44)
    while story:
        dev = writer.begin_page(mediabox)
        more, filled = story.place(where)
        story.draw(dev)
        writer.end_page()
        if not more:
            break
    writer.close()
    print(f"RENDERED {pdf_path} <- {md_path} ({len(md)} chars)")


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
