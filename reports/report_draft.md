# BẢN NHÁP BÁO CÁO KHOA HỌC

**Đề tài:** PHÂN TÍCH VÀ DỰ ĐOÁN KẾT QUẢ HỌC TẬP CỦA SINH VIÊN DỰA TRÊN HÀNH VI SỬ DỤNG GENERATIVE AI TRONG QUÁ TRÌNH LÀM BÀI  
**Cơ sở đào tạo:** [Người nghiên cứu bổ sung]  
**Người thực hiện:** [Người nghiên cứu bổ sung]  
**Giảng viên hướng dẫn:** [Người nghiên cứu bổ sung]  
**Địa điểm, năm:** [Người nghiên cứu bổ sung]

> Bản nháp dựa trên artifact hiện có trong repository. Các trường hành chính và thông tin tác giả cần được người nghiên cứu xác nhận. Số liệu dưới đây là kết quả đánh giá nội bộ trên bộ dữ liệu FLoRA, không phải kiểm định ở một nhóm sinh viên độc lập.

## TÓM TẮT

Nghiên cứu xem xét khả năng dự đoán **hồi cứu** điểm bài đề xuất dự án (`proposal_score`) từ dấu vết sử dụng GenAI và hoạt động trên nền tảng FLoRA. Dữ liệu gồm 275 sinh viên, mỗi người một quan sát; điểm nằm trong khoảng 0–15. Các nhóm đặc trưng gồm hội thoại/prompt (B), hành động và thời lượng (P), chuỗi hành động (S), và annotation (A). Nhóm nghiên cứu xây dựng mốc DummyRegressor và so sánh Ridge, Random Forest, Gradient Boosting bằng đánh giá chéo lồng nhau: 5 outer folds lặp 5 lần, inner 5 folds để chọn siêu tham số. Sau đó, tám cấu hình E0–E7 dùng cùng Ridge để khảo sát đóng góp của các nhóm đặc trưng. [Nguồn dữ liệu và phương pháp: `outputs/audit_dataset_integrity.csv`; `notebooks/05_baseline_ml.ipynb`, ô mã 5–7; `outputs/phase7_feature_group_audit.csv`.]

Trong baseline, Dummy có MAE trung bình 1,5191; Ridge 1,5229; Random Forest 1,5939; Gradient Boosting 1,5577. Trong tám cấu hình ablation, E5 (B+P+A, 88 predictor sau lọc) có MAE thấp nhất 1,5126, giảm 0,0104 so với E0 và 0,0065 so với Dummy. Tuy nhiên, R² trung bình của E5 là -0,0648; khoảng bootstrap 95% cho chênh lệch MAE E5−E0 là [-0,0312; 0,0110], chứa 0. Vì vậy, dữ liệu chỉ cho thấy một lợi thế quan sát được rất nhỏ, chưa đủ chứng minh cải thiện ổn định hay khả năng tổng quát hóa. Kiểm định Phase 10 cho thấy kết quả E0–E7 không đổi về mặt số học khi lọc hằng/trùng trong từng train fold; tái lập toàn bộ từ raw đến Phase 8 và kiểm định ngoài dữ liệu FLoRA chưa được xác minh. [Nguồn: `outputs/baseline_model_results.csv`; `outputs/phase7_ablation_results.csv`; `outputs/phase8_bootstrap_uncertainty.csv`; `outputs/remediation_final_validation.md`.]

**Từ khóa:** Generative AI; FLoRA; learning analytics; hồi quy điểm; hành vi học tập; đánh giá chéo lồng nhau.

## LỜI CẢM ƠN

Người thực hiện xin cảm ơn giảng viên hướng dẫn và những cá nhân, đơn vị đã hỗ trợ định hướng nghiên cứu, rà soát phương pháp và công bố bộ dữ liệu FLoRA. [Bổ sung tên và nội dung tri ân đã được người nghiên cứu xác nhận trước khi nộp.]

## MỤC LỤC

- [Chương 1. Giới thiệu](#chương-1-giới-thiệu)
- [Chương 2. Cơ sở lý thuyết và tổng quan nghiên cứu](#chương-2-cơ-sở-lý-thuyết-và-tổng-quan-nghiên-cứu)
- [Chương 3. Phương pháp nghiên cứu](#chương-3-phương-pháp-nghiên-cứu)
- [Chương 4. Thực nghiệm và đánh giá](#chương-4-thực-nghiệm-và-đánh-giá)
- [Chương 5. Kết luận](#chương-5-kết-luận)
- [Tài liệu tham khảo](#tài-liệu-tham-khảo)

## DANH SÁCH BẢNG

1. Bảng 3.1. Nguồn dữ liệu và vai trò trong nghiên cứu.
2. Bảng 3.2. Cấu hình đặc trưng E0–E7.
3. Bảng 4.1. Kết quả các mô hình baseline.
4. Bảng 4.2. Ridge theo biểu diễn ở Phase 6.
5. Bảng 4.3. Kết quả ablation E0–E7.
6. Bảng 4.4. Độ bất định của chênh lệch MAE.
7. Bảng 4.5. Kết quả kiểm định và giới hạn xác minh.

## DANH SÁCH HÌNH VẼ

1. Hình 3.1. Pipeline nghiên cứu (sơ đồ tổng hợp từ code).
2. Hình 4.1. Các đặc trưng có permutation importance cao nhất (artifact Phase 8).
3. Hình 4.2. Permutation importance theo nhóm (artifact Phase 8).
4. Hình 4.3. Phân bố bootstrap của chênh lệch MAE E5−Dummy (artifact Phase 8).

# CHƯƠNG 1. GIỚI THIỆU

## 1.1. Bối cảnh đề tài

GenAI có thể hỗ trợ người học tìm thông tin, đặt câu hỏi, nhận phản hồi và xây dựng sản phẩm học tập. Việc chỉ đếm số lần hỏi chatbot khó mô tả đầy đủ cách người học đọc, viết, quay lại phản hồi hay chú thích tài liệu. Bộ FLoRA ghi nhận đồng thời hội thoại với GenAI, thao tác trên hệ thống và bản đề xuất có điểm đánh giá, tạo điều kiện xem xét các dấu vết đó trong cùng một nhiệm vụ [1]. Nghiên cứu hiện tại sử dụng dữ liệu FLoRA để kiểm tra một câu hỏi hẹp hơn: các đặc trưng hành vi có giúp dự đoán điểm bài đề xuất trong đánh giá nội bộ hay không. Đây là mô hình ML do dự án xây dựng, không phải tái tạo mô hình của bài báo công bố dữ liệu [1].

## 1.2. Phát biểu bài toán

Với sinh viên (i), gọi (x_i) là các đặc trưng tổng hợp từ toàn bộ dấu vết nhiệm vụ và (y_i) là `proposal_score`. Bài toán hồi quy ước lượng (\hat y_i=f(x_i)), đánh giá sai số trên các sinh viên thuộc outer test fold. Dữ liệu có 275 dòng, khóa `user_id`; biến đích có thang 0–15. `user_id` dùng để ghép và chia fold, không đưa vào mô hình. [Nguồn: `outputs/features_baseline.csv`, cột `user_id/proposal_score`; `outputs/audit_dataset_integrity.csv`, dòng Baseline; `notebooks/05_baseline_ml.ipynb`, ô mã 1, 5.]

Vì đặc trưng được tổng hợp từ **toàn bộ nhiệm vụ**, kết quả là dự đoán hồi cứu điểm sản phẩm đã hoàn thành. Không có mốc thời gian hoàn thành trong workbook proposal để khẳng định loại bỏ mọi sự kiện sau lúc nộp; do đó không gọi đây là dự đoán sớm. [Nguồn: `outputs/remediation_final_validation.md`, mục “Tái lập đầy đủ từ raw data”; `outputs/remediation_final_issue_register.csv`, RF-05.]

## 1.3. Các thách thức

Dữ liệu chỉ gồm 275 sinh viên, trong khi tập Improved có 128 predictor thô và 125 predictor sau loại hằng/trùng. Dấu vết thao tác là chỉ báo quan sát được, không trực tiếp đo mức hiểu bài. Các nhóm đặc trưng có thể tương quan; hoán vị từng cột có thể phân tán tầm quan trọng. Tám cấu hình ablation cùng được xem trước khi nêu E5 là tốt nhất, nên kết quả lựa chọn có nguy cơ thiên lệch. [Nguồn: `outputs/audit_feature_counts.csv`, dòng Improved; `notebooks/08_interpretation_robustness.ipynb`, mục 8.3, 8.35; `outputs/audit_claim_validation.csv`.]

## 1.4. Mục tiêu và câu hỏi nghiên cứu

Mục tiêu là mô tả dữ liệu, xây mốc dự đoán, kiểm tra việc thêm đặc trưng quá trình/chuỗi/chú thích, và đánh giá độ vững của chênh lệch sai số. Ba câu hỏi cụ thể:

1. Các thuật toán học từ đặc trưng B có vượt mốc Dummy trong đánh giá nội bộ không?
2. Khi giữ Ridge cố định, những tổ hợp B/P/S/A nào có MAE quan sát được thấp hơn E0?
3. Các chênh lệch nhỏ và tín hiệu importance có vững đến mức nào, và có thể diễn giải đến đâu?

## 1.5. Nội dung nghiên cứu

Dự án đã thực hiện kiểm tra dữ liệu (Phase 2), EDA (Phase 3), xây đặc trưng (Phase 4), baseline (Phase 5), so sánh biểu diễn (Phase 6), ablation (Phase 7), phân tích importance/robustness (Phase 8), audit (Phase 9), và remediation (Phase 10). [Nguồn: `notebooks/02_data_preparation.ipynb` đến `notebooks/10_audit_remediation.ipynb`; `outputs/audit_final_report.md`; `outputs/remediation_final_validation.md`.]

## 1.6. Phạm vi nghiên cứu

Kết luận giới hạn ở điểm bài đề xuất trên 275 người trong bộ FLoRA và các phép đánh giá chéo nội bộ. Không đo tác động nhân quả của GenAI, không đánh giá điểm học phần hay kết quả học tập dài hạn, không có nhóm ngoài FLoRA để kiểm tra khả năng chuyển giao. [Nguồn: `documents/paper/s41597-026-08054-w_reference.pdf`, tr. 2; `outputs/remediation_final_issue_register.csv`, RF-06.]

# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ TỔNG QUAN NGHIÊN CỨU

## 2.1. Generative AI trong giáo dục

Trong bối cảnh FLoRA, GenAI được dùng qua chatbot tích hợp để hỗ trợ sinh viên phát triển đề xuất dự án khoa học dữ liệu. Bài báo mô tả bộ dữ liệu ghi lại hội thoại cùng các hoạt động đọc, ghi chú và viết; các quan sát này phù hợp để nghiên cứu cách người học sử dụng công cụ trong một nhiệm vụ giải quyết vấn đề thông tin [1]. Việc có điểm của sản phẩm cuối cho phép nghiên cứu mối liên hệ dự đoán giữa dấu vết và điểm, nhưng không tách riêng hiệu ứng của GenAI khỏi năng lực sẵn có hay bối cảnh nhiệm vụ.

## 2.2. Learning analytics và hành vi học tập

Learning analytics dùng dấu vết số để mô tả hoạt động học. Trong dự án này, một prompt, lượt phản hồi, hành động đọc, viết, chuyển trang hoặc annotation được tổng hợp ở cấp sinh viên. Số lượng và tỷ lệ hành động phản ánh **hoạt động được ghi log**, không phải toàn bộ quá trình nhận thức. Cùng một mẫu thao tác có thể tương ứng với nhiều chiến lược khác nhau; vì vậy phần diễn giải chỉ nói về đặc trưng đo được. [Nguồn: `outputs/feature_dictionary.csv`, cột `feature_group/source_dataset/aggregation`; `notebooks/04_feature_engineering.ipynb`, mục 4.3–4.11.]

## 2.3. Bài toán Regression

Biến đích liên tục trên thang 0–15, nên dự án dùng hồi quy. Với tập kiểm tra có (n) người, (MAE=n^{-1}\sum_i|y_i-\hat y_i|); (RMSE=\sqrt{n^{-1}\sum_i(y_i-\hat y_i)^2}); (R^2=1-\sum_i(y_i-\hat y_i)^2/\sum_i(y_i-\bar y)^2). MAE có cùng đơn vị điểm; RMSE nhấn mạnh sai số lớn; R² âm nghĩa mô hình có thể kém hơn dự đoán trung bình trên test fold theo tiêu chí bình phương. Dự án báo **trung bình metric từng fold**; không tráo với metric tính một lần trên tất cả OOF. [Nguồn triển khai: `notebooks/05_baseline_ml.ipynb`, ô mã 8–9; `outputs/audit_metric_recalculation.csv`.]

## 2.4. Các mô hình Machine Learning sử dụng

DummyRegressor dự đoán theo trung bình train fold, là mốc tham chiếu không học từ hành vi. Ridge là hồi quy tuyến tính có phạt L2, phù hợp làm mô hình cố định để so sánh tập đặc trưng. Random Forest và Gradient Boosting là hai thuật toán cây được chạy trong baseline và Phase 6. Việc chọn Ridge cho ablation giữ thuật toán không đổi để xem khác biệt giữa biểu diễn; nó không hàm ý Ridge tốt hơn Dummy trong baseline. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô mã 7, 10; `notebooks/07_ablation_study.ipynb`, mục 7.1, ô mã 13.]

## 2.5. Feature Engineering và Sequence Analysis

Nhóm B chứa số prompt, độ dài prompt, ý định và kiểu phản hồi, cùng thời lượng hội thoại; P chứa tần suất hành động hệ thống, tỷ lệ, thời lượng và khoảng cách thời gian; S gồm tóm tắt chuỗi và chuyển tiếp bigram/trigram; A gồm số annotation và chỉ báo có annotation. Ở cấu hình đầy đủ, số cột thô theo B/P/S/A là 48/39/39/2. Phase 4 loại biến đích và các trường sau nhiệm vụ khỏi tập predictor. [Nguồn: `outputs/audit_final_report.md`, mục “Data and features”; `outputs/phase7_feature_group_audit.csv`; `notebooks/04_feature_engineering.ipynb`, mục Leakage Audit.]

## 2.6. Các phương pháp đánh giá mô hình

Outer RepeatedKFold 5×5 cho 25 lần đánh giá trên phần giữ lại; mỗi sinh viên được dự đoán một lần trong mỗi repeat. Inner KFold 5 chọn siêu tham số bằng MAE trên dữ liệu train của outer fold. Các cặp E5−E0 hoặc E5−Dummy được so trên cùng phân công fold. Vì outer folds lặp chồng lấn, 25 chênh lệch không được xem là 25 mẫu độc lập để suy ra kiểm định t đơn giản. Bootstrap ở cấp sinh viên giữ toàn bộ năm sai số OOF của mỗi người, nhưng khoảng của E5 vẫn có điều kiện trên bước chọn E5 từ tám cấu hình. [Nguồn: `outputs/cv_fold_assignments.csv`; `notebooks/07_ablation_study.ipynb`, mục 7.10–7.11; `notebooks/08_interpretation_robustness.ipynb`, mục 8.18–8.26.]

## 2.7. Bộ dữ liệu FLoRA và nghiên cứu liên quan

Li và cộng sự [1] công bố bộ dữ liệu FLoRA với 275 sinh viên, gồm hội thoại GenAI, log viết/tương tác, bài đề xuất có điểm do người đánh giá và khảo sát. Công trình [1] là **bài báo dữ liệu**; kết quả MAE, RMSE và ablation trong báo cáo này do repository nghiên cứu hiện tại tạo ra. Phạm vi người học, nhiệm vụ và nền tảng của bộ dữ liệu khiến kết luận chỉ mang tính nội bộ; không suy rộng sang mọi môn học hoặc mọi cách sử dụng GenAI.

# CHƯƠNG 3. PHƯƠNG PHÁP NGHIÊN CỨU

## 3.1. Tổng quan pipeline nghiên cứu

```mermaid
flowchart LR
    A[Raw FLoRA: hội thoại, trace, proposal, khảo sát] --> B[Kiểm tra ID, đích và nguồn]
    B --> C[EDA và tạo B/P/S/A ở cấp sinh viên]
    C --> D[Outer CV 5 fold x 5 repeat]
    D --> E[Trong train: điền thiếu, lọc, chuẩn hóa, inner CV]
    E --> F[Dự đoán outer test]
    F --> G[MAE, RMSE, R²; ablation; importance; bootstrap]
    G --> H[Audit và kiểm định fold-safe]
```

**Hình 3.1.** Pipeline nghiên cứu. Nguồn: tổng hợp từ `notebooks/02_data_preparation.ipynb` đến `10_audit_remediation.ipynb`; sơ đồ mô tả luồng đã thực hiện, không biểu thị một lần Run All từ raw đã được xác minh.

## 3.2. Nguồn dữ liệu và chuẩn bị dữ liệu

**Bảng 3.1. Nguồn dữ liệu và vai trò.**

| Nguồn | Vai trò trong nghiên cứu |
|---|---|
| `5.1_dialogue data.xlsx` | Hội thoại/prompt và phản hồi cho B. |
| `5.2_system_interaction_trace_data_1.xlsx`, `_2.xlsx`; `5.3_writing_log.xlsx` | Dấu vết hành động, thời gian và chuỗi cho P/S. |
| `5.4_proposal_and_score.xlsx` | Điểm `proposal_score` làm biến đích. |
| `5.5_pre-task_biographic_survey.xlsx`, `5.6_pre-prio_knowledge_survey.xlsx` | Biến kiểm soát trước nhiệm vụ trong Phase 6. |
| `5.8_annotation_log_cleaned.xlsx` | Đặc trưng A. |
| `5.7_post-experience_using_platform_survey.xlsx` | Có trong raw nhưng không dùng làm predictor vì thu sau nhiệm vụ. |

*Nguồn bảng:* `data/raw/`; `outputs/feature_dictionary.csv`, cột `source_dataset`; `notebooks/02_data_preparation.ipynb`, mục 3–6; `notebooks/04_feature_engineering.ipynb`, mục Leakage Audit. Tên workbook viết rút gọn; đường dẫn đầy đủ dưới `data/raw/`.

Phase 4 ghép dữ liệu theo `user_id`, tạo một dòng/sinh viên và lưu `outputs/features_baseline.csv`, `features_improved.csv`, `features_controls.csv`. Hai bảng hành vi có cùng 275 ID và điểm; Phase 9 kiểm tra không thiếu target, không có ID trùng. Trong Baseline có 48 predictor thô và 47 sau bỏ trùng; Improved có 128 thô, 2 hằng, 1 trùng, còn 125. Bảng controls có 6 predictor và không chứa target. [Nguồn: `outputs/audit_dataset_integrity.csv`; `outputs/audit_feature_counts.csv`.]

## 3.3. Exploratory Data Analysis

Phase 3 quan sát phân bố điểm, hội thoại, hành vi hệ thống và khảo sát trước nhiệm vụ; chưa fit mô hình. Điểm có trung bình 11,812, trung vị 12,0, độ lệch chuẩn 1,991, khoảng 0–15; các điểm thấp như 0, 3,5, 5,0 vẫn được giữ. Phân tích nhóm điểm và tương quan trong notebook mang tính mô tả. [Nguồn: `notebooks/03_eda_FIXED.ipynb`, mục 3.1–3.5; `notebooks/05_baseline_ml.ipynb`, ô Markdown 20; `outputs/audit_dataset_integrity.csv`, `target_min/target_max`.]

## 3.4. Feature Engineering

Đặc trưng B tổng hợp nội dung và số lượt hội thoại. P tổng hợp hành động đọc, viết, hỏi và các tỷ lệ/thời lượng; S mã hóa sự chuyển tiếp giữa các hành động và một số tóm tắt chuỗi; A tổng hợp annotation. Các phép đếm, tỷ lệ và log1p được định nghĩa trong `outputs/feature_dictionary.csv` thay vì suy diễn từ tên cột. Phase 4 loại cột rubric, văn bản bài làm, survey sau trải nghiệm và ID khỏi predictor. [Nguồn: `notebooks/04_feature_engineering.ipynb`, mục 4.3–4.17; `outputs/feature_dictionary.csv`.]

## 3.5. Baseline Machine Learning

Phase 5 fit Dummy, Ridge, Random Forest và Gradient Boosting trên B, dùng cùng phân công outer folds; các bước xử lý phụ thuộc dữ liệu train nằm trong pipeline. Kết quả báo trung bình và độ lệch chuẩn fold, với MAE làm chỉ tiêu chính. Dummy được trình bày riêng là mốc đơn giản, dù nó đạt MAE thấp hơn các mô hình học từ B. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô mã 5, 7–10; `outputs/baseline_model_results.csv`.]

## 3.6. Improved Machine Learning

Phase 6 đối chiếu Baseline, Baseline+Controls, Improved và Improved+Controls với bốn thuật toán trên cùng outer assignments. Bổ sung controls là so sánh riêng, không là thành phần của ablation B/P/S/A. Các kết quả Improved cho Ridge chỉ gợi ý cải thiện rất nhỏ; không suy ra đóng góp nhân quả của bất kỳ nhóm hành vi nào. [Nguồn: `outputs/phase6_model_results.csv`; `notebooks/06_improved_ml_comparison.ipynb`, mục 6.1, 6.9–6.11.]

## 3.7. Ablation Study

**Bảng 3.2. Tám cấu hình Ridge và số predictor sau lọc.**

| Mã | Nhóm | Predictor thô | Predictor dùng |
|---|---|---:|---:|
| E0 | B | 48 | 47 |
| E1 | B+P | 87 | 86 |
| E2 | B+S | 87 | 84 |
| E3 | B+A | 50 | 49 |
| E4 | B+P+S | 126 | 123 |
| E5 | B+P+A | 89 | 88 |
| E6 | B+S+A | 89 | 86 |
| E7 | B+P+S+A | 128 | 125 |

*Nguồn bảng:* `outputs/phase7_feature_group_audit.csv`, cột `experiment_id/feature_groups/n_raw_features/n_final_features`. Các cột được thống kê theo artifact lịch sử; Phase 10 xác nhận số predictor giữ lại giống nhau ở mọi outer fold cho E0–E7 (`outputs/remediation_final_comparison.csv`).

## 3.8. Model Interpretation và Robustness

Phase 8 tái fit Ridge E0/E5/E7 trên outer train folds, kiểm tra dự đoán khớp Phase 7 rồi mới tính permutation importance trên outer test (10 hoán vị), hệ số Ridge đã chuẩn hóa, chênh lệch ghép theo fold và sinh viên, phân tích theo vùng điểm và bootstrap 2.000 lần ở cấp sinh viên. Các phép này mô tả mô hình và độ bất định có điều kiện, không chứng minh biến hành vi tác động đến điểm. [Nguồn: `notebooks/08_interpretation_robustness.ipynb`, mục 8.5–8.26; `outputs/phase8_analysis_config.json`.]

## 3.9. Quy trình kiểm định và khả năng tái lập

Phase 9 rà soát bảng dữ liệu, leakage, CV, phép tính metric và claim. Phase 10 đưa lọc hằng/trùng vào train fold, căn khóa 11.000 dự đoán E0–E7 so với bản lịch sử, rồi tái lập từ feature CSV đã xác minh trong workspace sạch dùng Python hiện tại. Quét raw và phát lại thứ tự sự kiện cung cấp bằng chứng về các phép tổng hợp đã kiểm tra; chưa tương đương Run All toàn pipeline từ raw. [Nguồn: `outputs/audit_final_report.md`; `outputs/remediation_final_validation.md`; `outputs/remediation_final_status.json`.]

# CHƯƠNG 4. THỰC NGHIỆM VÀ ĐÁNH GIÁ

## 4.1. Thiết lập thực nghiệm

Tất cả các bảng metric chính dùng 25 outer folds từ RepeatedKFold 5×5, `random_state=42`; mỗi outer train fold dùng inner KFold 5, shuffle và `random_state=42` để chọn cấu hình theo MAE. Ridge thử alpha 0,01; 0,1; 1; 10; 100; 1000. Dự đoán OOF và assignment được lưu theo `user_id`, `repeat`, `fold`. Đây là đánh giá nội bộ với các test folds lặp, không phải test set ngoài cohort. [Nguồn: `outputs/cv_fold_assignments.csv`; `outputs/phase8_analysis_config.json`; `notebooks/05_baseline_ml.ipynb`, ô mã 5, 7.]

## 4.2. Kết quả khám phá dữ liệu

Trên 275 người, `proposal_score` trải từ 0 đến 15, trung bình 11,812 và trung vị 12,0. Phân tích sai số Phase 8 theo ba vùng điểm cho thấy 121 người nhóm Low, 84 người Middle, 70 người High theo ngưỡng 11,5 và 13,0. Các nhóm này được xác định bằng điểm thật để phân tích sau đánh giá, không phải input mô hình. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô Markdown 20; `outputs/phase8_score_group_error.csv`, `n_students/lower_tertile_cut/upper_tertile_cut`.]

## 4.3. Kết quả Baseline

**Bảng 4.1. Kết quả 25 outer folds trên B (đơn vị MAE/RMSE: điểm).**

| Mô hình | MAE | RMSE | R² |
|---|---:|---:|---:|
| DummyRegressor | 1,5191 | 1,9795 | -0,0539 |
| Ridge | 1,5229 | 1,9970 | -0,0721 |
| Gradient Boosting | 1,5577 | 2,0371 | -0,1235 |
| Random Forest | 1,5939 | 2,0656 | -0,1666 |

*Nguồn bảng:* `outputs/baseline_model_results.csv`, cột `model/mean_MAE/mean_RMSE/mean_R2`. Dummy có MAE nhỏ nhất trong bốn hàng; không thể kết luận các đặc trưng B đã tạo lợi thế dự đoán so với mốc đơn giản. Ridge tiếp tục được dùng làm thuật toán học cố định cho câu hỏi so sánh biểu diễn. Các R² âm củng cố việc hiệu quả dự đoán vẫn yếu.

## 4.4. Kết quả Improved

**Bảng 4.2. Ridge trong bốn biểu diễn Phase 6.**

| Biểu diễn | MAE | RMSE | R² |
|---|---:|---:|---:|
| Baseline | 1,5229 | 1,9970 | -0,0721 |
| Baseline+Controls | 1,5189 | 2,0038 | -0,0802 |
| Improved | 1,5152 | 1,9843 | -0,0623 |
| Improved+Controls | 1,5106 | 1,9899 | -0,0687 |

*Nguồn bảng:* `outputs/phase6_model_results.csv`, lọc `model=Ridge`, cột `experiment/mean_MAE/mean_RMSE/mean_R2`. Improved+Controls có MAE nhỏ nhất trong bảng này, nhưng RMSE và R² không đồng thời tốt nhất. Bảng 4.2 không dùng để chọn E5; E5 thuộc không gian tám cấu hình không có controls ở Phase 7.

## 4.5. Kết quả Ablation E0–E7

**Bảng 4.3. Ridge theo nhóm đặc trưng (trung bình 25 outer folds).**

| Mã | Nhóm | MAE | RMSE | R² | ΔMAE so E0 | Folds thắng E0 |
|---|---|---:|---:|---:|---:|---:|
| E0 | B | 1,5229 | 1,9970 | -0,0721 | 0,0000 | — |
| E1 | B+P | 1,5159 | 1,9898 | -0,0664 | -0,0070 | 17/25 |
| E2 | B+S | 1,5254 | 1,9913 | -0,0677 | +0,0024 | 10/25 |
| E3 | B+A | 1,5206 | 1,9966 | -0,0716 | -0,0023 | 20/25 |
| E4 | B+P+S | 1,5188 | 1,9857 | -0,0639 | -0,0041 | 13/25 |
| E5 | B+P+A | 1,5126 | 1,9884 | -0,0648 | -0,0104 | 18/25 |
| E6 | B+S+A | 1,5223 | 1,9905 | -0,0668 | -0,0006 | 11/25 |
| E7 | B+P+S+A | 1,5152 | 1,9843 | -0,0623 | -0,0077 | 14/25 |

*Nguồn bảng:* `outputs/phase7_ablation_results.csv`, cột `experiment_id/feature_groups/mean_MAE/mean_RMSE/mean_R2/delta_MAE_vs_E0/folds_win_E0`. Số liệu làm tròn bốn chữ số thập phân. E5 có MAE thấp nhất trong **tám cấu hình này**; E7 có RMSE thấp nhất trong bảng. E2 cho thấy việc chỉ thêm S vào B làm MAE cao hơn. Không có bằng chứng về lợi ích tăng thêm ổn định của S. Mọi R² trung bình vẫn âm, và E5 được chọn sau khi xem nhiều cấu hình; “thấp nhất đã quan sát” không đồng nghĩa với vượt trội đã được chứng minh.

## 4.6. Importance và robustness

Trong E5, ba đặc trưng có mean permutation importance lớn nhất là `task_duration_minutes` (0,006440), `annotation_count` (0,003235) và `log1p_navigation_count` (0,002890) điểm MAE. Hoán vị cả nhóm làm MAE E5 tăng trung bình 0,014642 với P, 0,008257 với B và 0,003441 với A. Các giá trị nhỏ, chịu ảnh hưởng tương quan giữa predictor và cấu hình mô hình. [Nguồn: `outputs/phase8_permutation_summary.csv`, E5, `mean_importance_MAE`; `outputs/phase8_summary.csv`, `finding=group_importance`.]

![Hình 4.1. Các đặc trưng có permutation importance cao nhất.](../outputs/phase8_figure_01_top_features.png)

*Hình 4.1.* Nguồn: `outputs/phase8_figure_01_top_features.png`, tạo từ kết quả Phase 8. Trục importance biểu thị thay đổi MAE khi hoán vị trên outer test; không là hệ số nhân quả.

![Hình 4.2. Permutation importance theo nhóm.](../outputs/phase8_figure_03_groups.png)

*Hình 4.2.* Nguồn: `outputs/phase8_figure_03_groups.png`; bảng số tương ứng ở `outputs/phase8_group_importance.csv`. Nhóm P có importance quan sát cao hơn B và A trong E5, nhưng kết quả phụ thuộc cách nhóm và tương quan giữa các cột.

**Bảng 4.4. Bootstrap 2.000 lần ở cấp 275 sinh viên cho ΔMAE (ứng viên − đối chứng).**

| So sánh | ΔMAE quan sát | Khoảng percentile 95% |
|---|---:|---:|
| E5 − E0 | -0,01036 | [-0,03123; 0,01100] |
| E5 − Dummy | -0,00651 | [-0,03949; 0,02650] |
| E5 − E7 | -0,00268 | [-0,01615; 0,01030] |

*Nguồn bảng:* `outputs/phase8_bootstrap_uncertainty.csv`, `candidate/reference/observed_delta_MAE/ci_2_5/ci_97_5/n_students/n_bootstrap`. Cả ba khoảng chứa 0. Đây là bất định có điều kiện trên cohort, các mô hình đã fit và việc chọn E5 sau khi xem các cấu hình; không phải kiểm định xác nhận độc lập.

![Hình 4.3. Phân bố bootstrap của chênh lệch MAE E5−Dummy.](../outputs/phase8_figure_05_bootstrap_dummy.png)

*Hình 4.3.* Nguồn: `outputs/phase8_figure_05_bootstrap_dummy.png`; khoảng percentile tương ứng ở `outputs/phase8_bootstrap_uncertainty.csv`. Biểu đồ cho thấy phân bố resample của E5−Dummy, vạch đỏ là chênh lệch quan sát và vạch đen là 0.

Phân tích theo nhóm điểm cho E5 cho thấy MAE trung bình sinh viên ở Low là 1,7287, Middle 0,6784, High 2,1398. Sai số cao ở vùng cực trị gợi ý dự đoán co về vùng giữa; đây là mô tả lỗi, không là kiểm định phân nhóm công bằng. [Nguồn: `outputs/phase8_score_group_error.csv`, E5, `n_students/mean_student_OOF_MAE/mean_signed_error`.]

## 4.7. Kết quả audit/remediation

**Bảng 4.5. Tình trạng kiểm định chính.**

| Nội dung | Kết quả đã lưu | Cách dùng trong báo cáo |
|---|---|---|
| Lọc hằng/trùng trong train fold, E0–E7 | 8/8 PASS; 11.000 OOF khớp khóa, 0 dự đoán đổi >1e-10; max sai khác 1,776e-15 | Có thể dùng bảng Phase 7 với giới hạn. |
| Tái lập từ feature CSV đã xác minh | PASS trong workspace sạch với Python hiện tại | Chỉ khẳng định phạm vi này. |
| Quét raw và kiểm tra sequence | 7.542.124 trace events; 11.275 ô sequence kiểm tra, 0 sai lệch | Bằng chứng cho phép tổng hợp đã đối chiếu. |
| Run All từ raw đến Phase 8; môi trường package độc lập | NOT VERIFIED | Không khẳng định tái lập đầu cuối. |
| Khóa danh tính độc lập; timestamp nộp bài; external cohort | Chưa có bằng chứng xác minh | Giữ diễn giải hồi cứu và nội bộ. |

*Nguồn bảng:* `outputs/remediation_final_validation.md`; `outputs/remediation_final_comparison.csv`, `status/n_changed_predictions/max_abs_OOF_prediction_difference`; `outputs/remediation_sequence_summary.json`; `outputs/remediation_final_status.json`; `outputs/remediation_final_issue_register.csv`. Phase 9 từng đánh dấu dự án NOT READY do cảnh báo lọc toàn tập và nguồn raw; Phase 10 đã giải quyết phần **sai khác số học E0–E7** nhưng không giải quyết mọi giới hạn dữ liệu và tái lập. [Nguồn lịch sử: `outputs/audit_final_report.md`; `outputs/remediation_final_report.md`.]

## 4.8. Thảo luận và hạn chế

Kết quả cho thấy tín hiệu dự đoán, nếu có, rất nhỏ so với sai số khoảng 1,5 điểm và mốc Dummy. E5 thấp nhất theo MAE trong tám cấu hình, song lợi thế so E0 và Dummy chỉ khoảng 0,010 và 0,007 điểm; các khoảng bootstrap chứa 0. R² trung bình âm ở mọi cấu hình. Đặc trưng P có importance quan sát, nhưng việc hoán vị không xác lập cơ chế gây ra điểm tốt hơn. [Nguồn: Bảng 4.1, 4.3, 4.4; `outputs/phase8_summary.csv`.]

Giới hạn chủ yếu gồm 275 sinh viên ở một bối cảnh FLoRA, tỷ lệ predictor/người cao, nhiều predictor liên quan nhau, E5 được chọn từ nhiều cấu hình, sự kiện có thể không có mốc trước nộp bài, và chưa có kiểm định ngoài cohort. Phase 10 không thấy sai lệch trong các phép kiểm tra raw/sequence nhưng `user_id` trong log chưa được đối chiếu với nguồn danh tính độc lập. Khẳng định “118 predictor” trong tài liệu lịch sử không khớp file hiện có: Improved là 128 thô/125 sau lọc. [Nguồn: `outputs/remediation_final_validation.md`; `outputs/remediation_final_issue_register.csv`, RF-03–RF-06.]

# CHƯƠNG 5. KẾT LUẬN

## 5.1. Kết quả đạt được

Dự án đã tạo bảng đặc trưng cấp sinh viên, baseline, so sánh biểu diễn, tám cấu hình ablation và phân tích importance/robustness. Trên 275 sinh viên FLoRA, E5 (B+P+A) cho MAE trung bình 1,5126, thấp nhất trong E0–E7, nhưng chỉ thấp hơn Dummy 0,0065 và có R² trung bình -0,0648. Kiểm định fold-safe cho cả tám cấu hình không phát hiện thay đổi dự đoán vượt ngưỡng 1e-10. [Nguồn: `outputs/phase7_ablation_results.csv`; `outputs/baseline_model_results.csv`; `outputs/remediation_final_validation.md`.]

## 5.2. Đóng góp và giới hạn nghiên cứu

Đóng góp của nghiên cứu là quy trình đánh giá có đối chứng Dummy, cùng outer folds cho các biểu diễn, bảng ablation nhóm B/P/S/A, phân tích sai số và kiểm tra lại tiền xử lý trong train fold. Kết quả hiện chỉ hỗ trợ nhận định mô tả rằng bổ sung P và A cùng B tương ứng với MAE quan sát thấp nhất trong tám cấu hình Ridge. Lợi thế rất nhỏ, không ổn định rõ qua bootstrap, chưa có external validation; do đó không đề xuất dùng mô hình làm công cụ chấm điểm hay can thiệp học tập ở giai đoạn này. [Nguồn: `outputs/phase8_bootstrap_uncertainty.csv`; `outputs/remediation_final_issue_register.csv`.]

## 5.3. Hướng phát triển

Cần tài liệu hóa mốc hoàn thành/nộp bài và khóa định danh độc lập nếu muốn đánh giá thời điểm hợp lệ của dấu vết; giải trình nguồn của phát biểu 118 predictor; thực hiện Run All từ raw trong môi trường package được khóa để kiểm tra tái lập đầu cuối. Sau đó, một cohort độc lập và một thiết kế lựa chọn mô hình tách khỏi đánh giá cuối mới có thể kiểm tra khả năng tổng quát hóa của E5. Đây là các việc **chưa được thực hiện** trong kết quả hiện tại, không được xem là bằng chứng sẵn có. [Nguồn: `outputs/remediation_final_issue_register.csv`; `outputs/remediation_final_status.json`.]

# TÀI LIỆU THAM KHẢO

[1] X. Li, K. Yang, J. Wei, Y. Cheng, D. Gašević và G. Chen, “Dataset of GenAI-Assisted Information Problem Solving in Education,” *Scientific Data*, bản article in press, 2026. DOI: [10.1038/s41597-026-08054-w](https://doi.org/10.1038/s41597-026-08054-w). Bản PDF lưu tại `documents/paper/s41597-026-08054-w_reference.pdf`.

**Nguồn kết quả nội bộ:** các notebook Phase 2–10 và các CSV/PNG/Markdown trong `outputs/`, liệt kê theo từng bảng, hình và đoạn trên; danh mục tra cứu ở `reports/evidence_inventory.md`. `documents/paper/DACN_NguyenThiThuTrang.pdf` chỉ được tham khảo về bố cục; không trích nội dung, số liệu hoặc danh tính từ báo cáo mẫu.
