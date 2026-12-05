# Phiếu tự rà soát bản nháp báo cáo

Ngày rà soát: 21/11/2026. Đối tượng: `reports/report_draft.md`; danh mục nguồn: `reports/evidence_inventory.md`.

## Đã đối chiếu

- [x] Số người, thang điểm và số predictor đối chiếu `outputs/audit_dataset_integrity.csv`, `outputs/audit_feature_counts.csv`, `outputs/phase7_feature_group_audit.csv`.
- [x] Tất cả MAE/RMSE/R² baseline, Phase 6, E0–E7 lấy từ các cột `mean_MAE/mean_RMSE/mean_R2`; không thay bằng metric OOF gộp (`outputs/audit_metric_recalculation.csv`).
- [x] Dummy được ghi là mốc tham chiếu; Ridge/Random Forest/Gradient Boosting được ghi là mô hình học từ đặc trưng (`outputs/baseline_model_results.csv`).
- [x] E5 chỉ được gọi thấp nhất trong tám cấu hình ablation Ridge; Improved+Controls của Phase 6 được trình bày riêng (`outputs/phase6_model_results.csv`; `outputs/phase7_ablation_results.csv`).
- [x] R² âm, mức giảm MAE nhỏ, ba khoảng bootstrap chứa 0 và nguy cơ selection bias đều được nêu (`outputs/phase8_bootstrap_uncertainty.csv`; `outputs/phase7_ablation_results.csv`).
- [x] Permutation importance được diễn giải là sự phụ thuộc của mô hình, không suy ra nhân quả (`outputs/phase8_permutation_summary.csv`; `outputs/audit_claim_validation.csv`).
- [x] Bài toán được ghi là dự đoán hồi cứu trên toàn nhiệm vụ, không là early prediction (`outputs/remediation_final_issue_register.csv`, RF-05).
- [x] Kiểm định fold-safe 8/8 PASS và 11.000 OOF khớp được phân biệt với Run All raw chưa xác minh (`outputs/remediation_final_validation.md`; `outputs/remediation_final_status.json`).
- [x] Không tuyên bố external validation hoặc tái lập đầu cuối từ raw (`outputs/remediation_final_issue_register.csv`, RF-02, RF-06).
- [x] Các bảng và hình trong bản nháp có số thứ tự, tiêu đề, nguồn và đoạn nhận xét. Hình dùng PNG Phase 8 thực có; sơ đồ pipeline là tổng hợp từ code.
- [x] Bài báo Li và cộng sự được ghi là nguồn dữ liệu FLoRA, không phải nguồn baseline ML. PDF mẫu của người dùng chỉ được dùng tham khảo cấu trúc, không sao chép nội dung.

## Cần người nghiên cứu xác nhận hoặc bổ sung trước khi nộp

- [ ] Điền cơ sở đào tạo, họ tên người thực hiện, giảng viên, địa điểm/năm và lời cảm ơn bằng thông tin chính xác. Không lấy các danh tính này từ PDF mẫu về đề tài khác.
- [ ] Quyết định cách diễn đạt “kết quả học tập”: biến thực đo là **điểm bài đề xuất**, không phải điểm học phần hay năng lực dài hạn.
- [ ] Giải trình phát biểu lịch sử “118 predictor” hoặc loại bỏ khỏi mọi phiên bản nộp; file hiện tại có 128 thô/125 sau lọc (`outputs/remediation_final_issue_register.csv`, RF-03).
- [ ] Nếu có, bổ sung tài liệu xác định timestamp hoàn thành/nộp bài và khóa danh tính độc lập để kiểm tra phạm vi sự kiện (`outputs/remediation_final_issue_register.csv`, RF-04–RF-05).
- [ ] Nếu muốn tuyên bố tái lập đầu cuối, chạy lại Phase 2–8 từ raw trong môi trường package độc lập được khóa; hiện mới có tái lập từ feature CSV với Python hiện tại (`outputs/remediation_final_status.json`).
- [ ] Nếu muốn kết luận về khả năng áp dụng rộng hoặc lợi thế của E5, cần cohort ngoài FLoRA và đánh giá tách khỏi bước chọn E5; hiện chưa có.
- [ ] Xác nhận quy định trích dẫn, định dạng trang bìa và số trang của cơ sở đào tạo khi dàn trang bản nộp. Mục lục Markdown hiện dùng liên kết đề mục, chưa có số trang.

## Chỗ thiếu bằng chứng còn lại

1. Chưa có README và không có `references/report_sample.pdf`; bố cục tham khảo `documents/paper/DACN_NguyenThiThuTrang.pdf` do người dùng chỉ định.
2. Không có timestamp nộp bài trong workbook proposal để xác định sự kiện nào xảy ra sau nộp.
3. Không có khóa định danh độc lập ngoài `user_id` trong log để kiểm tra danh tính ngữ nghĩa.
4. Chưa có kiểm định trên cohort khác và chưa có Run All raw→Phase 8 trong môi trường package độc lập.
5. Khoảng bootstrap là điều kiện trên cấu hình E5 đã chọn; chưa có đánh giá xác nhận độc lập cho lựa chọn này.
