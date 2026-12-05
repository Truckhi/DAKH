# Rà soát bản báo cáo dự án khoa học v2

Ngày rà soát: 21/11/2026. Bản đầu `reports/report_draft.md` được giữ nguyên; bản mới là `reports/report_draft_v2.md`. Không chạy mô hình, sửa notebook, raw workbooks hoặc output lịch sử để lập báo cáo.

## Phần đã mở rộng

| Chương | Nội dung bổ sung có vai trò trực tiếp |
|---|---|
| 1 | Phân biệt mức dùng GenAI, cách dùng, log và điểm bài; lập luận chọn đề tài, khoảng trống trong phạm vi nghiên cứu, ba câu hỏi và cấu trúc báo cáo. |
| 2 | Công thức hồi quy/Ridge/metric, nguyên lý bốn mô hình thực chạy, feature engineering, nested CV, leakage, importance, bootstrap, bảng công trình liên quan đã xác minh. |
| 3 | Data Preparation, bảng B/P/S/A với phép tính đúng dictionary, tiền xử lý train-only, bốn biểu diễn Phase 6, tám cấu hình E0–E7 và các tầng audit. |
| 4 | EDA có hình từ notebook, kết quả cả bốn thuật toán Phase 6, đồ thị ablation từ CSV, importance/hệ số/robustness/error theo điểm, kiểm định và trả lời từng câu hỏi nghiên cứu. |
| 5 | Tách tổng kết, đóng góp quy trình/biểu diễn/bằng chứng, hạn chế và hướng phát triển chưa thực hiện. |

## Kiểm tra số liệu và diễn giải

- [x] 275 quan sát, target `proposal_score` thang 0–15, 48 B thô, 128 Improved thô, 125 sau lọc, E5 giữ 88 predictor: `outputs/audit_dataset_integrity.csv`, `outputs/audit_feature_counts.csv`, `outputs/phase7_feature_group_audit.csv`.
- [x] Baseline Dummy 1,5191; E5 1,5126; E5 R² -0,0648; E5−Dummy -0,0065 MAE: `outputs/baseline_model_results.csv`, `outputs/phase7_ablation_results.csv`, `outputs/phase8_bootstrap_uncertainty.csv`.
- [x] Số liệu bảng 4.2–4.5 là trung bình **theo 25 outer folds** từ đúng các cột `mean_*`; không thay bằng pooled OOF (`outputs/audit_metric_recalculation.csv`).
- [x] Bảng 4.4 đưa cả Ridge, Random Forest, Gradient Boosting và Dummy ở bốn biểu diễn Phase 6; ablation E0–E7 không có controls.
- [x] Các khoảng bootstrap chính chứa 0; E5 được chọn sau khi xem tám cấu hình. Không gọi E5 là mô hình đã được chứng minh vượt trội.
- [x] Permutation và hệ số Ridge chỉ được diễn giải trong phạm vi mô hình; không suy luận tác động nhân quả.
- [x] 8/8 E0–E7 PASS, 11.000 OOF căn khóa, 0 thay đổi >1e-10 và max sai khác xấp xỉ 1,78e-15 được phân biệt với tái lập raw→Phase 8 chưa xác minh (`outputs/remediation_final_validation.md`).
- [x] Dự đoán được gọi là hồi cứu từ toàn nhiệm vụ, không là early prediction. Không có tuyên bố external validation.
- [x] Bài báo FLoRA [1] được tách khỏi mô hình/kết quả do dự án xây dựng. PDF mẫu không được dùng làm nguồn kết quả hoặc danh tính.
- [x] Báo cáo v2 không đưa phát biểu lịch sử “118 predictor” vào thân bài; vấn đề này chỉ được ghi ở review nội bộ bên dưới.

## Hệ thống minh họa và nguồn

Bản v2 có **16 bảng** (2.1; 3.1–3.4; 4.1–4.9; PL.1–PL.2) và **13 hình** (3.1; 4.1–4.12). Bốn hình EDA là PNG đã lưu trong notebook Phase 3 và được trích xuất nguyên ảnh; một đồ thị MAE được vẽ từ CSV đã lưu; các hình Phase 8 dùng artifact có sẵn. Nguồn và ý nghĩa từng mục ở `reports/figure_table_manifest.md`. Có **8 mục tài liệu tham khảo đã kiểm tra**: bảy bài/công trình khoa học và một mục tài liệu chính thức scikit-learn; metadata và phạm vi ở `reports/reference_verification.md`.

File Markdown v2 có **107.628 byte** và khoảng **15.504 đơn vị tách theo khoảng trắng** theo kiểm tra bằng Python `len(text.split())`. Toàn bộ liên kết ảnh cục bộ trong bản thảo đã được kiểm tra có tệp đích.

## Mâu thuẫn và quyết định biên tập

1. `outputs/audit_final_report.md`/`outputs/remediation_final_report.md` ghi NOT READY ở giai đoạn trước, còn `outputs/remediation_final_validation.md` xác nhận số học E0–E7 sau kiểm định fold-safe. Báo cáo dùng trạng thái muộn hơn **cho Phase 7**, vẫn giữ các giới hạn raw/identity/time/external.
2. `outputs/remediation_raw_summary.json` ghi sequence chưa phát lại ở lần quét ban đầu; `outputs/remediation_sequence_summary.json` xác nhận đã phát lại sau đó. Báo cáo nêu kết quả sau và nguồn tương ứng.
3. Tài liệu lịch sử có phát biểu “118 predictor” nhưng bảng hiện có là 128 thô/125 sau lọc (`outputs/remediation_final_issue_register.csv`, RF-03). Theo yêu cầu, v2 không đưa con số lịch sử vào thân bài. Người nghiên cứu cần sửa các tài liệu nộp khác nếu còn phát biểu ấy.
4. Improved+Controls Phase 6 có MAE 1,5106, thấp hơn E5 1,5126, nhưng là một không gian biểu diễn có controls; báo cáo không gọi E5 tốt nhất toàn dự án, chỉ thấp nhất trong tám cấu hình ablation không controls.

## Việc còn cần xử lý hoặc người nghiên cứu xác nhận

- [x] Đã điền thông tin người nghiên cứu cung cấp: Trần Minh Trúc, mã 24021648, lớp CS4 - K69, Trường Đại học Công Nghệ, PGS. TS. Nguyễn Việt Anh, Hà Nội năm 2026. Không lấy danh tính từ PDF mẫu.
- [ ] Xác nhận quy cách nộp của cơ sở đào tạo: trang bìa, font, giãn dòng, đánh số trang, số trang mục lục, vị trí chú thích bảng/hình và chuẩn IEEE.
- [ ] Xác nhận tên đề tài có thể giữ cụm “kết quả học tập” trong khi biến thực đo là **điểm một bài đề xuất**; báo cáo đã giải thích sự thao tác hóa này.
- [ ] Nếu có chứng cứ độc lập về danh tính `user_id` và timestamp nộp bài, bổ sung kiểm tra nguồn trước khi đổi cách diễn giải temporal.
- [ ] Nếu muốn tuyên bố tái lập đầu cuối, cần Run All Phase 2–8 từ raw trong môi trường package độc lập; hiện chỉ PASS tái lập từ feature CSV đã xác minh.
- [ ] Nếu muốn tuyên bố hiệu quả hoặc áp dụng rộng, cần một cohort ngoài FLoRA và đánh giá không dùng lại tập đã chọn E5.

## Trạng thái xuất bản

Markdown v2 và các tệp chứng cứ đã được tạo. Bản PDF tại `reports/report_draft_v2.pdf` đã xuất bằng Chromium chế độ in A4 từ `reports/report_draft_v2_print.html`, với Times New Roman 13 pt, giãn dòng 1,5 và lề 30 mm trái, 20 mm phải, 25 mm trên/dưới. Kiểm tra bằng `pypdf` cho thấy **50 trang**, khổ khoảng 595 × 842 pt, không có trang trống, có thông tin trang bìa và các phụ lục D–E. Chưa xuất DOCX.
