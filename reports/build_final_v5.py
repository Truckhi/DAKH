"""Build the submission v5 without overwriting v4 or research outputs.

Usage: python reports/build_final_v5.py prepare|update-toc|stamp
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
HTML = REP / 'report_final_v5_print.html'
PDF = REP / 'report_final_v5.pdf'
DOCX = REP / 'report_final_v5.docx'
MAP = REP / '_final_v5_map.json'
LOGO = REP / 'final_layout_logo.png'
MATH_XSL = Path(r'C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL')

ABSTRACT = [
    'Sự phổ biến của trí tuệ nhân tạo tạo sinh (Generative AI) trong học tập đặt ra câu hỏi liệu dấu vết sử dụng công cụ có giúp dự đoán kết quả của người học hay không. Nghiên cứu này xem xét điểm bài đề xuất dự án của sinh viên trong bộ dữ liệu FLoRA. Mục tiêu là đánh giá khả năng dự đoán từ hành vi được ghi nhận trên nền tảng, đồng thời xem các nhóm đặc trưng khác nhau đóng góp như thế nào. Biến đích là điểm bài đề xuất trên thang 0–15; vì đặc trưng được tổng hợp từ toàn bộ nhiệm vụ, bài toán được diễn giải là dự đoán hồi cứu, không phải cảnh báo sớm.',
    'Tập dữ liệu dùng cho mô hình gồm 275 sinh viên, mỗi người một quan sát. Nghiên cứu xây dựng các nhóm đặc trưng: hội thoại và prompt (B), hành động cùng thời lượng trên hệ thống (P), thứ tự chuyển tiếp hành động (S), và chú thích của người học (A). Mô hình mốc DummyRegressor được so với Ridge Regression, Random Forest và Gradient Boosting. Quy trình đánh giá sử dụng năm lần lặp chia năm fold ở vòng ngoài và năm fold ở vòng trong để chọn siêu tham số. Tám cấu hình E0–E7 cùng dùng Ridge để khảo sát ảnh hưởng của các tổ hợp B/P/S/A, nhờ đó khác biệt quan sát được gắn với biểu diễn đặc trưng trong phạm vi một thuật toán cố định.',
    'Ở tập đặc trưng cơ sở, MAE trung bình của DummyRegressor là 1,5191 điểm; Ridge, Random Forest và Gradient Boosting lần lượt đạt 1,5229, 1,5939 và 1,5577 điểm. Trong tám cấu hình nghiên cứu loại bỏ nhóm đặc trưng, E5 gồm B, P và A có MAE thấp nhất là 1,5126 điểm, thấp hơn E0 khoảng 0,0104 điểm và thấp hơn Dummy khoảng 0,0065 điểm. Tuy nhiên, R² trung bình của E5 là −0,0648; khoảng bootstrap 95% cho chênh lệch MAE E5 so với E0 đi từ −0,0312 đến 0,0110 điểm và chứa 0. Lợi thế quan sát được vì vậy rất nhỏ, chưa cho thấy một cải thiện ổn định.',
    'Đề tài xây dựng bốn nhóm đặc trưng hành vi B/P/S/A và quy trình so sánh mô hình có đối chứng trên cùng các phép chia dữ liệu. Kết quả cho thấy việc bổ sung dấu vết hành vi chỉ đem lại thay đổi rất nhỏ về sai số dự đoán trong nhóm sinh viên được nghiên cứu. Các phép kiểm tra độ bất định chưa cho thấy cải thiện ổn định; đóng góp chính là cách đối chiếu có hệ thống các nhóm đặc trưng và giới hạn diễn giải của chúng.'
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
    # Source notes are line-final; a greedy match is needed because some notes
    # contain nested scholarly markers such as [3] before their closing bracket.
    raw = re.sub(r'\[Nguồn[^\n]*\][ \t]*', '', raw)
    raw = re.sub(r'(?m)^\[Nguồn[^\n]*$', '', raw)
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
    # The raw source inserted the provenance table later, although it appears
    # before the feature tables in the final report. Renumber every reference.
    raw = re.sub(r'Bảng 3\.([234])\b', lambda m: {'2':'Bảng 3.TMP2','3':'Bảng 3.TMP3','4':'Bảng 3.TMP4'}[m.group(1)], raw)
    raw = raw.replace('Bảng 3.TMP4','Bảng 3.2').replace('Bảng 3.TMP2','Bảng 3.3').replace('Bảng 3.TMP3','Bảng 3.4')
    raw = re.sub(r'^\[8\].*$', '[8] scikit-learn developers, “User Guide: Linear Models, Cross-validation and Permutation Feature Importance,” scikit-learn 1.9.1 documentation, 2026. [Online]. Available: https://scikit-learn.org/stable/user_guide.html. Truy cập: 21/11/2026.', raw, flags=re.M)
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
    raw = raw.replace('dữ liệu của đề tài lưu cả hai cách và là nguồn kiểm tra nhầm lẫn này.', 'Bảng kiểm tra chỉ số của nghiên cứu đối chiếu hai cách tổng hợp để tránh nhầm lẫn.')
    raw = raw.replace('và lưu dữ liệu của đề tài, bảng đặc trưng cải tiến và bảng biến kiểm soát.', 'để lập bảng đặc trưng cơ sở, bảng đặc trưng cải tiến và bảng biến kiểm soát.')
    raw = raw.replace('dữ liệu của đề tài xác nhận cả Baseline và Improved', 'kiểm tra sau ghép xác nhận cả bộ đặc trưng cơ sở và bộ đặc trưng cải tiến')
    raw = raw.replace('ảnh đã lưu trong output của dữ liệu của đề tài', 'các hình được tạo từ dữ liệu thực nghiệm')
    raw = raw.replace('được định nghĩa trong dữ liệu của đề tài', 'được định nghĩa trong từ điển đặc trưng')
    raw = raw.replace('Trong dữ liệu của đề tài (dòng `dataset=improved`)', 'Trong bộ đặc trưng cải tiến')
    raw = raw.replace('theo dữ liệu của đề tài', 'trong bộ đặc trưng đã kiểm tra')
    raw = raw.replace('(dữ liệu của đề tài)', '(bộ biến kiểm soát)')
    raw = raw.replace('dữ liệu của đề tài ghi Python', 'Tài liệu môi trường thực nghiệm ghi Python')
    raw = raw.replace('dữ liệu của đề tài cho thấy phép loại contribution', 'Phân tích độ nhạy cho thấy việc loại đóng góp')
    raw = raw.replace('Run All', 'chạy lại toàn bộ quy trình')
    raw = raw.replace('workspace sạch', 'môi trường tách biệt')
    raw = raw.replace('NOT VERIFIED', 'chưa được xác minh')
    # Describe the experimental stages as methods, while retaining the
    # documented preprocessing limitation and the scope of its later check.
    raw = raw.replace('Bản Phase 6–8 lịch sử loại cột hằng/trùng theo toàn bộ $X$ trước outer CV, dù không nhìn $y$. Audit Phase 9 đánh dấu đây là cảnh báo vì quyết định giữ cột có thể dùng phân bố của test fold. Phase 10 đưa `TrainOnlyFeatureFilter` vào pipeline và trong `GridSearchCV`, để inner/outer fit chỉ thấy train của bước tương ứng. Kết quả số học E0–E7 không đổi trong lần kiểm tra này, nhưng báo cáo vẫn ghi rõ cách kiểm định thay vì xóa dấu vết của cảnh báo lịch sử.',
        'Trong quy trình ban đầu, cột hằng và cột trùng được loại dựa trên toàn bộ ma trận $X$ trước đánh giá chéo, dù bước này không dùng biến đích $y$. Cách làm có thể để thông tin về phân bố của tập kiểm tra ảnh hưởng đến quyết định giữ cột. Vì vậy, nghiên cứu kiểm tra lại bằng cách đặt bộ lọc đặc trưng trong pipeline và chỉ học quy tắc lọc từ tập huấn luyện ở mỗi vòng đánh giá. Các kết quả số học E0–E7 không thay đổi trong phép kiểm tra này; giới hạn của quy trình ban đầu vẫn được ghi nhận.')
    raw = raw.replace('Phase 5 fit Dummy, Ridge, Random Forest và Gradient Boosting trên B, dùng cùng phân công outer folds; các bước xử lý phụ thuộc dữ liệu train nằm trong pipeline.',
        'Bốn mô hình Dummy, Ridge, Random Forest và Gradient Boosting được đánh giá trên nhóm đặc trưng B với cùng các phép chia dữ liệu ở vòng ngoài; những bước tiền xử lý phụ thuộc dữ liệu được học từ tập huấn luyện trong pipeline.')
    raw = raw.replace('Mỗi thuật toán được fit độc lập trên cùng 25 outer splits; inner grid cố định trước khi xem outer test. Các bảng chỉ số theo fold, dự đoán ngoài mẫu và siêu tham số đã chọn lưu metric theo fold, từng dự đoán held-out và tham số được chọn, cho phép audit phép tổng hợp ở Chương 4.',
        'Mỗi thuật toán được huấn luyện độc lập trên cùng 25 phép chia ở vòng ngoài; lưới siêu tham số ở vòng trong được xác định trước khi đánh giá trên tập kiểm tra. Chỉ số theo từng fold, dự đoán ngoài mẫu và siêu tham số được chọn cho phép đối chiếu cách tổng hợp kết quả ở Chương 4.')
    raw = raw.replace('Phase 6 đối chiếu Baseline, Baseline+Controls, Improved và Improved+Controls với bốn thuật toán trên cùng outer assignments.',
        'Bốn bộ đặc trưng Baseline, Baseline+Controls, Improved và Improved+Controls được đối chiếu với cùng bốn thuật toán và cùng các phép chia dữ liệu ở vòng ngoài.')
    raw = raw.replace('Phase 6 tái dùng assignment của Phase 5 và đối chiếu hàng Baseline để bảo đảm sự khác biệt do bộ biểu diễn chứ không do chia dữ liệu mới.',
        'Các phép chia dữ liệu và kết quả của bộ đặc trưng cơ sở được giữ thống nhất giữa hai lần so sánh, để chênh lệch quan sát được không xuất phát từ cách chia dữ liệu khác nhau.')
    # The methods and results retain the scope of verification in prose.
    methods_audit = '''## 3.11. Kiểm định kỹ thuật

Nghiên cứu đối chiếu số sinh viên, biến đích, số đặc trưng và các chỉ số đánh giá với bảng kết quả đã lưu. Để kiểm tra nguy cơ rò rỉ thông tin khi tiền xử lý, bước lọc cột hằng và trùng được thực hiện riêng trên tập huấn luyện của từng fold, sau đó so sánh dự đoán ngoài mẫu với quy trình ban đầu trên cùng phép chia dữ liệu. Việc đối chiếu thêm các phép đếm và chuyển tiếp hành động với dữ liệu gốc chỉ xác nhận những phép tổng hợp đã kiểm tra; nó chưa tương đương với tái lập toàn bộ quy trình từ dữ liệu gốc trong một môi trường phần mềm độc lập.

Các phép kiểm định giải quyết ba câu hỏi riêng: bảng kết quả có nhất quán không, vị trí đặt bước lọc đặc trưng có làm đổi dự đoán không, và những đặc trưng đã đối chiếu có phù hợp với dữ liệu nguồn không. Khả năng dự đoán tại thời điểm trước khi nộp bài và khả năng chuyển sang một nhóm sinh viên khác vẫn nằm ngoài phạm vi kiểm định này.

'''
    raw = re.sub(r'## 3\.11\..*?(?=# CHƯƠNG 4\.)', methods_audit, raw, flags=re.S)
    results_audit = '''## 4.8. Kiểm định và khả năng tái lập

**Bảng 4.9. Phạm vi và kết quả các phép kiểm định chính.**

| Nội dung | Kết quả | Giới hạn diễn giải |
|---|---|---|
| Lọc đặc trưng trong từng tập huấn luyện | Tám cấu hình E0–E7 cho 11.000 dự đoán ngoài mẫu khớp khóa; không dự đoán nào thay đổi quá 1×10⁻¹⁰. Sai khác lớn nhất là 1,776×10⁻¹⁵. | Xác nhận tính nhất quán số học của các cấu hình đã thử. |
| Lặp lại từ bảng đặc trưng đã xác minh | Các dự đoán ngoài mẫu khớp với lượt kiểm tra trước. | Chỉ xác nhận giai đoạn từ bảng đặc trưng đến kết quả. |
| Đối chiếu dữ liệu nguồn và chuỗi hành động | Đã quét 7.542.124 sự kiện và đối chiếu 11.275 giá trị đặc trưng chuỗi; không ghi nhận sai khác trong phạm vi kiểm tra. | Chưa thay thế một lần tái lập toàn bộ quy trình. |
| Tái lập từ dữ liệu gốc trong môi trường độc lập | Chưa có lần chạy đầu cuối được xác minh. | Không tuyên bố khả năng tái lập đầu cuối. |
| Mốc nộp bài và nhóm sinh viên độc lập | Chưa có căn cứ xác minh đầy đủ. | Chỉ diễn giải dự đoán hồi cứu và đánh giá nội bộ. |

*Nguồn: Kết quả kiểm định của đề tài.*

Việc đặt bước lọc đặc trưng trong tập huấn luyện không làm thay đổi dự đoán ngoài mẫu vượt ngưỡng kiểm tra ở bất kỳ cấu hình E0–E7 nào. Các siêu tham số được chọn và số cột giữ lại cũng không đổi ở các fold. Kết quả này cho phép sử dụng các con số so sánh đã báo cáo trong phạm vi bộ dữ liệu hiện tại, nhưng không chứng minh mô hình sẽ đạt cùng sai số ở sinh viên khác.

Kiểm tra tái lập từ bảng đặc trưng đã xác minh cho kết quả khớp với lượt đối chiếu. Các phép đếm hội thoại, hành động và chú thích được so với dữ liệu nguồn; thứ tự sự kiện cũng được phát lại để kiểm tra đặc trưng chuỗi. Tuy nhiên, chưa có một lần chạy toàn bộ từ dữ liệu gốc trong môi trường phần mềm độc lập. Hơn nữa, bảng điểm bài đề xuất không cung cấp mốc nộp đủ tin cậy để khẳng định mọi dấu vết đầu vào đều có trước kết quả. Vì vậy, nghiên cứu chỉ đánh giá dự đoán hồi cứu trong cùng nhóm sinh viên.

Ba dạng rò rỉ được xem xét riêng. Ma trận đầu vào không chứa điểm bài đề xuất, nội dung bài cuối hoặc khảo sát sau nhiệm vụ. Cảnh báo về bước lọc trên toàn bộ bảng đầu vào đã được kiểm tra lại theo từng fold như nêu trên. Giới hạn thời gian của dấu vết vẫn còn vì chưa xác định được mốc cắt trước nộp bài. Việc giải quyết cảnh báo tiền xử lý không loại bỏ giới hạn này.

'''
    raw = re.sub(r'## 4\.8\..*?(?=## 4\.9\.)', results_audit, raw, flags=re.S)
    # Present long expressions as display equations, preserving their values.
    metrics_intro = ('Với tập kiểm tra gồm $n$ sinh viên, các chỉ số đánh giá được xác định như sau:\n\n'
        '$$MAE=\\frac{1}{n}\\sum_{i=1}^{n}|y_i-\\hat y_i|$$\n\n'
        '$$RMSE=\\sqrt{\\frac{1}{n}\\sum_{i=1}^{n}(y_i-\\hat y_i)^2}$$\n\n'
        '$$R^2=1-\\frac{\\sum_{i=1}^{n}(y_i-\\hat y_i)^2}{\\sum_{i=1}^{n}(y_i-\\bar y)^2}$$\n\nMAE có')
    raw = re.sub(r'(?m)^Với tập kiểm tra có \$n\$ người, .*? MAE có', lambda _: metrics_intro, raw)
    raw = raw.replace('Ridge tối thiểu hóa $\\|y-Xw\\|_2^2+\\alpha\\|w\\|_2^2$; intercept được xử lý riêng.',
        'Ridge tối thiểu hóa hàm mục tiêu:\n\n$$L(w)=\\|y-Xw\\|_2^2+\\alpha\\|w\\|_2^2$$\n\nHệ số chặn được xử lý riêng.')
    raw = raw.replace('giá trị trình bày là $\\overline{MAE}_{fold}=\\frac{1}{25}\\sum_{k=1}^{25}MAE_k$.',
        'giá trị trình bày là trung bình MAE trên 25 outer fold:\n\n$$\\overline{MAE}_{fold}=\\frac{1}{25}\\sum_{k=1}^{25}MAE_k$$')
    raw = raw.replace('$$ Với các test fold', '$$\n\nVới các test fold')
    raw = raw.replace('| PASS |', '| Khớp |')
    raw = re.sub(r'\bPhase (?=\d)', 'giai đoạn ', raw)
    # Submission copy edits. Keep the results and methodological limits intact.
    raw = raw.replace('**Bảng 2.1. Các công trình được xác minh và quan hệ với đề tài.**',
                      '**Bảng 2.1. Tổng hợp các nghiên cứu liên quan đến đề tài.**')
    raw = raw.replace('**Bảng 4.1. Các mô tả EDA được lưu trong notebook giai đoạn 3.**',
                      '**Bảng 4.1. Thống kê mô tả và kết quả phân tích khám phá dữ liệu.**')
    raw = raw.replace('Bảng 3.2. Quy mô và phạm vi kiểm tra nguồn raw.',
                      'Bảng 3.2. Quy mô và phạm vi đối chiếu dữ liệu gốc.')
    raw = raw.replace('Phạm vi đối chiếu với artifact', 'Phạm vi đối chiếu')
    raw = raw.replace('## 3.2. Mô tả dữ liệu FLoRA\n',
                      '## 3.2. Mô tả dữ liệu FLoRA\n\nBộ dữ liệu FLoRA do Li và cộng sự công bố [1] được lưu trữ trên Figshare với DOI https://doi.org/10.6084/m9.figshare.32321499. Nghiên cứu này sử dụng các bảng thành phần được mô tả dưới đây.\n')
    raw = raw.replace('Tệp này cũng ghi `separately_installed_packages=false`. ', '')
    raw = raw.replace('Tài liệu môi trường thực nghiệm ghi Python 3.13.12 cùng NumPy 2.4.3, pandas 3.0.1, scikit-learn 1.9.1 và SciPy 1.17.1 **cho lượt kiểm tra tái lập từ feature CSV**. Repository không chứng minh đó là phiên bản phần mềm khi tạo toàn bộ kết quả lịch sử; báo cáo không gán thông số phần cứng hoặc thời gian chạy mà không có artifact.',
                      'Lượt kiểm tra tái lập từ bảng đặc trưng sử dụng Python 3.13.12, NumPy 2.4.3, pandas 3.0.1, scikit-learn 1.9.1 và SciPy 1.17.1. Các phiên bản này không được xem là bằng chứng về môi trường đã tạo toàn bộ kết quả thực nghiệm trước đó.')
    raw = re.sub(r'\[Bài gốc\]\(https://www\.jmlr\.org/beta/papers/v11/cawley10a\.html\)',
                 '[Online]. Available: https://www.jmlr.org/papers/v11/cawley10a.html', raw)
    raw = raw.replace('*Journal of Machine Learning Research*, vol. 11, pp. 2079–2107, 2010.',
                      '*Journal of Machine Learning Research*, vol. 11, no. 70, pp. 2079–2107, 2010.')
    raw = re.sub(r'^\[8\].*$',
                 '[8] scikit-learn developers, “User Guide,” scikit-learn 1.9.1 documentation, 2026. [Online]. Available: https://scikit-learn.org/1.9/user_guide.html. Truy cập: 21/11/2026.',
                 raw, flags=re.M)
    # The v3 bulk translation left lowercase starts and several English report
    # terms. Preserve identifiers, named algorithms, and technical notation.
    raw = re.sub(r'(?m)^([ \t]*)giai đoạn\b', r'\1Giai đoạn', raw)
    raw = re.sub(r'(?<=[.!?] )giai đoạn\b', 'Giai đoạn', raw)
    raw = raw.replace('Raw workbooks', 'Các bảng dữ liệu gốc')
    raw = raw.replace('Raw workbook', 'Bảng dữ liệu gốc')
    raw = raw.replace('Code giai đoạn', 'Quy trình ở giai đoạn')
    raw = raw.replace('grid giai đoạn', 'lưới tham số ở giai đoạn')
    raw = raw.replace('notebook giai đoạn', 'bước phân tích ở giai đoạn')
    raw = raw.replace('mỗi hàng dictionary trong code', 'mỗi cấu hình đã định trước')
    raw = raw.replace('không có artifact', 'không có bản ghi kiểm chứng')
    raw = raw.replace('metric toàn tập', 'chỉ số tổng hợp')
    raw = raw.replace('test set ngoài cohort', 'tập kiểm tra từ nhóm sinh viên độc lập')
    raw = raw.replace('test folds lặp', 'các tập kiểm tra lặp')
    raw = raw.replace('assignment được lưu', 'phân công fold được lưu')
    raw = raw.replace('Dự đoán OOF và phân công fold được lưu', 'Dự đoán ngoài mẫu và phân công fold được lưu')
    raw = raw.replace('Giai đoạn 4 ghép dữ liệu theo `user_id`, tạo một dòng/sinh viên',
                      'Các nguồn dữ liệu được ghép theo `user_id` thành một dòng cho mỗi sinh viên')
    raw = raw.replace('Giai đoạn 2 đọc các workbook gốc,',
                      'Bước kiểm kê đọc các bảng dữ liệu gốc,')
    raw = raw.replace('Giai đoạn 2 là bước kiểm kê, chưa tạo đặc trưng hoặc huấn luyện mô hình.',
                      'Ở bước này, nghiên cứu chưa tạo đặc trưng hoặc huấn luyện mô hình.')
    raw = raw.replace('Giai đoạn 10 quét lại 7.542.124 hàng trace',
                      'Để kiểm định dữ liệu nguồn, nghiên cứu quét lại 7.542.124 hàng dấu vết')
    setup = '''## 4.1. Thiết lập thực nghiệm

Quy trình đánh giá sử dụng năm lần lặp chia năm fold, tạo 25 tập kiểm tra ở vòng ngoài. Trong mỗi tập huấn luyện của vòng ngoài, phép chia năm fold ở vòng trong được dùng để chọn siêu tham số theo MAE. Cả hai vòng dùng hạt ngẫu nhiên 42. Các phép chia và dự đoán ngoài mẫu được lưu theo định danh sinh viên, lần lặp và số fold để đối chiếu. Do các lần lặp sử dụng chung sinh viên, đây là đánh giá nội bộ chứ không phải kiểm định trên nhóm độc lập.

Ridge được thử với sáu giá trị alpha: 0,01; 0,1; 1; 10; 100; 1000. Random Forest và Gradient Boosting mỗi thuật toán có bốn cấu hình định trước; các tổ hợp siêu tham số cụ thể được ghi ở Bảng PL.1. Chúng không tạo thành lưới đầy đủ từ mọi giá trị riêng lẻ.

Lượt kiểm tra tái lập từ bảng đặc trưng sử dụng Python 3.13.12, NumPy 2.4.3, pandas 3.0.1, scikit-learn 1.9.1 và SciPy 1.17.1. Các phiên bản này không được xem là bằng chứng về môi trường đã tạo toàn bộ kết quả thực nghiệm trước đó. MAE là chỉ tiêu chính để xếp hạng cấu hình; RMSE và R² được báo cùng để xem xét sai số lớn và chất lượng dự đoán tương đối.

'''
    raw = re.sub(r'## 4\.1\..*?(?=## 4\.2\.)', setup, raw, flags=re.S)
    raw = raw.replace('Hình 4.1. Phân bố và boxplot điểm đề xuất.',
                      'Hình 4.1. Phân bố và biểu đồ hộp của điểm bài đề xuất.')
    raw = raw.replace('Hình 4.2. Phân bố số prompt và nhãn ý định.',
                      'Hình 4.2. Phân bố số lượt hỏi và nhãn ý định.')
    raw = raw.replace('Hình 4.3. Phân bố nhóm sự kiện hệ thống.',
                      'Hình 4.3. Tần suất các nhóm sự kiện hệ thống.')
    raw = raw.replace('Số event hệ thống; người có log', 'Số sự kiện hệ thống; người có dữ liệu')
    raw = raw.replace('Event nhiều hơn rất nhiều số đơn vị hồi quy.',
                      'Số sự kiện lớn hơn nhiều số đơn vị quan sát của bài toán hồi quy.')
    for old, new in {
        'figures/eda_score_distribution.png': 'figures/v4/eda_score_distribution.png',
        'figures/eda_dialogue_intents.png': 'figures/v4/eda_dialogue_intents.png',
        'figures/eda_process_actions.png': 'figures/v4/eda_process_actions.png',
        'figures/ablation_mean_mae.png': 'figures/v4/ablation_mean_mae.png',
        '../outputs/phase8_figure_01_top_features.png': 'figures/v4/importance_top_features.png',
        '../outputs/phase8_figure_02_coefficients.png': 'figures/v4/coefficient_stability.png',
        '../outputs/phase8_figure_03_groups.png': 'figures/v4/importance_groups.png',
        '../outputs/phase8_figure_04_student_delta.png': 'figures/v4/student_delta.png',
        '../outputs/phase8_figure_05_bootstrap_dummy.png': 'figures/v4/bootstrap_dummy.png',
        '../outputs/phase8_figure_06_score_groups.png': 'figures/v4/score_groups.png',
        '../outputs/phase8_figure_07_fold_deltas.png': 'figures/v4/fold_deltas.png',
    }.items():
        raw = raw.replace(']('+old+')', ']('+new+')')
    # Integrate the research-gap paragraph into §2.8 before its synthesis table.
    gap = re.search(r'\n### Khoảng trống nghiên cứu và hướng tiếp cận của đề tài\n\n(.*?)(?=\n# CHƯƠNG 3\.)', raw, flags=re.S)
    if not gap: raise ValueError('Research-gap paragraph was not found')
    gap_text = ('Khoảng trống nghiên cứu ở đây là chưa rõ liệu các nhóm P, S và A có giúp dự đoán điểm bài đề xuất tốt hơn nhóm hội thoại B và mốc trung bình trên cùng 275 sinh viên hay không. Đề tài so sánh các nhóm đặc trưng trong một quy trình đánh giá chung, kiểm tra độ bất định và chỉ diễn giải kết quả như dự đoán nội bộ, không như tác động nhân quả của GenAI.')
    raw = raw[:gap.start()] + raw[gap.end():]
    caption_21 = '**Bảng 2.1. Tổng hợp các nghiên cứu liên quan đến đề tài.**'
    raw = raw.replace(caption_21, gap_text + '\n\n' + caption_21, 1)
    for old,new in {
        'repository nghiên cứu hiện tại':'quy trình nghiên cứu của đề tài',
        'artifact riêng':'bộ kết quả và bản ghi kiểm chứng tương ứng',
        'provenance của phép tổng hợp':'nguồn gốc và độ nhất quán của phép tổng hợp',
        'protocol đánh giá nhất quán':'quy trình đánh giá nhất quán',
        'log chi tiết':'dấu vết chi tiết',
        'log viết/tương tác':'nhật ký viết và tương tác',
        'ablation trong báo cáo':'phân tích loại bỏ nhóm đặc trưng trong báo cáo',
        'trace data':'dữ liệu dấu vết',
        'event log':'nhật ký sự kiện',
        'proxy; không':'phép đo thay thế; không',
        'Bài perspective,':'Bài quan điểm,',
        'think-aloud':'suy nghĩ thành lời',
        'selection bias':'thiên lệch do lựa chọn',
        '11.275 giá trị đặc trưng chuỗi':'11.275 giá trị gồm 39 đặc trưng chuỗi và 2 đặc trưng thời gian hoạt động trên mỗi sinh viên',
        '11.275 ô đặc trưng chuỗi':'11.275 giá trị gồm 39 đặc trưng chuỗi và 2 đặc trưng thời gian hoạt động trên mỗi sinh viên',
        '11.275 ô đặc trưng Sequence':'11.275 giá trị gồm 39 đặc trưng Sequence và 2 đặc trưng thời gian hoạt động trên mỗi sinh viên',
        '11.275 ô feature':'11.275 giá trị đặc trưng',
        'Kiểm tra sequence':'Kiểm tra chuỗi hành động',
        'kiểm tra sequence':'kiểm tra chuỗi hành động',
        'các artifact liên quan':'các tệp kết quả liên quan',
    }.items():raw=raw.replace(old,new)
    rq_old = ('**Trả lời RQ1.** Trong Baseline B, không mô hình học nào có MAE trung bình thấp hơn Dummy. Điều đó cho thấy dấu vết hội thoại B trong các thuật toán và tuning đã thử chưa đem lại lợi ích dự đoán rõ ràng so với trung bình train; không chứng minh “hội thoại AI không liên quan đến học tập”. **Trả lời RQ2.** Một số tổ hợp thêm P/A có MAE quan sát thấp hơn E0, E5 thấp nhất trong tám tổ hợp Ridge, còn S không cho cải thiện MAE nhất quán. **Trả lời RQ3.** Phân tích importance xác định cột mô hình dùng, nhưng chênh lệch E5 rất nhỏ và khoảng bootstrap chứa 0; do đó chưa đủ bằng chứng gọi E5 là mô hình hiệu quả hay vượt trội ở quần thể mới.')
    rq_new = ('Trả lời RQ1. Với nhóm đặc trưng hội thoại B, MAE trung bình của Dummy là 1,5191 điểm; Ridge, Random Forest và Gradient Boosting lần lượt là 1,5229, 1,5939 và 1,5577 điểm. Trong các thuật toán và cách chọn siêu tham số đã thử, B chưa giúp giảm sai số so với mốc dự đoán trung bình. Kết quả này không phủ nhận vai trò của hội thoại AI trong học tập.\n\n'
              'Trả lời RQ2. Trong tám tổ hợp Ridge E0–E7, E5 gồm B, P và A có MAE quan sát thấp nhất, 1,5126 điểm, thấp hơn E0 khoảng 0,0104 điểm. Bổ sung S không đem lại cải thiện MAE nhất quán. Mức chênh lệch này nhỏ và chưa đủ để khẳng định một tổ hợp đặc trưng tốt hơn ở nhóm sinh viên mới.\n\n'
              'Trả lời RQ3. Phân tích độ quan trọng bằng hoán vị cho thấy mô hình sử dụng một số đặc trưng hành vi, nhưng không chứng minh quan hệ nhân quả. R² trung bình của E5 là −0,0648 và khoảng bootstrap 95% của chênh lệch MAE E5 so với E0 là [−0,0312; 0,0110], chứa 0. Vì vậy chưa có bằng chứng chắc chắn về lợi thế dự đoán của E5.')
    if rq_old not in raw: raise ValueError('RQ paragraph was not found')
    raw = raw.replace(rq_old,rq_new,1)
    # Preserve published article titles verbatim in the reference list.
    raw = raw.replace('based on dữ liệu dấu vết,”', 'based on trace data,”')
    raw = raw.replace('Cung cấp hội thoại, trace,', 'Cung cấp hội thoại, dấu vết,')
    raw = raw.replace('kết quả ablation E0–E7', 'kết quả phân tích E0–E7')
    raw = raw.replace('“early prediction”', '“dự đoán sớm”')
    raw = raw.replace('trên mỗi sinh viên đã kiểm tra khớp. Đó là',
        'trên mỗi sinh viên đã kiểm tra khớp. Hai cột thời gian là `task_duration_minutes` và `avg_event_gap_seconds`; từ điển đặc trưng xếp chúng vào nhóm `activity_time`, không phải Sequence. Vì vậy số ô đối chiếu là 275 × (39 + 2) = 11.275. Đó là',1)
    raw = raw.replace('figures/v4/','figures/v5/')
    return raw


def rendered_body(raw: str) -> BeautifulSoup:
    formulas: dict[str,str] = {}
    def display_math(m: re.Match) -> str:
        latex=m.group(1)
        try:
            mathml=latex2mathml.converter.convert(latex)
        except Exception as exc:
            raise ValueError(f'Invalid display math: {latex}: {exc}') from exc
        return f'<div class="display-equation" aria-label="{html.escape(latex, quote=True)}">{mathml}</div>'
    raw=re.sub(r'(?m)^\$\$([^\n$]+)\$\$$',display_math,raw)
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
        '<p><img src="figures/v5/process_flow.png" alt="Sơ đồ quy trình nghiên cứu" /></p>', body, flags=re.S)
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
                    p.clear();p.append('Nguồn: Tổng hợp từ các nghiên cứu [1]–[7].')
                elif label.startswith('Bảng 3.1.'):
                    p.clear();p.append('Nguồn: Bộ dữ liệu FLoRA [1] và xử lý của tác giả.')
                elif label.startswith('Bảng 3.3.'):
                    p.clear();p.append('Nguồn: Đặc trưng do tác giả xây dựng từ dữ liệu FLoRA [1].')
        elif re.match(r'^\[[1-8]\] ', s):
            p['class'] = 'reference-entry'
    # Emphasis in running prose was overused in v2. Preserve headings, captions
    # and table headers; remove it from ordinary paragraphs and list items.
    for p in soup.find_all('p'):
        if 'table-caption' not in p.get('class',[]) and 'figure-caption' not in p.get('class',[]):
            for emphasis in p.find_all(['strong','b']):emphasis.unwrap()
    for li in soup.find_all('li'):
        for emphasis in li.find_all(['strong','b']):emphasis.unwrap()
    for table in soup.find_all('table'):
        caption=table.find_previous('p',class_='table-caption')
        table['class'] = ['data-table','keep-together']
        if caption and caption.get_text(' ',strip=True).startswith('Bảng 2.1.'):
            table['class'].append('literature-table')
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
    return cover()+f'''<section class="front abstract"><h1>TÓM TẮT</h1>{para_list(ABSTRACT)}<p class="keywords">Từ khóa: GenAI; FLoRA; phân tích học tập; dự đoán điểm; đánh giá chéo lồng nhau.</p></section>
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
.display-equation {text-align:center;text-indent:0;margin:10pt 0 12pt;break-inside:avoid;page-break-inside:avoid;font-size:13pt}
.display-equation math {display:inline-block;max-width:100%}
.data-table {width:100%;border-collapse:collapse;font-size:11.4pt;line-height:1.2;margin:4pt 0 13pt;table-layout:auto}
.data-table.keep-together {break-inside:avoid;page-break-inside:avoid}
.data-table th,.data-table td {border:.55pt solid #555;padding:4pt 5pt;vertical-align:top;overflow-wrap:normal;word-break:normal;hyphens:none}
.data-table th {font-weight:bold;text-align:center}
.data-table tr {break-inside:avoid;page-break-inside:avoid}
.data-table thead {display:table-header-group}
.literature-table {table-layout:fixed;font-size:10.8pt;line-height:1.18}
.literature-table th:nth-child(1) {width:16%}.literature-table th:nth-child(2) {width:27%}.literature-table th:nth-child(3) {width:32%}.literature-table th:nth-child(4) {width:25%}
.literature-table th,.literature-table td {padding:3.5pt 4pt}
.table-caption {text-indent:0;text-align:center;font-weight:bold;margin:13pt 0 4pt;break-after:avoid}
.figure-caption {text-indent:0;text-align:center;font-size:11.5pt;margin:1pt 0 14pt;break-before:avoid}
.source-note {text-indent:0;font-size:10.5pt;font-style:italic;margin:-8pt 0 13pt}
.reference-entry {text-align:left;text-indent:-7mm;padding-left:7mm;overflow-wrap:anywhere;margin-bottom:9pt}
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
        if title=='TÓM TẮT':doc.add_paragraph('Từ khóa: GenAI; FLoRA; phân tích học tập; dự đoán điểm; đánh giá chéo lồng nhau.')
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
            is_reference='reference-entry' in tag.get('class',[])
            alignment=WD_ALIGN_PARAGRAPH.LEFT if is_reference else (WD_ALIGN_PARAGRAPH.CENTER if ('caption' in ' '.join(tag.get('class',[]))) else WD_ALIGN_PARAGRAPH.JUSTIFY)
            p=add_paragraph(doc,tag,align=alignment)
            if is_reference:
                p.paragraph_format.left_indent=Cm(.7)
                p.paragraph_format.first_line_indent=Cm(-.7)
            if 'table-caption' in tag.get('class',[]):p.paragraph_format.keep_with_next=True
            if 'table-caption' in tag.get('class',[]):add_tc(p,tag.get_text(' ',strip=True).split(' Nguồn:')[0],'B')
            if 'figure-caption' in tag.get('class',[]):add_tc(p,tag.get_text(' ',strip=True).split(' Nguồn:')[0],'F')
        elif tag.name=='table':
            rows=tag.find_all('tr');width=max(len(x.find_all(['td','th'])) for x in rows)
            table=doc.add_table(rows=0,cols=width);table.style='Table Grid';table.alignment=WD_TABLE_ALIGNMENT.CENTER
            if 'literature-table' in tag.get('class',[]):
                table.autofit=False
                for col,w in zip(table.columns,[2.56,4.32,5.12,4.0]):col.width=Cm(w)
            for row_index,row in enumerate(rows):
                word_row=table.add_row()
                word_row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
                cells=word_row.cells
                for i,cell in enumerate(row.find_all(['td','th'])):
                    cells[i].text=cell.get_text(' ',strip=True)
                    cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
                    for p in cells[i].paragraphs:
                        p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.space_after=Pt(0)
                        p.paragraph_format.keep_with_next=row_index<len(rows)-1
                        for run in p.runs:
                            run.font.size=Pt(10.5)
                            run.bold=row_index==0
            table.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        elif tag.name=='div' and 'display-equation' in tag.get('class',[]):
            p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent=Cm(0)
            p.paragraph_format.keep_together=True
            for child in tag.children:add_inline(p,child)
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
