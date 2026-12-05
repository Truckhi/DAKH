"""Render the existing report Markdown as a print-ready local HTML document.

The resulting HTML is intended for Chromium's A4 print-to-PDF mode. This script
does not modify the research notebooks, data, model results, or report Markdown.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
from matplotlib.mathtext import math_to_image


ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
SOURCE = REPORTS / "report_draft_v2.md"
OUTPUT = REPORTS / "report_draft_v2_print.html"
ASSETS = REPORTS / "pdf_assets"
DETAILS = REPORTS / "cover_details.json"


def slug(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    return re.sub(r"\s+", "-", text)


def math_assets(text: str) -> tuple[str, dict[str, str]]:
    ASSETS.mkdir(exist_ok=True)
    rendered: dict[str, str] = {}
    index = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal index
        latex = match.group(1)
        if latex not in rendered:
            filename = f"math_{index:02d}.png"
            index += 1
            math_to_image(f"${latex}$", str(ASSETS / filename), dpi=200, format="png", color="black")
            rendered[latex] = f'<img class="inline-math" src="pdf_assets/{filename}" alt="{html.escape(latex, quote=True)}">'
        return f"MATH_TOKEN_{list(rendered).index(latex)}_END"

    return re.sub(r"\$([^\n$]+)\$", replace, text), {f"MATH_TOKEN_{i}_END": tag for i, tag in enumerate(rendered.values())}


def cover(details: dict[str, str]) -> str:
    fields = [
        ("Cơ sở đào tạo", "institution"),
        ("Người thực hiện", "student_name"),
        ("Mã sinh viên", "student_id"),
        ("Lớp/ngành", "class_major"),
        ("Giảng viên hướng dẫn", "supervisor"),
    ]
    rows = "".join(f"<tr><th>{html.escape(label)}</th><td>{html.escape(details.get(key) or '[Cần bổ sung]')}</td></tr>" for label, key in fields)
    place_year = f"{details.get('place') or '[Địa điểm]'}, năm {details.get('year') or '[Năm]'}"
    return f"""<section class="cover">
      <div class="institution">{html.escape(details.get('institution') or '[Cơ sở đào tạo]')}</div>
      <div class="faculty">{html.escape(details.get('faculty') or '')}</div>
      <div class="cover-kind">BÁO CÁO DỰ ÁN KHOA HỌC — BẢN NHÁP</div>
      <h1>PHÂN TÍCH VÀ DỰ ĐOÁN KẾT QUẢ HỌC TẬP CỦA SINH VIÊN DỰA TRÊN HÀNH VI SỬ DỤNG GENERATIVE AI TRONG QUÁ TRÌNH LÀM BÀI</h1>
      <table class="cover-table">{rows}</table>
      <div class="cover-place">{html.escape(place_year)}</div>
    </section>"""


def main() -> None:
    source = SOURCE.read_text(encoding="utf-8")
    if DETAILS.exists():
        details = json.loads(DETAILS.read_text(encoding="utf-8"))
    else:
        details = {}
    body_markdown = "## TÓM TẮT" + source.split("## TÓM TẮT", 1)[1]
    body_markdown, math_tags = math_assets(body_markdown)
    renderer = MarkdownIt("default", {"html": True}).enable("table")
    body_html = renderer.render(body_markdown)
    for marker, tag in math_tags.items():
        body_html = body_html.replace(marker, tag)

    # Mermaid is a code-native diagram in Markdown. Use a static local rendering
    # for print so no browser network script or external dependency is needed.
    flow = (
        '<div class="flow">'
        '<span>Raw FLoRA</span><b>→</b><span>Chuẩn bị dữ liệu &amp; EDA</span><b>→</b>'
        '<span>B/P/S/A</span><b>→</b><span>Baseline &amp; Improved</span><b>→</b>'
        '<span>Ablation E0–E7</span><b>→</b><span>Interpretation &amp; Robustness</span><b>→</b>'
        '<span>Audit &amp; Remediation</span></div>'
    )
    body_html = re.sub(r'<pre><code class="language-mermaid">.*?</code></pre>', flow, body_html, flags=re.DOTALL)
    soup = BeautifulSoup(body_html, "html.parser")
    for heading in soup.find_all(["h1", "h2", "h3"]):
        heading["id"] = slug(heading.get_text(" ", strip=True))
        if heading.name == "h1":
            heading["class"] = "chapter"
    body_html = str(soup)
    css = """
    @page { size: A4; margin: 25mm 20mm 25mm 30mm;
      @bottom-center { content: counter(page); font-family: 'Times New Roman'; font-size: 9pt; color: #555; }
    }
    html, body { margin: 0; padding: 0; }
    body { font-family: 'Times New Roman', serif; font-size: 13pt; line-height: 1.5; color: #111; }
    p { margin: 0 0 10pt; text-align: justify; orphans: 3; widows: 3; }
    h1, h2, h3 { font-weight: bold; break-after: avoid; page-break-after: avoid; }
    h1 { font-size: 18pt; text-transform: uppercase; margin: 0 0 18pt; }
    h1.chapter { break-before: page; page-break-before: always; }
    h2 { font-size: 15pt; margin: 20pt 0 10pt; }
    h3 { font-size: 13pt; margin: 15pt 0 8pt; }
    ul, ol { margin: 6pt 0 12pt 20pt; padding-left: 8pt; }
    li { margin-bottom: 4pt; }
    a { color: #111; text-decoration: none; }
    code { font-family: 'Consolas', 'Courier New', monospace; font-size: 9.5pt; overflow-wrap: anywhere; }
    blockquote { border-left: 2pt solid #777; margin-left: 0; padding-left: 10pt; color: #333; }
    table { width: 100%; border-collapse: collapse; font-size: 10.5pt; line-height: 1.35; margin: 12pt 0 16pt; table-layout: auto; }
    th, td { border: 0.6pt solid #777; padding: 5pt 6pt; vertical-align: top; overflow-wrap: anywhere; }
    th { background: #ececec; font-weight: bold; }
    tr { break-inside: avoid; page-break-inside: avoid; }
    img { max-width: 100%; max-height: 185mm; object-fit: contain; display: block; margin: 12pt auto; break-inside: avoid; }
    img.inline-math { display: inline-block; vertical-align: middle; margin: 0 1pt; max-height: 21pt; width: auto; }
    .flow { border: 1px solid #888; padding: 8pt; display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 6pt; margin: 8pt 0; }
    .flow span { border: 1px solid #555; border-radius: 4pt; padding: 5pt; background: #f1f4f7; text-align: center; font-size: 9pt; }
    .flow b { font-size: 13pt; }
    .cover { page-break-after: always; min-height: 235mm; display: flex; flex-direction: column; align-items: center; text-align: center; }
    .cover .institution { margin-top: 8mm; font-size: 14pt; font-weight: bold; text-transform: uppercase; }
    .cover .faculty { margin-top: 5mm; font-size: 12pt; text-transform: uppercase; }
    .cover .cover-kind { margin-top: 35mm; font-size: 17pt; font-weight: bold; }
    .cover h1 { margin-top: 15mm; font-size: 17pt; line-height: 1.4; max-width: 160mm; }
    .cover-table { margin-top: 25mm; width: 140mm; font-size: 12pt; text-align: left; }
    .cover-table th, .cover-table td { border: none; background: transparent; padding: 4pt; }
    .cover-table th { width: 52mm; }
    .cover-place { margin-top: auto; padding-bottom: 5mm; font-size: 12pt; }
    """
    OUTPUT.write_text(
        '<!doctype html><html lang="vi"><head><meta charset="utf-8">'
        '<title>Báo cáo dự án khoa học</title><style>' + css + '</style></head><body>'
        + cover(details) + body_html + '</body></html>',
        encoding="utf-8",
    )
    print("HTML_READY")


if __name__ == "__main__":
    main()
