import markdown
from pathlib import Path

md_path = Path(__file__).parent / "Project_Report.md"
html_path = Path(__file__).parent / "Project_Report.html"
pdf_path = Path(__file__).parent / "Project_Report.pdf"

md_text = md_path.read_text(encoding="utf-8")

body_html = markdown.markdown(
    md_text,
    extensions=["tables", "fenced_code", "codehilite", "toc"],
)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<style>
  @page {{
    size: A4;
    margin: 2.2cm 2.4cm 2.2cm 2.4cm;
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      font-size: 8.5pt;
      color: #999;
    }}
  }}

  body {{
    font-family: "Georgia", serif;
    font-size: 10.5pt;
    line-height: 1.65;
    color: #1a1a1a;
  }}

  /* ── Title block ── */
  h1 {{
    font-size: 17pt;
    color: #1a3a5c;
    border-bottom: 2.5px solid #1a3a5c;
    padding-bottom: 6px;
    margin-top: 0;
    margin-bottom: 4px;
  }}
  h1 + h2 {{
    font-size: 11pt;
    color: #4a6a8a;
    border: none;
    margin-top: 0;
    margin-bottom: 18px;
    font-weight: normal;
    font-style: italic;
  }}

  /* ── Section headings ── */
  h2 {{
    font-size: 13pt;
    color: #1a3a5c;
    border-bottom: 1.5px solid #aac4e0;
    padding-bottom: 3px;
    margin-top: 28px;
    margin-bottom: 8px;
  }}
  h3 {{
    font-size: 11pt;
    color: #2c5f8a;
    margin-top: 18px;
    margin-bottom: 4px;
  }}

  /* ── Tables ── */
  table {{
    border-collapse: collapse;
    width: 100%;
    font-size: 9pt;
    margin: 8px 0 16px 0;
    page-break-inside: avoid;
    table-layout: fixed;
    word-wrap: break-word;
  }}
  th {{
    background-color: #1a3a5c;
    color: #ffffff;
    padding: 6px 8px;
    text-align: left;
    font-size: 8.8pt;
    white-space: normal;
    word-wrap: break-word;
  }}
  td {{
    padding: 5px 8px;
    border-bottom: 1px solid #dde6f0;
    vertical-align: top;
    white-space: normal;
    word-wrap: break-word;
    overflow-wrap: break-word;
  }}
  tr:nth-child(even) td {{
    background-color: #f4f8fc;
  }}

  /* ── Inline code ── */
  code {{
    font-family: "Courier New", monospace;
    font-size: 8.5pt;
    background: #eef2f8;
    padding: 1px 4px;
    border-radius: 2px;
    word-break: break-all;
  }}

  /* ── Code blocks ── */
  pre {{
    background: #f0f4f8;
    padding: 10px 14px;
    border-left: 3px solid #1a3a5c;
    font-size: 8.2pt;
    white-space: pre-wrap;
    word-wrap: break-word;
    overflow-wrap: break-word;
    page-break-inside: avoid;
    margin: 8px 0 14px 0;
  }}
  pre code {{
    background: none;
    padding: 0;
    font-size: 8.2pt;
    word-break: break-all;
    white-space: pre-wrap;
  }}

  /* ── Horizontal rule ── */
  hr {{
    border: none;
    border-top: 1px solid #ccd8e6;
    margin: 22px 0;
  }}

  /* ── Lists ── */
  ul, ol {{
    padding-left: 20px;
    margin: 6px 0 10px 0;
  }}
  li {{
    margin-bottom: 4px;
  }}

  /* ── Paragraph spacing ── */
  p {{
    margin: 6px 0 10px 0;
  }}

  strong {{
    color: #1a3a5c;
  }}

  /* ── Cover / metadata table ── */
  table:first-of-type {{
    width: 68%;
    margin-left: 0;
    table-layout: auto;
  }}
  table:first-of-type thead {{
    display: none;
  }}
  table:first-of-type td {{
    border: none;
    padding: 4px 10px 4px 0;
    background: none !important;
    font-size: 10.5pt;
  }}
  table:first-of-type td:first-child {{
    font-weight: bold;
    color: #1a3a5c;
    white-space: nowrap;
    width: 140px;
    min-width: 140px;
  }}
  table:first-of-type td:last-child {{
    color: #1a1a1a;
  }}
</style>
</head>
<body>
{body_html}
</body>
</html>"""

html_path.write_text(html, encoding="utf-8")
print(f"HTML written: {html_path}")

from weasyprint import HTML
HTML(filename=str(html_path)).write_pdf(str(pdf_path))
print(f"PDF written:  {pdf_path}")
