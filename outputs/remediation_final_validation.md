# Xác minh remediation cuối cùng

## Phạm vi và phương pháp

Pipeline Ridge giữ nguyên 275 sinh viên, target `proposal_score`, 25 outer folds trong `cv_fold_assignments.csv`, inner `KFold(5, shuffle=True, random_state=42)`, grid alpha `[0.01, 0.1, 1, 10, 100, 1000]`, nhóm feature B/P/S/A và preprocessing lịch sử. `TrainOnlyFeatureFilter` nằm trong pipeline, nên cả inner và outer fit chỉ dùng X của train. E1/E2/E3/E4/E6 được fit bổ sung; E0/E5/E7 dùng artifact fold-safe Phase 10 đã xác minh. So sánh OOF theo khóa `experiment_id,user_id,repeat,fold`; ngưỡng thay đổi số học là `1e-10`.

## Kết quả E0–E7

| Cấu hình | MAE lịch sử | MAE fold-safe | ΔMAE | Max Δ dự đoán | Dự đoán đổi | Predictor giữ lại | Trạng thái |
|---|---:|---:|---:|---:|---:|---:|---|
| E0 | 1.522919444 | 1.522919444 | 0.00e+00 | 0.00e+00 | 0 | 47 | PASS |
| E1 | 1.515940560 | 1.515940560 | 0.00e+00 | 1.78e-15 | 0 | 86 | PASS |
| E2 | 1.525364035 | 1.525364035 | -4.44e-16 | 1.78e-15 | 0 | 84 | PASS |
| E3 | 1.520595645 | 1.520595645 | 0.00e+00 | 1.78e-15 | 0 | 49 | PASS |
| E4 | 1.518802967 | 1.518802967 | 0.00e+00 | 1.78e-15 | 0 | 123 | PASS |
| E5 | 1.512560259 | 1.512560259 | 0.00e+00 | 0.00e+00 | 0 | 88 | PASS |
| E6 | 1.522304873 | 1.522304873 | -2.22e-16 | 1.78e-15 | 0 | 86 | PASS |
| E7 | 1.515235902 | 1.515235902 | -2.22e-16 | 0.00e+00 | 0 | 125 | PASS |

Tất cả **8/8 PASS**. Tổng cộng 11.000 OOF predictions được căn khóa; **0 dự đoán thay đổi quá 1e-10**, max sai khác 1.776e-15; **0 best alpha thay đổi** và số predictor giữ lại khớp lịch sử ở mọi fold. Thứ hạng MAE: E5, E7, E1, E4, E3, E6, E0, E2. E5 vẫn thấp nhất trong tám cấu hình. Vì vậy bước loại constant/duplicate trước outer CV **không làm thay đổi kết quả số học Phase 7 trong dữ liệu và môi trường đã kiểm tra**. Kết luận này không chứng minh mọi preprocessing tương lai đều an toàn.

## Tái lập từ feature đã xác minh

**PASS trong workspace sạch dùng Python hiện tại.** Chỉ tám CSV đầu vào cần thiết và hai file code được sao vào thư mục tạm; cả tám cấu hình được fit lại từ đầu. 11.000 OOF predictions của lượt chạy độc lập khớp lượt remediation gốc; max sai khác 0.000e+00, 0 dự đoán đổi quá 1e-10. Input SHA-256 ở `remediation_final_clean_input_manifest.csv`; interpreter và phiên bản package ở `remediation_final_clean_environment.json`. Workspace tạm được dọn sau khi kiểm tra.

Đây là **reproduction from verified features**. Package được dùng từ Python hiện tại, chưa phải môi trường có bộ package cài đặt độc lập; mục đó **NOT VERIFIED**.

## Tái lập đầy đủ từ raw data

**NOT VERIFIED** cho Run All Phase 2–8 từ raw workbooks trong môi trường sạch. Phase 10 đã quét 7,542,124 trace events, đối chiếu Process/Dialogue/Annotation/target không có sai lệch, và phát lại 7,542,124 event để kiểm tra 11,275 ô Sequence, 0 sai lệch. Đây là bằng chứng về provenance của các phép tổng hợp đã kiểm tra, chưa thay thế một lần chạy xuyên suốt mọi notebook từ raw.

Không có chứng cứ về join bug trong các kiểm tra đã chạy. Việc `user_id` trong raw log có thực sự thuộc đúng người ngoài hệ thống ghi log không thể xác minh nếu không có khóa danh tính độc lập. File proposal thiếu timestamp hoàn thành, nên không thể xác nhận hay bác bỏ event sau khi nộp bài. Chỉ mô tả dự đoán **hồi cứu từ toàn bộ nhiệm vụ**. Không có external validation.

## Toàn vẹn và việc còn lại

Hash của **69/69** file lịch sử khớp manifest audit (loại notebook 09 tự hash trước khi lưu output thực thi). Không chỉnh sửa Phase 2–10, raw data hoặc kết quả Phase 4–8. Cần giải trình phát biểu 118 predictor vì file hiện tại có 128 raw/125 final. Full raw Run All và môi trường package độc lập vẫn chưa xác minh; không gọi các giới hạn dữ liệu này là lỗi code.

**Quyết định:** Có thể khóa các con số Phase 7 E0–E7 để viết báo cáo về đánh giá nội bộ hồi cứu, kèm các giới hạn trên. Không khẳng định tái lập đầu cuối từ raw, dự đoán sớm, tác động nhân quả hoặc khả năng tổng quát hóa ngoài FLoRA.
