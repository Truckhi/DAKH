"""Build the editable report and a two-pass print document from vetted v2 text.

Usage: python reports/build_final_layout.py prepare|update-toc|stamp
Chrome printing is run separately because it opens a GUI application.
"""
from __future__ import annotations

import html
import json
import re
import sys
import copy
from pathlib import Path

import latex2mathml.converter
import pymupdf
from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from markdown_it import MarkdownIt
from lxml import etree


ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / 'reports'
SOURCE = REP / 'report_draft_v2.md'
HTML = REP / 'report_final_layout_print.html'
PDF = REP / 'report_final_layout.pdf'
DOCX = REP / 'report_final_layout.docx'
MAP = REP / '_final_layout_map.json'
LOGO = REP / 'final_layout_logo.png'
MATH_XSL = Path(r'C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL')

ABSTRACT = [
    'Sự phổ biến của trí tuệ nhân tạo tạo sinh (Generative AI) trong học tập đặt ra câu hỏi liệu dấu vết sử dụng công cụ có giúp dự đoán kết quả của người học hay không. Nghiên cứu này xem xét điểm bài đề xuất dự án của sinh viên trong bộ dữ liệu FLoRA. Mục tiêu là đánh giá khả năng dự đoán từ hành vi được ghi nhận trên nền tảng, đồng thời xem các nhóm đặc trưng khác nhau đóng góp như thế nào. Biến đích là điểm bài đề xuất trên thang 0–15; vì đặc trưng được tổng hợp từ toàn bộ nhiệm vụ, bài toán được diễn giải là dự đoán hồi cứu, không phải cảnh báo sớm.',
    'Tập dữ liệu dùng cho mô hình gồm 275 sinh viên, mỗi người một quan sát. Nghiên cứu xây dựng các nhóm đặc trưng: hội thoại và prompt (B), hành động cùng thời lượng trên hệ thống (P), thứ tự chuyển tiếp hành động (S), và chú thích của người học (A). Mô hình mốc DummyRegressor được so với Ridge Regression, Random Forest và Gradient Boosting. Quy trình đánh giá sử dụng năm lần lặp chia năm fold ở vòng ngoài và năm fold ở vòng trong để chọn siêu tham số. Tám cấu hình E0–E7 cùng dùng Ridge để khảo sát ảnh hưởng của các tổ hợp B/P/S/A, nhờ đó khác biệt quan sát được gắn với biểu diễn đặc trưng trong phạm vi một thuật toán cố định.',
    'Ở tập đặc trưng cơ sở, MAE trung bình của DummyRegressor là 1,5191 điểm; Ridge, Random Forest và Gradient Boosting lần lượt đạt 1,5229, 1,5939 và 1,5577 điểm. Trong tám cấu hình nghiên cứu loại bỏ nhóm đặc trưng, E5 gồm B, P và A có MAE thấp nhất là 1,5126 điểm, thấp hơn E0 khoảng 0,0104 điểm và thấp hơn Dummy khoảng 0,0065 điểm. Tuy nhiên, R² trung bình của E5 là −0,0648; khoảng bootstrap 95% cho chênh lệch MAE E5 so với E0 đi từ −0,0312 đến 0,0110 điểm và chứa 0. Lợi thế quan sát được vì vậy rất nhỏ, chưa cho thấy một cải thiện ổn định.',
    'Nghiên cứu kiểm tra lại bước lọc đặc trưng trong từng tập huấn luyện của fold và không thấy thay đổi dự đoán có ý nghĩa số học ở tám cấu hình E0–E7. Dẫu vậy, kết quả vẫn chỉ dựa trên đánh giá chéo nội bộ của cùng một nhóm sinh viên; thời điểm nộp bài chưa được xác định đủ để loại trừ hoàn toàn dữ liệu sau nộp, và chưa có đánh giá trên một nhóm độc lập. Các phân tích về tầm quan trọng của đặc trưng chỉ mô tả sự phụ thuộc của mô hình, không chứng minh tác động nhân quả của việc dùng GenAI. Kết luận phù hợp là dữ liệu hiện tại chưa đủ cơ sở để dùng mô hình cho chấm điểm hoặc can thiệp học tập.'
]
THANKS = [
    'Em xin trân trọng cảm ơn PGS. TS. Nguyễn Việt Anh, giảng viên hướng dẫn của đề tài, vì sự định hướng và những góp ý trong quá trình em thực hiện nghiên cứu. Các ý kiến của thầy giúp em nhìn nhận rõ hơn phạm vi bài toán và cách trình bày kết quả một cách thận trọng.',
    'Em xin cảm ơn các thầy cô Trường Đại học Công nghệ, Đại học Quốc gia Hà Nội, đã trang bị kiến thức nền tảng và tạo môi trường học tập để em có thể thực hiện dự án khoa học này. Những kiến thức về khoa học máy tính, phân tích dữ liệu và phương pháp nghiên cứu là cơ sở quan trọng cho quá trình thực hiện đề tài.',
    'Em ghi nhận và cảm ơn nhóm tác giả FLoRA đã công bố bộ dữ liệu phục vụ nghiên cứu. Việc dữ liệu được chia sẻ đã tạo điều kiện để em khảo sát câu hỏi nghiên cứu về hành vi sử dụng Generative AI và thực hiện các phép đánh giá được trình bày trong báo cáo.',
    'Cuối cùng, em xin cảm ơn gia đình và bạn bè đã động viên em trong thời gian học tập và hoàn thiện báo cáo. Em trân trọng mọi sự hỗ trợ và góp ý đã nhận được, đồng thời chịu trách nhiệm về nội dung và các giới hạn của nghiên cứu này.'
]


def plain(s: str) -> str:
    return BeautifulSoup(s, 'html.parser').get_text(' ', strip=True)


def clean_source() -> str:
    raw = SOURCE.read_text(encoding='utf-8')
    raw = '# CHƯƠNG 1.' + raw.split('# CHƯƠNG 1.', 1)[1]
    raw = re.sub(r'\nThông tin kiểm chứng từng mục ở `reports/reference_verification\.md`.*?(?=\n# PHỤ LỤC)', '\n', raw, flags=re.S)
    raw = re.sub(r'## Phụ lục A\..*?(?=## Phụ lục D\.)', '', raw, flags=re.S)
    # Audit trails remain in evidence_inventory.md / figure_table_manifest.md.
    raw = re.sub(r'\[(?:Nguồn[^\n]*?)\][ \t]*', '', raw)
    raw = re.sub(r'^\*Nguồn bảng:\*.*$', '*Nguồn: Kết quả thực nghiệm của đề tài.*', raw, flags=re.M)
    raw = re.sub(r'^(\*Hình [^*]+\.\*)\s*Nguồn:.*$', r'\1 Nguồn: Kết quả thực nghiệm của đề tài.', raw, flags=re.M)
    raw = re.sub(r'^(\*Hình 3\.1\.\*).*$', r'\1 Quy trình nghiên cứu từ dữ liệu FLoRA đến đánh giá và kiểm định.', raw, flags=re.M)
    raw = re.sub(r'^\*\*Hình 3\.1\.\*\*.*$', '**Hình 3.1.** Quy trình nghiên cứu từ dữ liệu FLoRA đến đánh giá và kiểm định.', raw, flags=re.M)
    raw = re.sub(r'`(?:outputs|notebooks|reports|documents/paper|data/raw)/[^`]+`', 'dữ liệu của đề tài', raw)
    raw = raw.replace('`features_improved.csv`, `features_controls.csv`', 'bảng đặc trưng cải tiến và bảng biến kiểm soát')
    raw = raw.replace('`baseline_fold_metrics.csv`, `baseline_oof_predictions.csv` và `baseline_best_params.csv`', 'Các bảng chỉ số theo fold, dự đoán ngoài mẫu và siêu tham số đã chọn')
    raw = raw.replace('`feature_dictionary.csv`', 'bảng từ điển đặc trưng')
    raw = raw.replace('`10_audit_remediation.ipynb`', 'bước kiểm định cuối')
    for filename, description in {
        '`5.1_dialogue data.xlsx`':'Bảng hội thoại',
        '`5.2_system_interaction_trace_data_1.xlsx`, `_2.xlsx`':'Dấu vết tương tác hệ thống',
        '`5.3_writing_log.xlsx`':'Nhật ký viết',
        '`5.4_proposal_and_score.xlsx`':'Bảng bài đề xuất và điểm',
        '`5.5_pre-task_biographic_survey.xlsx`, `5.6_pre-prio_knowledge_survey.xlsx`':'Khảo sát trước nhiệm vụ',
        '`5.8_annotation_log_cleaned.xlsx`':'Nhật ký chú thích',
        '`5.7_post-experience_using_platform_survey.xlsx`':'Khảo sát sau nhiệm vụ',
    }.items():
        raw=raw.replace(filename,description)
    raw = raw.replace('## 2.2. Learning analytics và hành vi học tập', '## 2.2. Phân tích học tập từ dấu vết hành vi')
    raw = raw.replace('## 3.1. Tổng quan pipeline nghiên cứu', '## 3.1. Tổng quan quy trình nghiên cứu')
    raw = raw.replace('## 3.3. Data Preparation', '## 3.3. Chuẩn bị dữ liệu')
    raw = raw.replace('## 3.4. Exploratory Data Analysis', '## 3.4. Phân tích khám phá dữ liệu')
    raw = raw.replace('## 3.5. Feature Engineering', '## 3.5. Xây dựng đặc trưng')
    raw = raw.replace('## 3.6. Tiền xử lý cho Machine Learning', '## 3.6. Tiền xử lý cho học máy')
    raw = raw.replace('## 3.7. Baseline Machine Learning', '## 3.7. Xây dựng mô hình học máy cơ sở')
    raw = raw.replace('## 3.8. Improved Machine Learning', '## 3.8. Mô hình học máy cải tiến')
    raw = raw.replace('## 3.9. Ablation Study', '## 3.9. Nghiên cứu loại bỏ nhóm đặc trưng')
    raw = raw.replace('## 3.10. Interpretation và Robustness', '## 3.10. Giải thích mô hình và đánh giá độ ổn định')
    raw = raw.replace('## 3.11. Audit và kiểm định kỹ thuật', '## 3.11. Kiểm định kỹ thuật')
    raw = raw.replace('## 4.3. Kết quả Baseline', '## 4.3. Kết quả mô hình cơ sở')
    raw = raw.replace('## 4.4. Kết quả Improved', '## 4.4. Kết quả mô hình cải tiến')
    raw = raw.replace('## 4.5. Kết quả Ablation E0–E7', '## 4.5. Kết quả loại bỏ nhóm đặc trưng E0–E7')
    raw = raw.replace('## 2.3. Bài toán Regression', '## 2.3. Bài toán hồi quy')
    raw = raw.replace('## 2.4. Các mô hình Machine Learning sử dụng', '## 2.4. Các mô hình học máy sử dụng')
    raw = raw.replace('## 2.5. Feature Engineering và Sequence Analysis', '## 2.5. Xây dựng đặc trưng và phân tích chuỗi')
    raw = raw.replace('## 4.8. Audit và khả năng tái lập', '## 4.8. Kiểm định và khả năng tái lập')
    raw = raw.replace('## Phụ lục D. Grid siêu tham số đã sử dụng', '## Phụ lục A. Cấu hình siêu tham số đã sử dụng')
    raw = raw.replace('## Phụ lục E. Đối chiếu kết quả fold-safe', '## Phụ lục B. Đối chiếu kết quả lọc theo fold')
    raw = raw.replace('Bảng PL.1.', 'Bảng PL.1.').replace('Bảng PL.2.', 'Bảng PL.2.')
    # Workbook file names in a methodological table are replaced by source roles.
    for filename, label in {
        '5.1_dialogue_data.xlsx': 'Bảng hội thoại',
        '5.2_system_interaction_trace_data_1.xlsx, 2.xlsx': 'Dấu vết tương tác hệ thống',
        '5.3_writing_log.xlsx': 'Nhật ký viết',
        '5.4_proposal_and_score.xlsx': 'Bảng bài đề xuất và điểm',
        '5.5_pre-task_biographic_survey.xlsx, 5.6_pre-task_prior_knowledge_survey.xlsx': 'Khảo sát trước nhiệm vụ',
        '5.8_annotation_log_cleaned.xlsx': 'Nhật ký chú thích',
        '5.7_post-experience_using_platform_survey.xlsx': 'Khảo sát sau nhiệm vụ',
    }.items():
        raw = raw.replace('`'+filename+'`', label)
    # A reference removed at the end of a paragraph must not consume the blank
    # line before the next Markdown heading, table caption, or figure.
    raw = re.sub(r'(?m)^(#{1,3} )', r'\n\1', raw)
    return raw


def rendered_body(raw: str) -> BeautifulSoup:
    formulas: dict[str,str] = {}
    def replace_math(m: re.Match) -> str:
        key = f'MATHZZ{len(formulas):03d}ZZ'
        formulas[key] = m.group(1)
        return key
    raw = re.sub(r'\$([^$\n]+)\$', replace_math, raw)
    md = MarkdownIt('default', {'html': True}).enable('table')
    body = md.render(raw)
    for key, formula in formulas.items():
        try:
            mathml = latex2mathml.converter.convert(formula)
        except Exception as exc:
            raise ValueError(f'Invalid math: {formula}: {exc}') from exc
        body = body.replace(key, f'<span class="math" aria-label="{html.escape(formula, quote=True)}">{mathml}</span>')
    body = re.sub(r'<pre><code class="language-mermaid">.*?</code></pre>',
        '<div class="flow"><span>Dữ liệu FLoRA</span><b>→</b><span>Chuẩn bị và khám phá dữ liệu</span><b>→</b><span>Đặc trưng B/P/S/A</span><b>→</b><span>Mô hình cơ sở và cải tiến</span><b>→</b><span>So sánh E0–E7</span><b>→</b><span>Giải thích và kiểm định</span></div>', body, flags=re.S)
    soup = BeautifulSoup(body, 'html.parser')
    for h in soup.find_all(['h1','h2','h3']):
        h['id'] = f'section-{len(h.find_all_previous(["h1","h2","h3"]))+1}'
        if h.name == 'h1' and h.get_text().startswith('CHƯƠNG'):
            m = re.match(r'CHƯƠNG (\d+)\.\s*(.+)', h.get_text(' ', strip=True))
            chapter_title=m.group(2).lower().capitalize()
            h.clear(); h.append(BeautifulSoup(f'<span class="chapter-number">Chương {m.group(1)}</span><span class="chapter-title">{html.escape(chapter_title)}</span>', 'html.parser'))
            h['class'] = 'chapter'
        elif h.name == 'h1':
            h['class'] = 'backmatter'
        if h.get_text(' ',strip=True).startswith('Phụ lục B.'):
            h['class'] = 'appendix-break'
    # Figure captions are paragraphs after the image, table captions before tables.
    for p in soup.find_all('p'):
        s = p.get_text(' ', strip=True)
        if re.match(r'^Bảng (?:\d+\.\d+|PL\.\d+)\.', s):
            p['class'] = 'table-caption'
        elif re.match(r'^Hình \d+\.\d+\.', s):
            p['class'] = 'figure-caption'
            if re.match(r'^Hình \d+\.\d+\. Nguồn:', s):
                previous = p.find_previous('img')
                if previous and previous.get('alt'):
                    label = previous['alt'].strip()
                    p.clear()
                    p.append(label + ' Nguồn: Kết quả thực nghiệm của đề tài.')
        elif s.startswith('Nguồn:'):
            p['class'] = 'source-note'
            caption=p.find_previous('p',class_='table-caption')
            if caption:
                label=caption.get_text(' ',strip=True)
                if label.startswith('Bảng 2.1.'):
                    p.clear();p.append('Nguồn: Tổng hợp từ các tài liệu [1]–[8].')
                elif label.startswith('Bảng 3.1.'):
                    p.clear();p.append('Nguồn: Bộ dữ liệu FLoRA [1] và xử lý của tác giả.')
                elif label.startswith('Bảng 3.2.'):
                    p.clear();p.append('Nguồn: Đặc trưng do tác giả xây dựng từ dữ liệu FLoRA [1].')
    for table in soup.find_all('table'):
        table['class'] = 'data-table'
        if table.thead is None and table.tr:
            head = soup.new_tag('thead'); head.append(table.tr.extract()); table.insert(0, head)
    for img in soup.find_all('img'):
        img['src'] = str((REP / img.get('src','')).resolve()).replace('\\','/')
    return soup


def collect_entries(soup: BeautifulSoup) -> list[dict]:
    entries = []
    for tag in soup.find_all(['h1','h2','h3','p']):
        kind = None
        if tag.name in ['h1','h2','h3']:
            kind = 'heading'
        elif 'table-caption' in tag.get('class',[]):
            kind = 'table'
        elif 'figure-caption' in tag.get('class',[]):
            kind = 'figure'
        if not kind: continue
        title = tag.get_text(' ', strip=True)
        title = re.sub(r'^Nguồn:.*$', '', title).strip()
        title = re.split(r'\. Nguồn:', title)[0].strip()
        key = f'{kind}-{len(entries)+1}'
        tag['data-entry'] = key
        entries.append({'key':key,'kind':kind,'level':int(tag.name[1]) if kind=='heading' else 0,'title':title,'page':'—'})
    return entries


def make_logo() -> None:
    if LOGO.exists(): return
    doc = pymupdf.open(ROOT / 'documents/paper/DACN_NguyenThiThuTrang.pdf')
    xref = doc[0].get_images(full=True)[0][0]
    LOGO.write_bytes(doc.extract_image(xref)['image'])


def cover() -> str:
    return '''<section class="cover"><div class="school">ĐẠI HỌC QUỐC GIA HÀ NỘI<br>TRƯỜNG ĐẠI HỌC CÔNG NGHỆ</div>
    <img class="logo" src="final_layout_logo.png"><div class="kind">BÁO CÁO DỰ ÁN KHOA HỌC</div>
    <div class="major">NGÀNH: KHOA HỌC MÁY TÍNH</div>
    <div class="topic">ĐỀ TÀI:<br>PHÂN TÍCH VÀ DỰ ĐOÁN KẾT QUẢ HỌC TẬP CỦA SINH VIÊN DỰA TRÊN HÀNH VI SỬ DỤNG GENERATIVE AI TRONG QUÁ TRÌNH LÀM BÀI</div>
    <table class="identity"><tr><th>Sinh viên</th><td>Trần Minh Trúc</td></tr><tr><th>Mã sinh viên</th><td>24021648</td></tr><tr><th>Lớp</th><td>CS4 - K69</td></tr><tr><th>Giảng viên hướng dẫn</th><td>PGS. TS. Nguyễn Việt Anh</td></tr></table>
    <div class="place">Hà Nội, năm 2026</div></section>'''


def front(entries: list[dict]) -> str:
    def para_list(items): return ''.join(f'<p>{html.escape(x)}</p>' for x in items)
    toc = ''.join(f'<div class="toc-row level-{e["level"]}"><span>{html.escape(e["title"])}</span><i></i><b>{e["page"]}</b></div>' for e in entries if e['kind']=='heading' and e['level']<=3)
    tables = ''.join(f'<div class="toc-row"><span>{html.escape(e["title"])}</span><i></i><b>{e["page"]}</b></div>' for e in entries if e['kind']=='table')
    figures = ''.join(f'<div class="toc-row"><span>{html.escape(e["title"])}</span><i></i><b>{e["page"]}</b></div>' for e in entries if e['kind']=='figure')
    return cover()+f'''<section class="front abstract"><h1>TÓM TẮT</h1>{para_list(ABSTRACT)}<p class="keywords"><b>Từ khóa:</b> Generative AI; FLoRA; phân tích học tập; dự đoán điểm; đánh giá chéo lồng nhau.</p></section>
    <section class="front thanks"><h1>LỜI CẢM ƠN</h1>{para_list(THANKS)}</section>
    <section class="front toc"><h1>Mục lục</h1>{toc}</section>
    <section class="front lists"><h1>Danh sách bảng</h1>{tables}</section>
    <section class="front lists"><h1>Danh sách hình vẽ</h1>{figures}</section>'''


CSS = '''
@page {size:A4; margin:25mm 20mm 25mm 30mm}
* {box-sizing:border-box}
html,body {margin:0;padding:0}
body {font-family:"Times New Roman",serif;font-size:13pt;line-height:1.4;color:#111}
p {margin:0 0 8pt;text-align:justify;text-indent:7mm;orphans:3;widows:3}
h1,h2,h3 {break-after:avoid;page-break-after:avoid;orphans:3;widows:3}
h1.chapter {page-break-before:always;break-before:page;margin:0 0 25pt;font-weight:bold}
.chapter-number {display:block;font-size:20pt;margin-bottom:14pt}
.chapter-title {display:block;font-size:21pt;line-height:1.18;max-width:150mm}
h1.backmatter {break-before:page;font-size:19pt;margin:0 0 18pt}
h2 {font-size:15pt;line-height:1.2;margin:18pt 0 9pt}
h3 {font-size:13pt;margin:13pt 0 7pt}
h2.appendix-break {break-before:page;page-break-before:always}
ul,ol {margin:5pt 0 10pt 9mm;padding-left:7mm}
li {margin-bottom:4pt;text-align:justify}
a {color:#111;text-decoration:none}
code {font-family:"Times New Roman",serif;font-size:12pt;font-style:italic;overflow-wrap:normal;word-break:normal}
.math {white-space:nowrap;vertical-align:middle}
math {font-size:1em}
.data-table {width:100%;border-collapse:collapse;font-size:11.4pt;line-height:1.2;margin:4pt 0 13pt;table-layout:auto}
.data-table th,.data-table td {border:.55pt solid #555;padding:4pt 5pt;vertical-align:top;overflow-wrap:normal;word-break:normal;hyphens:none}
.data-table th {font-weight:bold;text-align:center}
.data-table tr {break-inside:avoid;page-break-inside:avoid}
.data-table thead {display:table-header-group}
.table-caption {text-indent:0;text-align:center;font-weight:bold;margin:13pt 0 4pt;break-after:avoid}
.figure-caption {text-indent:0;text-align:center;font-size:11.5pt;margin:1pt 0 14pt;break-before:avoid}
.source-note {text-indent:0;font-size:10.5pt;font-style:italic;margin:-8pt 0 13pt}
img {display:block;max-width:100%;max-height:168mm;width:auto;height:auto;object-fit:contain;margin:10pt auto 2pt;break-inside:avoid}
.flow {display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6pt;border:1px solid #777;padding:10pt;margin:10pt 0 5pt;break-inside:avoid}
.flow span {border:1px solid #777;padding:5pt;font-size:10.5pt;text-align:center}.flow b {font-size:13pt}
.cover {height:247mm;page-break-after:always;display:flex;flex-direction:column;align-items:center;text-align:center}
.cover .school {font-weight:bold;font-size:16pt;line-height:1.7;margin-top:3mm}
.cover img.logo {width:38mm;height:38mm;object-fit:contain;margin:8mm auto 8mm}
.cover .kind {font-weight:bold;font-size:17pt;margin-top:4mm}
.cover .major {font-weight:bold;font-size:12pt;margin-top:2mm}
.cover .topic {font-weight:bold;font-size:17pt;line-height:1.32;margin-top:15mm;max-width:160mm}
.identity {margin-top:14mm;text-align:left;border-collapse:collapse;font-size:12.5pt}.identity th,.identity td {border:0;padding:2pt 8pt}.identity th {width:51mm}
.cover .place {margin-top:auto;font-size:13pt;font-weight:bold;margin-bottom:2mm}
.front {break-before:page;page-break-before:always}
.front h1 {text-align:center;font-size:16pt;margin:3mm 0 13pt}
.front p {margin-bottom:10pt}.front .keywords {text-indent:0;margin-top:15pt;font-style:italic}
.toc h1,.lists h1 {font-size:22pt;text-align:left;margin:19mm 0 22mm}
.toc-row {display:flex;align-items:baseline;gap:6pt;margin:0 0 6pt;font-size:11.5pt;line-height:1.23;break-inside:avoid}
.toc-row span {max-width:86%}.toc-row i {flex:1;border-bottom:1px dotted #555;height:1em;min-width:7mm}.toc-row b {font-weight:normal;min-width:7mm;text-align:right}
.toc-row.level-1 {font-weight:bold;margin-top:7pt}.toc-row.level-2 {padding-left:6mm}.toc-row.level-3 {padding-left:12mm;font-size:10.8pt}
.lists .toc-row {font-size:11pt;margin-bottom:7pt}
'''


def write_html(soup: BeautifulSoup, entries: list[dict]) -> None:
    output = '<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Báo cáo dự án khoa học</title><style>'+CSS+'</style></head><body>'+front(entries)+str(soup)+'</body></html>'
    HTML.write_text(output, encoding='utf-8')


def add_field(paragraph, instr: str) -> None:
    run = paragraph.add_run()
    begin=OxmlElement('w:fldChar');begin.set(qn('w:fldCharType'),'begin');run._r.append(begin)
    run=paragraph.add_run(); t=OxmlElement('w:instrText');t.set(qn('xml:space'),'preserve');t.text=instr;run._r.append(t)
    run=paragraph.add_run();sep=OxmlElement('w:fldChar');sep.set(qn('w:fldCharType'),'separate');run._r.append(sep)
    paragraph.add_run('Nhấn Ctrl+A, F9 trong Word để cập nhật số trang.')
    run=paragraph.add_run();end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end');run._r.append(end)


def add_tc(paragraph, title: str, series: str) -> None:
    run=paragraph.add_run();begin=OxmlElement('w:fldChar');begin.set(qn('w:fldCharType'),'begin');run._r.append(begin)
    run=paragraph.add_run();instr=OxmlElement('w:instrText');instr.set(qn('xml:space'),'preserve')
    instr.text=f'TC "{title.replace(chr(34), chr(39))}" \\f {series} \\l 1';run._r.append(instr)
    run=paragraph.add_run();end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end');run._r.append(end)


def add_page_number(section, start: int | None = None) -> None:
    section.footer.is_linked_to_previous=False
    p=section.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
    if start is not None:
        num=OxmlElement('w:pgNumType');num.set(qn('w:start'),str(start))
        section._sectPr.append(num)


def add_inline(paragraph, node, bold=False, italic=False) -> None:
    if isinstance(node,NavigableString):
        if str(node):
            r=paragraph.add_run(str(node));r.bold=bold;r.italic=italic
        return
    if not isinstance(node,Tag): return
    if node.name=='math':
        if MATH_XSL.exists():
            transform=etree.XSLT(etree.parse(str(MATH_XSL)))
            mathml=etree.fromstring(str(node).encode('utf-8'))
            result=transform(mathml)
            paragraph._p.append(copy.deepcopy(result.getroot()))
        else:
            r=paragraph.add_run(node.get_text('',strip=True));r.italic=True
        return
    if node.name=='img':
        src=Path(node.get('src',''))
        if src.exists(): paragraph.add_run().add_picture(str(src),width=Cm(15.5))
        return
    for ch in node.children:
        add_inline(paragraph,ch,bold or node.name in ('strong','b'),italic or node.name in ('em','i','code'))


def add_paragraph(doc, tag, style=None, align=None):
    p=doc.add_paragraph(style=style)
    if align is not None:p.alignment=align
    for ch in tag.children:add_inline(p,ch)
    return p


def make_docx(soup: BeautifulSoup) -> None:
    doc=Document();sec=doc.sections[0]
    sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.left_margin=Cm(3);sec.right_margin=Cm(2);sec.top_margin=Cm(2.5);sec.bottom_margin=Cm(2.5)
    sec.different_first_page_header_footer=True
    add_page_number(sec)
    normal=doc.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(13)
    normal.paragraph_format.line_spacing=1.4;normal.paragraph_format.first_line_indent=Cm(.7);normal.paragraph_format.space_after=Pt(8)
    for name,size in [('Heading 1',20),('Heading 2',15),('Heading 3',13)]:
        s=doc.styles[name];s.font.name='Times New Roman';s.font.size=Pt(size);s.font.bold=True
        s.paragraph_format.keep_with_next=True
    for text,size,bold in [('ĐẠI HỌC QUỐC GIA HÀ NỘI',16,True),('TRƯỜNG ĐẠI HỌC CÔNG NGHỆ',16,True)]:
        p=doc.add_paragraph();p.alignment=1;p.paragraph_format.first_line_indent=Cm(0);r=p.add_run(text);r.bold=bold;r.font.size=Pt(size)
    p=doc.add_paragraph();p.alignment=1;p.add_run().add_picture(str(LOGO),width=Cm(3.8))
    for text,size in [('BÁO CÁO DỰ ÁN KHOA HỌC',17),('NGÀNH: KHOA HỌC MÁY TÍNH',12),('ĐỀ TÀI: PHÂN TÍCH VÀ DỰ ĐOÁN KẾT QUẢ HỌC TẬP CỦA SINH VIÊN DỰA TRÊN HÀNH VI SỬ DỤNG GENERATIVE AI TRONG QUÁ TRÌNH LÀM BÀI',17)]:
        p=doc.add_paragraph();p.alignment=1;p.paragraph_format.space_before=Pt(18);p.paragraph_format.first_line_indent=Cm(0);r=p.add_run(text);r.bold=True;r.font.size=Pt(size)
    for label,value in [('Sinh viên','Trần Minh Trúc'),('Mã sinh viên','24021648'),('Lớp','CS4 - K69'),('Giảng viên hướng dẫn','PGS. TS. Nguyễn Việt Anh')]:
        p=doc.add_paragraph();p.paragraph_format.first_line_indent=Cm(2);p.add_run(label+': ').bold=True;p.add_run(value)
    p=doc.add_paragraph();p.alignment=1;p.paragraph_format.space_before=Pt(45);p.add_run('Hà Nội, năm 2026').bold=True
    for title,paras in [('TÓM TẮT',ABSTRACT),('LỜI CẢM ƠN',THANKS)]:
        doc.add_page_break();p=doc.add_paragraph();p.alignment=1;r=p.add_run(title);r.bold=True;r.font.size=Pt(16)
        for text in paras: doc.add_paragraph(text)
        if title=='TÓM TẮT':doc.add_paragraph('Từ khóa: Generative AI; FLoRA; phân tích học tập; dự đoán điểm; đánh giá chéo lồng nhau.')
    doc.add_page_break();doc.add_heading('Mục lục',0);add_field(doc.add_paragraph(),'TOC \\o "1-3" \\h \\z \\u')
    doc.add_page_break();doc.add_heading('Danh sách bảng',0);add_field(doc.add_paragraph(),'TOC \\h \\z \\f B')
    doc.add_page_break();doc.add_heading('Danh sách hình vẽ',0);add_field(doc.add_paragraph(),'TOC \\h \\z \\f F')
    first_chapter=True
    for tag in list(soup.children):
        if not isinstance(tag,Tag):continue
        if tag.name in ['h1','h2','h3']:
            if tag.name=='h1':
                if first_chapter:
                    chapter_sec=doc.add_section(WD_SECTION_START.NEW_PAGE)
                    chapter_sec.left_margin=Cm(3);chapter_sec.right_margin=Cm(2)
                    chapter_sec.top_margin=Cm(2.5);chapter_sec.bottom_margin=Cm(2.5)
                    add_page_number(chapter_sec,start=1)
                    first_chapter=False
                else:doc.add_page_break()
            doc.add_heading(tag.get_text(' ',strip=True),int(tag.name[1]))
        elif tag.name=='p':
            p=add_paragraph(doc,tag,align=WD_ALIGN_PARAGRAPH.CENTER if ('caption' in ' '.join(tag.get('class',[]))) else WD_ALIGN_PARAGRAPH.JUSTIFY)
            if 'table-caption' in tag.get('class',[]):p.paragraph_format.keep_with_next=True
            if 'table-caption' in tag.get('class',[]):add_tc(p,tag.get_text(' ',strip=True).split(' Nguồn:')[0],'B')
            if 'figure-caption' in tag.get('class',[]):add_tc(p,tag.get_text(' ',strip=True).split(' Nguồn:')[0],'F')
        elif tag.name=='table':
            rows=tag.find_all('tr');width=max(len(x.find_all(['td','th'])) for x in rows)
            table=doc.add_table(rows=0,cols=width);table.style='Table Grid';table.alignment=WD_TABLE_ALIGNMENT.CENTER
            for row in rows:
                cells=table.add_row().cells
                for i,cell in enumerate(row.find_all(['td','th'])):
                    cells[i].text=cell.get_text(' ',strip=True)
                    cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
                    for p in cells[i].paragraphs:
                        p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.space_after=Pt(0)
                        for run in p.runs:run.font.size=Pt(10.5)
            table.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        elif tag.name=='p' and tag.img:
            add_paragraph(doc,tag)
        elif tag.name=='ul' or tag.name=='ol':
            for li in tag.find_all('li',recursive=False):add_paragraph(doc,li,style='List Bullet' if tag.name=='ul' else 'List Number')
        elif tag.name=='div' and 'flow' in tag.get('class',[]):doc.add_paragraph(tag.get_text(' ',strip=True))
    # Ensure Word refreshes TOC fields when the file is opened.
    settings=doc.settings.element
    update=OxmlElement('w:updateFields');update.set(qn('w:val'),'true');settings.append(update)
    doc.save(DOCX)


def page_map() -> tuple[dict[str,int],int]:
    doc=pymupdf.open(PDF); raw=MAP.read_text(encoding='utf8');entries=json.loads(raw)
    pages=[p.get_text() for p in doc]
    lines=[[x.strip() for x in t.splitlines()] for t in pages]
    start=next(i for i,t in enumerate(pages) if t.startswith('Chương 1'))
    result={}
    for e in entries:
        title=e['title']
        if e['kind']=='heading' and title.startswith('Chương '):
            m=re.match(r'Chương (\d+)',title);needle='Chương '+m.group(1)
            found=next((i for i in range(start,len(pages)) if pages[i].startswith(needle+'\n')),None)
        else:
            needle=title[:min(32,len(title))]
            found=next((i for i in range(start,len(pages)) if any(line.startswith(needle) for line in lines[i])),None)
        if found is None:
            # Long captions may wrap. Use their number only at the start of a line.
            m=re.match(r'(?:Bảng|Hình) (?:\d+\.\d+|PL\.\d+)',title)
            if m:found=next((i for i in range(start,len(pages)) if any(line.startswith(m.group(0)+'.') for line in lines[i])),None)
        if found is None:print('UNMAPPED',e['key'],title)
        else:result[e['key']]=found-start+1
    return result,start


def update_toc() -> None:
    mapping,start=page_map();entries=json.loads(MAP.read_text(encoding='utf8'))
    for e in entries:e['page']=str(mapping.get(e['key'],'—'))
    soup=rendered_body(clean_source());write_html(soup,entries)
    MAP.write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf8')
    print('TOC_UPDATED',len(mapping),'of',len(entries),'chapter_start',start+1)


def stamp() -> None:
    mapping,start=page_map();doc=pymupdf.open(PDF)
    for i,p in enumerate(doc):
        if i>=3:
            n=i+1 if i<start else i-start+1
            p.insert_text((p.rect.width/2-5,p.rect.height-28),str(n),fontname='Times-Roman',fontsize=10)
    temp=REP/'_stamped_report.pdf';doc.save(temp,garbage=4,deflate=True);doc.close();temp.replace(PDF)
    print('STAMPED',len(pymupdf.open(PDF)),'pages;chapter1',start+1)


def main():
    stage=sys.argv[1] if len(sys.argv)>1 else 'prepare'
    if stage=='prepare':
        make_logo();soup=rendered_body(clean_source());entries=collect_entries(soup)
        MAP.write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf8')
        write_html(soup,entries);make_docx(soup)
        print('PREPARED',len(entries),'entries')
    elif stage=='update-toc':update_toc()
    elif stage=='stamp':stamp()
    else:raise SystemExit(f'Unknown stage: {stage}')


if __name__=='__main__':main()
