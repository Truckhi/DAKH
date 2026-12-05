# Danh mục nguồn cho bảng, hình và kết luận trong báo cáo v2

Phạm vi: `reports/report_draft_v2.md`. Mỗi bảng/hình dưới đây dùng artifact đã lưu hoặc nguồn học thuật đã xác minh; script `reports/make_report_figures.py` chỉ trích xuất PNG trong notebook EDA và vẽ lại MAE từ CSV. Không huấn luyện mô hình khi tạo hình.

## Bảng

| Mã | Chủ đề | Nguồn/cột hoặc cell chính | Phép biên tập |
|---|---|---|---|
| 2.1 | Nghiên cứu liên quan | Tài liệu [1]–[7], chi tiết `reports/reference_verification.md` | Tóm tắt phạm vi từng bài, không gán kết quả ngoài cho dự án. |
| 3.1 | Nguồn raw | `data/raw/`; `outputs/feature_dictionary.csv`, `source_dataset`; notebook 02 mục 3–6 và notebook 04 Leakage Audit | Mô tả vai trò, không thống kê mới. |
| 3.2 | B/P/S/A | `outputs/audit_final_report.md`, group counts; `outputs/feature_dictionary.csv`, `feature_name/formula/notes` | Chọn các phép tính đại diện đúng tên cột. |
| 3.3 | E0–E7 | `outputs/phase7_feature_group_audit.csv`, `experiment_id/feature_groups/n_raw_features/n_final_features` | Chép giá trị đã lưu. |
| 3.4 | Quy mô raw | `outputs/remediation_raw_provenance_checks.csv`, `check/status/observed`; `outputs/feature_dictionary.csv`, `source_dataset` | Tách số hàng nguồn và số mẫu ML; làm rõ writing log không là nguồn predictor hiện tại. |
| 4.1 | EDA | `notebooks/03_eda_FIXED.ipynb`, output ô 3, 5, 7, 12 | Làm tròn theo giá trị hiển thị, không tính từ raw. |
| 4.2 | Baseline | `outputs/baseline_model_results.csv`, `model/mean_MAE/mean_RMSE/mean_R2` | Bốn mô hình thực chạy; mean theo outer fold. |
| 4.3 | Ridge Phase 6 | `outputs/phase6_model_results.csv`, lọc `model=Ridge`, `experiment/mean_*` | Bốn biểu diễn. |
| 4.4 | Bốn mô hình Phase 6 | `outputs/phase6_model_results.csv`, `experiment/model/mean_MAE` | Pivot để so cùng thuật toán qua biểu diễn. |
| 4.5 | Ablation | `outputs/phase7_ablation_results.csv`, `experiment_id/feature_groups/mean_MAE/mean_RMSE/mean_R2/delta_MAE_vs_E0/folds_win_E0/folds_lose_E0`; `outputs/phase7_feature_group_audit.csv`, `n_final_features` | 8 hàng, làm tròn bốn chữ số. |
| 4.6 | Permutation E5 | `outputs/phase8_permutation_summary.csv`, lọc E5, sắp `mean_importance_MAE`, cột `positive_folds` | Năm hàng đầu, không diễn giải nhân quả. |
| 4.7 | Bootstrap | `outputs/phase8_bootstrap_uncertainty.csv`, `candidate/reference/observed_delta_MAE/ci_2_5/ci_97_5/n_bootstrap` | Ba so sánh E5; khoảng điều kiện. |
| 4.8 | Sai số vùng điểm | `outputs/phase8_score_group_error.csv`, `score_group/model/n_students/mean_student_OOF_MAE/mean_signed_error` | E5 và Dummy, nhóm xác định bằng điểm thật sau đánh giá. |
| 4.9 | Audit/remediation | `outputs/remediation_final_comparison.csv`, `status/n_changed_predictions/max_abs_OOF_prediction_difference`; `outputs/remediation_final_status.json`; `outputs/remediation_sequence_summary.json` | Phân biệt PASS số học với NOT VERIFIED end-to-end. |
| PL.1 | Grid inner CV | `notebooks/05_baseline_ml.ipynb`, ô mã 7 `model_specs`; `notebooks/06_improved_ml_comparison.ipynb`, ô mã 6 `grids` | Ghi đủ các cấu hình thực thử, không giả định lưới tích mọi tham số. |
| PL.2 | Fold-safe E0–E7 | `outputs/remediation_final_comparison.csv`, `experiment_id/n_retained_predictors_min/n_retained_predictors_max/n_changed_predictions/n_changed_best_params/max_abs_OOF_prediction_difference/status` | Chép các kiểm tra số học đã lưu; không phải kết quả mới. |

## Hình

| Mã | Tệp được chèn | Nguồn dữ liệu | Cách tạo và thông điệp |
|---|---|---|---|
| 3.1 | Mermaid trong báo cáo | Notebook Phase 2–10 | Sơ đồ tổng hợp quy trình đã thực hiện, không là dữ liệu mới. |
| 4.1 | `reports/figures/eda_score_distribution.png` | `notebooks/03_eda_FIXED.ipynb`, output PNG ô 3 | Trích xuất nguyên ảnh; điểm tập trung vùng cao và có vài điểm thấp. |
| 4.2 | `reports/figures/eda_dialogue_intents.png` | notebook Phase 3, output PNG ô 5 | Trích xuất nguyên ảnh; prompt và nhãn ý định phân bố không đều. |
| 4.3 | `reports/figures/eda_process_actions.png` | notebook Phase 3, output PNG ô 8 | Trích xuất nguyên ảnh; log event rất lệch theo nhóm. |
| 4.4 | `reports/figures/eda_correlations.png` | notebook Phase 3, output PNG đầu ở ô 13 | Trích xuất nguyên ảnh; tương quan điểm đơn biến yếu, predictor có cột tương quan cao. |
| 4.5 | `reports/figures/ablation_mean_mae.png` | `outputs/phase7_ablation_results.csv`, `experiment_id/mean_MAE`; `outputs/baseline_model_results.csv`, Dummy `mean_MAE` | `reports/make_report_figures.py` vẽ điểm quan sát đã lưu, trục tung phóng và ghi rõ trong chú thích. |
| 4.6 | `outputs/phase8_figure_01_top_features.png` | `outputs/phase8_permutation_summary.csv` | Artifact Phase 8; importance cột. |
| 4.7 | `outputs/phase8_figure_03_groups.png` | `outputs/phase8_group_importance.csv`; `outputs/phase8_summary.csv` | Artifact Phase 8; importance nhóm. |
| 4.8 | `outputs/phase8_figure_02_coefficients.png` | `outputs/phase8_coefficient_stability.csv` | Artifact Phase 8; hệ số qua folds. |
| 4.9 | `outputs/phase8_figure_05_bootstrap_dummy.png` | `outputs/phase8_bootstrap_uncertainty.csv` và lượt bootstrap Phase 8 | Artifact Phase 8; histogram E5−Dummy, không tự gán khoảng CI cho chiều cao cột. |
| 4.10 | `outputs/phase8_figure_06_score_groups.png` | `outputs/phase8_score_group_error.csv` | Artifact Phase 8; lỗi theo điểm thật. |
| 4.11 | `outputs/phase8_figure_04_student_delta.png` | `outputs/phase8_student_errors.csv`, `delta_E5_vs_E0` | Artifact Phase 8; phân bố chênh lệch lỗi theo sinh viên. |
| 4.12 | `outputs/phase8_figure_07_fold_deltas.png` | `outputs/phase8_fold_robustness.csv`, `delta_MAE` | Artifact Phase 8; fold ghép chồng lấn, chỉ mô tả. |

## Các kết luận then chốt

| Phát biểu | Bằng chứng trực tiếp | Mức diễn giải |
|---|---|---|
| Dummy có MAE baseline 1,5191 và tốt hơn ba mô hình học trên B | `outputs/baseline_model_results.csv`, `model/mean_MAE` | Kết quả CV nội bộ. |
| E5 có MAE 1,5126 thấp nhất E0–E7, E7 có RMSE thấp nhất | `outputs/phase7_ablation_results.csv`, `experiment_id/mean_MAE/mean_RMSE` | So sánh tám cấu hình Ridge đã chạy, không kiểm định ngoài. |
| E5−Dummy khoảng -0,0065 và CI chứa 0 | `outputs/phase8_bootstrap_uncertainty.csv`, dòng E5/Dummy | Chênh lệch nhỏ, bất định có điều kiện. |
| Tất cả tám cấu hình fold-safe PASS | `outputs/remediation_final_comparison.csv`, `status/n_changed_predictions`; `outputs/remediation_final_validation.md` | Xác nhận số học trên dữ liệu/môi trường đã kiểm tra. |
| Không có early prediction, causal identification hoặc external validation | `outputs/remediation_final_issue_register.csv`, RF-04–RF-06; `outputs/audit_claim_validation.csv` | Giới hạn, không phải kết quả mô hình. |

Vấn đề chứng cứ chưa giải quyết được ghi trong `reports/report_v2_review.md`. Các tham chiếu học thuật [n] được kiểm tra riêng tại `reports/reference_verification.md`.
