# Danh mục bằng chứng cho bản nháp báo cáo

Tài liệu này ưu tiên artifact đã lưu và kết quả kiểm định cuối cùng. Đường dẫn tính từ gốc dự án. Các trị số MAE/RMSE/R² trong bảng kết quả là **trung bình của 25 outer folds**, không phải metric gộp 1.375 dự đoán OOF. Không chạy lại mô hình khi lập danh mục này.

## Nguồn và phạm vi

| Nội dung | Bằng chứng | Kết luận dùng trong báo cáo |
|---|---|---|
| Bộ dữ liệu | `documents/paper/s41597-026-08054-w_reference.pdf`, tr. 1–2; `data/raw/5.1_dialogue data.xlsx` đến `5.8_annotation_log_cleaned.xlsx`; `data/raw/275_student_ids.csv` | FLoRA, 275 sinh viên trong dữ liệu công bố; hội thoại, log hệ thống, bản đề xuất và điểm, khảo sát. Bài báo giới thiệu bộ dữ liệu, không phải baseline ML của dự án. |
| Đơn vị quan sát và đích | `outputs/features_baseline.csv`, cột `user_id`, `proposal_score`; `outputs/audit_dataset_integrity.csv`, dòng Baseline/Improved | Một sinh viên một dòng, 275 dòng; hồi quy điểm `proposal_score` từ 0 đến 15. |
| Tình trạng tài liệu | Danh sách file gốc; `documents/paper/DACN_NguyenThiThuTrang.pdf` | Không có README hoặc `references/report_sample.pdf`. PDF do người dùng chỉ định là mẫu bố cục về một đề tài khác, không dùng làm nguồn kết quả. |

## Đặc trưng và pipeline

| Nội dung | Bằng chứng | Kết luận |
|---|---|---|
| Nhóm B/P/S/A | `outputs/phase7_feature_group_audit.csv`, `experiment_id`, `feature_groups`, `n_raw_features`, `n_final_features`; `outputs/feature_dictionary.csv`, `feature_group` | B: hội thoại/prompt; P: hành động và thời lượng; S: chuỗi; A: annotation. E0 có 48 raw/47 dùng; E7 có 128 raw/125 dùng. |
| Loại cột | `outputs/audit_feature_counts.csv`, `n_constant`, `n_exact_duplicate`; `outputs/remediation_final_filter_log.csv`, `n_retained` | Improved bỏ 2 cột hằng và 1 cột trùng chính xác; các tổ hợp E0–E7 giữ 47, 86, 84, 49, 123, 88, 86, 125 predictor. |
| Tiền xử lý | `notebooks/05_baseline_ml.ipynb`, ô mã 7; `notebooks/07_ablation_study.ipynb`, ô mã 13; `notebooks/10_audit_remediation.ipynb`, mục 10.1 | Điền thiếu bằng median, lọc zero variance, chuẩn hóa cho Ridge; các bước fit trong train fold. Phase 10 thêm kiểm tra loại hằng/trùng trong train fold. |
| CV và tuning | `notebooks/05_baseline_ml.ipynb`, ô mã 5, 7; `outputs/cv_fold_assignments.csv`, `user_id/repeat/fold`; `outputs/phase8_analysis_config.json` | Outer RepeatedKFold 5×5, seed 42, 25 folds; inner KFold 5, shuffle, seed 42; tối ưu MAE. Grid Ridge alpha 0.01, 0.1, 1, 10, 100, 1000. |
| Mô hình thực chạy | `outputs/baseline_model_results.csv`, `model`; `outputs/phase6_model_results.csv`, `model`; `outputs/phase7_ablation_results.csv`, `experiment_id` | DummyRegressor là mốc; Ridge, Random Forest và Gradient Boosting là mô hình học từ đặc trưng. Ablation E0–E7 giữ Ridge cố định. |

## Kết quả định lượng

| Nguồn, bảng/cột | Giá trị |
|---|---|
| `outputs/baseline_model_results.csv`, `model/mean_MAE/mean_RMSE/mean_R2` | Dummy 1.5191 / 1.9795 / -0.0539; Ridge 1.5229 / 1.9970 / -0.0721; Gradient Boosting 1.5577 / 2.0371 / -0.1235; Random Forest 1.5939 / 2.0656 / -0.1666. |
| `outputs/phase6_model_results.csv`, Ridge theo `experiment` | Baseline 1.5229 / 1.9970 / -0.0721; Baseline+Controls 1.5189 / 2.0038 / -0.0802; Improved 1.5152 / 1.9843 / -0.0623; Improved+Controls 1.5106 / 1.9899 / -0.0687. Controls là phân tích bổ sung, không thuộc E0–E7. |
| `outputs/phase7_ablation_results.csv`, `experiment_id/mean_MAE/mean_RMSE/mean_R2` | E0 1.5229 / 1.9970 / -0.0721; E1 1.5159 / 1.9898 / -0.0664; E2 1.5254 / 1.9913 / -0.0677; E3 1.5206 / 1.9966 / -0.0716; E4 1.5188 / 1.9857 / -0.0639; E5 1.5126 / 1.9884 / -0.0648; E6 1.5223 / 1.9905 / -0.0668; E7 1.5152 / 1.9843 / -0.0623. |
| `outputs/phase7_feature_group_audit.csv`, `experiment_id/feature_groups` | E0 B; E1 B+P; E2 B+S; E3 B+A; E4 B+P+S; E5 B+P+A; E6 B+S+A; E7 B+P+S+A. |
| `outputs/phase7_ablation_results.csv`, `delta_MAE_vs_E0/folds_win_E0` | E5 thấp hơn E0 0.01036 điểm MAE; thắng ở 18/25 folds. Đây là lựa chọn sau khi xem tám cấu hình, dễ có selection bias. |
| `outputs/phase8_permutation_summary.csv`, E5 `feature_name/mean_importance_MAE` | `task_duration_minutes` 0.006440; `annotation_count` 0.003235; `log1p_navigation_count` 0.002890. Permutation chỉ mô tả mức phụ thuộc của mô hình vào cột, không là tác động nhân quả. |
| `outputs/phase8_summary.csv`, `finding=group_importance` | Trong E5: P 0.014642; B 0.008257; A 0.003441 điểm MAE khi hoán vị nhóm. |
| `outputs/phase8_bootstrap_uncertainty.csv`, `observed_delta_MAE/ci_2_5/ci_97_5` | E5−E0: -0.010359, CI 95% [-0.031230; 0.010998]; E5−Dummy: -0.006506, [-0.039486; 0.026499]; E5−E7: -0.002676, [-0.016148; 0.010305]. 2.000 bootstrap ở cấp 275 sinh viên; cả ba khoảng chứa 0. |
| `outputs/phase8_score_group_error.csv`, `score_group/model/mean_student_OOF_MAE` | E5: Low 1.7287 (121), Middle 0.6784 (84), High 2.1398 (70); lỗi không đều giữa các vùng điểm. |

## Audit, remediation và giới hạn

| Nguồn | Kết luận |
|---|---|
| `outputs/audit_final_report.md`; `outputs/audit_metric_recalculation.csv` | Phase 9 đối chiếu khóa OOF, công thức metric và phân biệt trung bình fold với metric OOF gộp. Cảnh báo lọc predictor toàn tập trước CV đã dẫn tới Phase 10. |
| `outputs/remediation_final_validation.md`; `outputs/remediation_final_comparison.csv`, `status/n_changed_predictions/max_abs_OOF_prediction_difference` | Phase 10 xác minh 8/8 cấu hình E0–E7, 11.000 dự đoán căn khóa, 0 thay đổi >1e-10; max sai khác 1.776e-15. Giá trị Phase 7 được giữ cho báo cáo có điều kiện. |
| `outputs/remediation_final_clean_comparison.csv`; `outputs/remediation_final_status.json` | Tái lập từ feature CSV đã kiểm tra trong workspace sạch với Python hiện tại PASS. Môi trường package độc lập và Run All từ raw đến Phase 8 NOT VERIFIED. |
| `outputs/remediation_raw_summary.json`; `outputs/remediation_sequence_summary.json`; `outputs/remediation_final_report.md` | Quét 7.542.124 trace events, kiểm tra 11.275 ô sequence, 0 sai lệch trong các phép đối chiếu đã làm. |
| `outputs/remediation_final_issue_register.csv`, RF-03–RF-06 | Khẳng định lịch sử “118 predictors” chưa khớp artifact hiện có (128 raw/125 dùng); `user_id` chưa xác thực bằng khóa danh tính độc lập; thiếu timestamp hoàn thành; không có external validation. |

**Điểm không nhất quán:** `outputs/audit_final_report.md` và `outputs/remediation_final_report.md` ghi trạng thái NOT READY tại thời điểm Phase 9/đầu Phase 10, trong khi `outputs/remediation_final_validation.md` và `outputs/remediation_final_status.json` xác nhận số liệu Phase 7 E0–E7 đã được kiểm tra fold-safe và có thể dùng với giới hạn. Không diễn giải trạng thái cũ là phủ định kiểm định sau. `phase6_model_results.csv` cho Improved+Controls MAE 1.5106 thấp hơn E5 1.5126, nhưng đó là **không gian thí nghiệm khác** (có controls), không phủ định việc E5 thấp nhất trong tám cấu hình ablation.

`outputs/remediation_raw_summary.json` còn ghi “sequence counts not independently replayed” ở thời điểm quét raw ban đầu. Kiểm tra sau đó trong `outputs/remediation_sequence_summary.json` đã phát lại 7.542.124 sự kiện và đối chiếu 11.275 ô sequence với 0 sai lệch. Hai trạng thái phản ánh hai thời điểm kiểm định khác nhau; báo cáo dùng kết quả kiểm định mới hơn, đồng thời vẫn giữ giới hạn về danh tính và thời điểm nộp bài.
