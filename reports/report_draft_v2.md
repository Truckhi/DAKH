# BẢN NHÁP BÁO CÁO DỰ ÁN KHOA HỌC — PHIÊN BẢN 2

**Đề tài:** PHÂN TÍCH VÀ DỰ ĐOÁN KẾT QUẢ HỌC TẬP CỦA SINH VIÊN DỰA TRÊN HÀNH VI SỬ DỤNG GENERATIVE AI TRONG QUÁ TRÌNH LÀM BÀI  
**Cơ sở đào tạo:** Trường Đại học Công Nghệ  
**Người thực hiện:** Trần Minh Trúc  
**Lớp:** CS4 - K69  
**Mã sinh viên:** 24021648  
**Giảng viên hướng dẫn:** PGS. TS. Nguyễn Việt Anh  
**Địa điểm, năm:** Hà Nội, năm 2026

> Bản nháp dựa trên artifact hiện có trong repository. Các trường hành chính và thông tin tác giả cần được người nghiên cứu xác nhận. Số liệu dưới đây là kết quả đánh giá nội bộ trên bộ dữ liệu FLoRA, không phải kiểm định ở một nhóm sinh viên độc lập.

## TÓM TẮT

Nghiên cứu xem xét khả năng dự đoán **hồi cứu** điểm bài đề xuất dự án (`proposal_score`) từ dấu vết sử dụng GenAI và hoạt động trên nền tảng FLoRA. Dữ liệu gồm 275 sinh viên, mỗi người một quan sát; điểm nằm trong khoảng 0–15. Các nhóm đặc trưng gồm hội thoại/prompt (B), hành động và thời lượng (P), chuỗi hành động (S), và annotation (A). Nhóm nghiên cứu xây dựng mốc DummyRegressor và so sánh Ridge, Random Forest, Gradient Boosting bằng đánh giá chéo lồng nhau: 5 outer folds lặp 5 lần, inner 5 folds để chọn siêu tham số. Sau đó, tám cấu hình E0–E7 dùng cùng Ridge để khảo sát đóng góp của các nhóm đặc trưng. [Nguồn dữ liệu và phương pháp: `outputs/audit_dataset_integrity.csv`; `notebooks/05_baseline_ml.ipynb`, ô mã 5–7; `outputs/phase7_feature_group_audit.csv`.]

Trong baseline, Dummy có MAE trung bình 1,5191; Ridge 1,5229; Random Forest 1,5939; Gradient Boosting 1,5577. Trong tám cấu hình ablation, E5 (B+P+A, 88 predictor sau lọc) có MAE thấp nhất 1,5126, giảm 0,0104 so với E0 và 0,0065 so với Dummy. Tuy nhiên, R² trung bình của E5 là -0,0648; khoảng bootstrap 95% cho chênh lệch MAE E5−E0 là [-0,0312; 0,0110], chứa 0. Vì vậy, dữ liệu chỉ cho thấy một lợi thế quan sát được rất nhỏ, chưa đủ chứng minh cải thiện ổn định hay khả năng tổng quát hóa. Kiểm định Phase 10 cho thấy kết quả E0–E7 không đổi về mặt số học khi lọc hằng/trùng trong từng train fold; tái lập toàn bộ từ raw đến Phase 8 và kiểm định ngoài dữ liệu FLoRA chưa được xác minh. [Nguồn: `outputs/baseline_model_results.csv`; `outputs/phase7_ablation_results.csv`; `outputs/phase8_bootstrap_uncertainty.csv`; `outputs/remediation_final_validation.md`.]

**Từ khóa:** Generative AI; FLoRA; learning analytics; hồi quy điểm; hành vi học tập; đánh giá chéo lồng nhau.

## LỜI CẢM ƠN

Người thực hiện xin cảm ơn giảng viên hướng dẫn vì những góp ý trong quá trình thực hiện đề tài. Xin cảm ơn nhóm tác giả đã công bố bộ dữ liệu FLoRA, tạo điều kiện để dự án thực hiện các phân tích và kiểm định được trình bày trong báo cáo.

## MỤC LỤC

- [Chương 1. Giới thiệu](#chương-1-giới-thiệu)
- [Chương 2. Cơ sở lý thuyết và tổng quan nghiên cứu](#chương-2-cơ-sở-lý-thuyết-và-tổng-quan-nghiên-cứu)
- [Chương 3. Phương pháp nghiên cứu](#chương-3-phương-pháp-nghiên-cứu)
- [Chương 4. Thực nghiệm và đánh giá](#chương-4-thực-nghiệm-và-đánh-giá)
- [Chương 5. Kết luận](#chương-5-kết-luận)
- [Tài liệu tham khảo](#tài-liệu-tham-khảo)
- [Phụ lục](#phụ-lục)

## DANH SÁCH BẢNG

1. Bảng 2.1. Các công trình liên quan đã xác minh.
2. Bảng 3.1. Nguồn dữ liệu và vai trò.
3. Bảng 3.2. Nhóm đặc trưng và phép tính đại diện.
4. Bảng 3.3. Tám cấu hình Ridge E0–E7.
5. Bảng 3.4. Quy mô và kiểm tra nguồn raw.
6. Bảng 4.1. Các mô tả EDA đã lưu.
7. Bảng 4.2. Kết quả baseline.
8. Bảng 4.3. Ridge theo bốn biểu diễn Phase 6.
9. Bảng 4.4. MAE của bốn thuật toán Phase 6.
10. Bảng 4.5. Kết quả ablation E0–E7.
11. Bảng 4.6. Top permutation importance trong E5.
12. Bảng 4.7. Bootstrap cho chênh lệch MAE.
13. Bảng 4.8. Sai số theo vùng điểm.
14. Bảng 4.9. Kết quả kiểm định.
15. Bảng PL.1. Các cấu hình siêu tham số đã chạy.
16. Bảng PL.2. Đối chiếu fold-safe E0–E7.

## DANH SÁCH HÌNH VẼ

1. Hình 3.1. Pipeline nghiên cứu (sơ đồ tổng hợp từ code).
2. Hình 4.1. Phân bố điểm đề xuất.
3. Hình 4.2. Prompt và nhãn ý định.
4. Hình 4.3. Nhóm sự kiện hệ thống.
5. Hình 4.4. Tương quan EDA.
6. Hình 4.5. So sánh MAE E0–E7.
7. Hình 4.6. Permutation importance theo cột.
8. Hình 4.7. Permutation importance theo nhóm.
9. Hình 4.8. Hệ số Ridge qua folds.
10. Hình 4.9. Phân bố bootstrap E5−Dummy.
11. Hình 4.10. Sai số theo vùng điểm.
12. Hình 4.11. Chênh lệch lỗi ở cấp sinh viên.
13. Hình 4.12. Chênh lệch MAE theo outer fold.

# CHƯƠNG 1. GIỚI THIỆU

## 1.1. Bối cảnh đề tài

GenAI có thể hỗ trợ người học tìm thông tin, đặt câu hỏi, nhận phản hồi và xây dựng sản phẩm học tập. Việc chỉ đếm số lần hỏi chatbot khó mô tả đầy đủ cách người học đọc, viết, quay lại phản hồi hay chú thích tài liệu. Bộ FLoRA ghi nhận đồng thời hội thoại với GenAI, thao tác trên hệ thống và bản đề xuất có điểm đánh giá, tạo điều kiện xem xét các dấu vết đó trong cùng một nhiệm vụ [1]. Nghiên cứu hiện tại sử dụng dữ liệu FLoRA để kiểm tra một câu hỏi hẹp hơn: các đặc trưng hành vi có giúp dự đoán điểm bài đề xuất trong đánh giá nội bộ hay không. Đây là mô hình ML do dự án xây dựng, không phải tái tạo mô hình của bài báo công bố dữ liệu [1].

Trong giáo dục đại học, cùng một lượt tương tác với GenAI có thể phục vụ mục đích rất khác nhau: tìm ý tưởng, yêu cầu giải thích, kiểm tra một lập luận, lấy gợi ý viết hoặc hỏi lại sau khi đọc phản hồi. **Mức độ sử dụng** là số lượng hoặc thời gian tương tác; **cách thức sử dụng** liên quan tới mục đích và thứ tự hành động; **dấu vết log** chỉ là những sự kiện hệ thống ghi nhận; **kết quả bài làm** là sản phẩm được đánh giá riêng. Không thể suy trực tiếp một tầng sang tầng kế tiếp. Chẳng hạn, nhiều prompt có thể là sự tìm hiểu kỹ, nhưng cũng có thể phản ánh khó khăn ban đầu; một hành động `READ_FEEDBACK` không xác nhận người học đã hiểu hoặc áp dụng phản hồi. Cách phân biệt này phù hợp với cảnh báo về tính hợp lệ của suy luận từ trace data [3], [4].

Bài báo FLoRA [1] cho thấy dữ liệu đa dạng đủ để đặt câu hỏi về chuỗi hành vi bên cạnh hội thoại. Những tổng quan về dự đoán kết quả học tập [5], [6] cho thấy kết quả phụ thuộc mạnh vào cách định nghĩa đầu ra và thời điểm có dữ liệu. Khoảng trống mà **dự án này trực tiếp kiểm tra** là giá trị dự đoán tăng thêm của nhóm quá trình, chuỗi và annotation trên chính 275 quan sát FLoRA, dưới một quy trình so sánh cùng folds. Đây là khoảng trống trong phạm vi thiết kế của dự án; báo cáo không khẳng định chưa có công trình nào trên thế giới từng xét hành vi tương tự.

## 1.2. Phát biểu bài toán

Với sinh viên $i$, gọi $x_i$ là các đặc trưng tổng hợp từ toàn bộ dấu vết nhiệm vụ và $y_i$ là `proposal_score`. Bài toán hồi quy ước lượng $\hat y_i=f(x_i)$, đánh giá sai số trên các sinh viên thuộc outer test fold. Dữ liệu có 275 dòng, khóa `user_id`; biến đích có thang 0–15. `user_id` dùng để ghép và chia fold, không đưa vào mô hình. [Nguồn: `outputs/features_baseline.csv`, cột `user_id/proposal_score`; `outputs/audit_dataset_integrity.csv`, dòng Baseline; `notebooks/05_baseline_ml.ipynb`, ô mã 1, 5.]

Đầu ra này là **điểm của một bài đề xuất**, không phải GPA, điểm cả học phần hoặc năng lực học tập lâu dài. Cụm từ “kết quả học tập” trong tên đề tài được thao tác hóa bằng một biến cụ thể như vậy. Mọi so sánh MAE trong báo cáo được đo bằng **điểm trên thang 0–15**, nên chênh lệch 0,01 điểm cần được đọc bên cạnh sai số tuyệt đối khoảng 1,5 điểm.

Vì đặc trưng được tổng hợp từ **toàn bộ nhiệm vụ**, kết quả là dự đoán hồi cứu điểm sản phẩm đã hoàn thành. Không có mốc thời gian hoàn thành trong workbook proposal để khẳng định loại bỏ mọi sự kiện sau lúc nộp; do đó không gọi đây là dự đoán sớm. [Nguồn: `outputs/remediation_final_validation.md`, mục “Tái lập đầy đủ từ raw data”; `outputs/remediation_final_issue_register.csv`, RF-05.]

## 1.3. Các thách thức

Dữ liệu chỉ gồm 275 sinh viên, trong khi tập Improved có 128 predictor thô và 125 predictor sau loại hằng/trùng. Dấu vết thao tác là chỉ báo quan sát được, không trực tiếp đo mức hiểu bài. Các nhóm đặc trưng có thể tương quan; hoán vị từng cột có thể phân tán tầm quan trọng. Tám cấu hình ablation cùng được xem trước khi nêu E5 là tốt nhất, nên kết quả lựa chọn có nguy cơ thiên lệch. [Nguồn: `outputs/audit_feature_counts.csv`, dòng Improved; `notebooks/08_interpretation_robustness.ipynb`, mục 8.3, 8.35; `outputs/audit_claim_validation.csv`.]

Vấn đề thứ nhất là **độ tin cậy phép đo**: log phản ánh thao tác trong phần mềm, còn chất lượng lý luận trong bản đề xuất và cách người học tiếp nhận phản hồi không quan sát trực tiếp. Vấn đề thứ hai là **độ phức tạp mô hình so với mẫu**: nhiều biến đếm và tỷ lệ cùng xuất phát từ một hành động, làm số chiều cao và thông tin lặp. Vấn đề thứ ba là **đánh giá đúng thời gian**: không có timestamp nộp bài đáng tin để cắt log thành giai đoạn “trước nộp”. Vấn đề cuối là **sai lệch lựa chọn**: một cấu hình được chọn sau khi xem cùng tập đánh giá có thể trông tốt hơn do dao động mẫu [7]. Những vấn đề này định hướng trực tiếp việc dùng Dummy, nested CV, ablation, bootstrap và audit ở các chương sau.

## 1.4. Mục tiêu và câu hỏi nghiên cứu

Mục tiêu là mô tả dữ liệu, xây mốc dự đoán, kiểm tra việc thêm đặc trưng quá trình/chuỗi/chú thích, và đánh giá độ vững của chênh lệch sai số. Ba câu hỏi cụ thể:

1. Các thuật toán học từ đặc trưng B có vượt mốc Dummy trong đánh giá nội bộ không?
2. Khi giữ Ridge cố định, những tổ hợp B/P/S/A nào có MAE quan sát được thấp hơn E0?
3. Các chênh lệch nhỏ và tín hiệu importance có vững đến mức nào, và có thể diễn giải đến đâu?

## 1.5. Nội dung nghiên cứu

Dự án đã thực hiện kiểm tra dữ liệu (Phase 2), EDA (Phase 3), xây đặc trưng (Phase 4), baseline (Phase 5), so sánh biểu diễn (Phase 6), ablation (Phase 7), phân tích importance/robustness (Phase 8), audit (Phase 9), và remediation (Phase 10). [Nguồn: `notebooks/02_data_preparation.ipynb` đến `notebooks/10_audit_remediation.ipynb`; `outputs/audit_final_report.md`; `outputs/remediation_final_validation.md`.]

## 1.6. Phạm vi nghiên cứu

Kết luận giới hạn ở điểm bài đề xuất trên 275 người trong bộ FLoRA và các phép đánh giá chéo nội bộ. Không đo tác động nhân quả của GenAI, không đánh giá điểm học phần hay kết quả học tập dài hạn, không có nhóm ngoài FLoRA để kiểm tra khả năng chuyển giao. [Nguồn: `documents/paper/s41597-026-08054-w_reference.pdf`, tr. 2; `outputs/remediation_final_issue_register.csv`, RF-06.]

## 1.7. Cấu trúc báo cáo

Chương 2 trình bày cơ sở về GenAI, dấu vết học tập, mô hình hồi quy và giới hạn suy luận để xác định vì sao các phép đo được chọn. Chương 3 mô tả chính xác các bước đã thực hiện trên dữ liệu, từ chuẩn bị bảng đến kiểm định kỹ thuật. Chương 4 đặt số liệu, hình vẽ và các kiểm tra độ vững cạnh nhau để trả lời ba câu hỏi nghiên cứu. Chương 5 tổng hợp đóng góp, điều chưa được chứng minh và các bước cần thiết nếu muốn chuyển từ mô tả hồi cứu sang kiểm định độc lập.

# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ TỔNG QUAN NGHIÊN CỨU

## 2.1. Generative AI trong giáo dục

Trong bối cảnh FLoRA, GenAI được dùng qua chatbot tích hợp để hỗ trợ sinh viên phát triển đề xuất dự án khoa học dữ liệu. Bài báo mô tả bộ dữ liệu ghi lại hội thoại cùng các hoạt động đọc, ghi chú và viết; các quan sát này phù hợp để nghiên cứu cách người học sử dụng công cụ trong một nhiệm vụ giải quyết vấn đề thông tin [1]. Việc có điểm của sản phẩm cuối cho phép nghiên cứu mối liên hệ dự đoán giữa dấu vết và điểm, nhưng không tách riêng hiệu ứng của GenAI khỏi năng lực sẵn có hay bối cảnh nhiệm vụ.

GenAI là hệ thống có thể tạo nội dung mới từ yêu cầu đầu vào; trong trường hợp này, giao diện hội thoại tạo phản hồi văn bản cho câu hỏi của người học. Một câu trả lời có thể hỗ trợ tìm hiểu khái niệm hoặc gợi ý cách tổ chức bài, nhưng chất lượng đầu ra của AI và cách người học kiểm tra nó là hai vấn đề tách biệt. Yan và cộng sự [2] mô tả cả tiềm năng hỗ trợ cá nhân hóa, phản hồi kịp thời lẫn thách thức về chất lượng, đánh giá và nhận thức học tập. Bài perspective đó cung cấp bối cảnh, **không** là bằng chứng rằng việc dùng GenAI đã cải thiện điểm của 275 sinh viên FLoRA.

Trong bộ dữ liệu hiện tại, hội thoại được mã hóa theo nhóm ý định prompt và kiểu phản hồi; log hệ thống ghi những bước xảy ra quanh hội thoại. Vì thế các chỉ số số lượng như `total_prompts` chỉ trả lời “bao nhiêu”, còn tỷ lệ nhãn và chuyển tiếp hành động mới mô tả một phần “sử dụng như thế nào”. Cả hai vẫn là proxy: nội dung hay mức đúng sai của lời khuyên, quá trình suy nghĩ ngoài nền tảng, và mức độ người học thực sự áp dụng gợi ý không được định lượng đầy đủ bằng các cột hiện có. [Nguồn nội bộ: `outputs/feature_dictionary.csv`, các dòng `total_prompts`, `intent_*`, `response_*`; `notebooks/04_feature_engineering.ipynb`, mục 4.3.]

## 2.2. Learning analytics và hành vi học tập

Learning analytics dùng dấu vết số để mô tả hoạt động học. Trong dự án này, một prompt, lượt phản hồi, hành động đọc, viết, chuyển trang hoặc annotation được tổng hợp ở cấp sinh viên. Số lượng và tỷ lệ hành động phản ánh **hoạt động được ghi log**, không phải toàn bộ quá trình nhận thức. Cùng một mẫu thao tác có thể tương ứng với nhiều chiến lược khác nhau; vì vậy phần diễn giải chỉ nói về đặc trưng đo được. [Nguồn: `outputs/feature_dictionary.csv`, cột `feature_group/source_dataset/aggregation`; `notebooks/04_feature_engineering.ipynb`, mục 4.3–4.11.]

Ở tầng dữ liệu, một **event** là một bản ghi gắn với người dùng, nhãn hành động và, khi có, dấu thời gian. Một **trace** là tập hợp sự kiện theo thứ tự của một người. Khi chuyển thành ma trận học máy, dự án gộp nhiều sự kiện thành một vector đặc trưng cho mỗi sinh viên. Phép gộp làm mô hình có đầu vào cố định nhưng đánh mất chi tiết về ngữ cảnh từng lần thao tác. Các cột sequence được đưa vào để giữ một phần thứ tự, song bigram/trigram cũng chỉ ghi mẫu chuyển tiếp đã định nghĩa, chưa phải mô hình đầy đủ của tự điều chỉnh học tập.

Winne [3] nhấn mạnh tính hợp lệ của diễn giải trace phụ thuộc vào giả thuyết về sự kiện cần quan sát. Fan và cộng sự [4] đối chiếu trace với dữ liệu think-aloud để kiểm tra phép đo trong một nghiên cứu khác. Từ hai nguồn này, báo cáo rút ra **nguyên tắc phương pháp**, không áp dụng kết quả định lượng của họ cho FLoRA: nhãn `READING` là bằng chứng về thao tác được ghi, chưa đủ để gán trạng thái “hiểu”, “chú ý” hoặc “học hiệu quả”.

## 2.3. Bài toán Regression

Biến đích liên tục trên thang 0–15, nên dự án dùng hồi quy có giám sát. Với ma trận $X\in\mathbb{R}^{275\times p}$, vector điểm $y\in\mathbb{R}^{275}$ và mô hình $f$, thuật toán học tham số từ cặp $(X_{train},y_{train})$, sau đó tạo $\hat y=f(X_{test})$ cho những người chưa góp vào lần fit đó. Nếu chỉ nhìn sai số trên train, mô hình có thể mô tả nhiễu của 275 quan sát; vì vậy dự án tách tập test theo outer fold. [Nguồn triển khai: `notebooks/05_baseline_ml.ipynb`, ô mã 5–7.]

Với tập kiểm tra có $n$ người, $MAE=\frac{1}{n}\sum_i|y_i-\hat y_i|$, $RMSE=\sqrt{\frac{1}{n}\sum_i(y_i-\hat y_i)^2}$ và $R^2=1-\frac{\sum_i(y_i-\hat y_i)^2}{\sum_i(y_i-\bar y)^2}$. MAE có cùng đơn vị điểm; RMSE phạt sai số lớn mạnh hơn; R² âm trên test fold cho biết tổng bình phương sai số vượt mức dùng trung bình của điểm thật trên chính fold đó làm đối chiếu toán học. Nó không tự động cho biết chênh lệch MAE so với Dummy, bởi Dummy dùng trung bình **train** và MAE là hàm mất mát khác. Dự án báo **trung bình metric từng fold**; không tráo với metric tính một lần trên tất cả OOF. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô mã 8–9; `outputs/audit_metric_recalculation.csv`.]

Thách thức của dữ liệu ít và nhiều cột là phương sai ước lượng lớn, đặc biệt khi các đặc trưng đếm, tỷ lệ và biến biến đổi log cùng biểu thị một hoạt động. Vấn đề này không được giải quyết chỉ bằng thêm thuật toán phức tạp. Thiết kế có Dummy, Ridge và so sánh cây giúp kiểm tra xem quan hệ có đủ tín hiệu để vượt một mốc rất đơn giản hay không.

## 2.4. Các mô hình Machine Learning sử dụng

DummyRegressor dự đoán theo trung bình train fold, là mốc tham chiếu không học từ hành vi. Ridge là hồi quy tuyến tính có phạt L2, phù hợp làm mô hình cố định để so sánh tập đặc trưng. Random Forest và Gradient Boosting là hai thuật toán cây được chạy trong baseline và Phase 6. Việc chọn Ridge cho ablation giữ thuật toán không đổi để xem khác biệt giữa biểu diễn; nó không hàm ý Ridge tốt hơn Dummy trong baseline. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô mã 7, 10; `notebooks/07_ablation_study.ipynb`, mục 7.1, ô mã 13.]

**DummyRegressor.** Với `strategy="mean"`, mô hình trả về $\hat y=\bar y_{train}$ cho mọi người trong test fold. Không cần predictor để thay đổi dự đoán theo sinh viên; vì vậy nếu mô hình phức tạp không vượt được nó, các đặc trưng hoặc phương pháp hiện tại chưa thể hiện lợi thế rõ. Trong code Phase 5, Dummy vẫn nằm trong pipeline có imputation để dùng giao diện đánh giá thống nhất, nhưng giá trị dự đoán chỉ phụ thuộc vào target train. [Nguồn nội bộ: `notebooks/05_baseline_ml.ipynb`, ô mã 7.]

**Ridge Regression.** Với đầu vào đã chuẩn hóa và hệ số $w$, Ridge tối thiểu hóa $\|y-Xw\|_2^2+\alpha\|w\|_2^2$; intercept được xử lý riêng. Khi $\alpha$ tăng, hệ số bị co về gần 0 hơn, giúp hạn chế dao động trong các cột tương quan [8]. Dự án thử sáu giá trị alpha trong inner CV. Ridge có ưu điểm là cấu trúc tuyến tính dễ kiểm tra hệ số và tương đối gọn; giới hạn là quan hệ phi tuyến hoặc tương tác phức tạp phải được mã hóa từ trước. Khi xem hệ số, cần nhớ một đơn vị thay đổi là một độ lệch chuẩn của predictor sau `StandardScaler`, không phải một thao tác thô. [Nguồn nội bộ: `notebooks/05_baseline_ml.ipynb`, ô mã 7; `outputs/phase8_ridge_coefficients.csv`.]

**Random Forest.** Mỗi cây hồi quy phân tách dữ liệu theo predictor để giảm sai số dự đoán trong các lá. Forest kết hợp nhiều cây fit trên mẫu bootstrap và xét tập predictor ở từng phép tách; dự đoán là trung bình đầu ra các cây. Cấu trúc đó cho phép phi tuyến và tương tác mà không phải viết công thức thủ công, nhưng với 275 người và nhiều cột liên quan, cây có thể học các mẫu thiếu ổn định. Code dự án thử bốn cấu hình với 60 hoặc 100 cây, độ sâu, `min_samples_leaf` và `max_features` khác nhau trong inner CV; không phải tìm kiếm liên tục trên mọi giá trị. [Nguồn nội bộ: `notebooks/05_baseline_ml.ipynb`, ô mã 7; định nghĩa estimator: [8].]

**Gradient Boosting.** Thuật toán cộng tuần tự các cây yếu để sửa phần sai số còn lại của ensemble; mỗi bước có `learning_rate` quy định mức cập nhật. Dự án thử bốn cấu hình gồm số cây, tốc độ học, độ sâu, cỡ lá và `subsample`. Cơ chế này có thể nắm bắt quan hệ phi tuyến nhưng nhạy với giới hạn mẫu và tuning; vì vậy một kết quả trên train hoặc một fold thuận lợi không đủ để kết luận. Trong Phase 5–6, hiệu năng thực tế của nó được đánh giá cùng outer folds với các mô hình khác. [Nguồn nội bộ: `notebooks/05_baseline_ml.ipynb`, ô mã 7; `outputs/phase6_model_results.csv`.]

## 2.5. Feature Engineering và Sequence Analysis

Nhóm B chứa số prompt, độ dài prompt, ý định và kiểu phản hồi, cùng thời lượng hội thoại; P chứa tần suất hành động hệ thống, tỷ lệ, thời lượng và khoảng cách thời gian; S gồm tóm tắt chuỗi và chuyển tiếp bigram/trigram; A gồm số annotation và chỉ báo có annotation. Ở cấu hình đầy đủ, số cột thô theo B/P/S/A là 48/39/39/2. Phase 4 loại biến đích và các trường sau nhiệm vụ khỏi tập predictor. [Nguồn: `outputs/audit_final_report.md`, mục “Data and features”; `outputs/phase7_feature_group_audit.csv`; `notebooks/04_feature_engineering.ipynb`, mục Leakage Audit.]

Feature engineering chuyển một bảng sự kiện có số dòng biến đổi theo người thành các cột so sánh được. **Đếm** cho biết tần suất, song thường lệch mạnh vì vài sinh viên rất tích cực. **Tỷ lệ** như `write_count / total_system_actions` đặt một hành động trong tổng mức hoạt động, song thiếu ổn định khi mẫu số nhỏ; code dùng phép chia an toàn và imputation trong pipeline. **Thời gian** như `task_duration_minutes` mô tả khoảng từ sự kiện đầu đến cuối, gồm cả lúc ngừng hoạt động, nên không tương đương thời gian tập trung. **Log1p** nén thang đo các số đếm lớn; nó không tạo thông tin mới độc lập. [Nguồn nội bộ: `outputs/feature_dictionary.csv`, cột `formula/notes`; `notebooks/_build_phase4.py`, hàm `safe_div`.]

Để biểu diễn thứ tự, Phase 4 sắp xếp sự kiện theo timestamp và nguồn row, ánh xạ nhãn gốc về nhóm hành động, rồi gộp các hành động cùng nhóm liên tiếp. Từ dãy đã gộp, bigram như `ask_chatbot → read_feedback` và trigram như `ask_chatbot → read_feedback → write` được đếm. Những chuyển tiếp ít gặp dễ có nhiều giá trị 0, tạo tính thưa; số đếm cũng không cho biết nội dung phản hồi có được dùng đúng hay không. Việc gộp giúp tránh để chuỗi thao tác giữ cùng trạng thái kéo dài chi phối số chuyển tiếp, nhưng đồng thời bỏ bớt thông tin về thời lượng từng trạng thái. [Nguồn: `outputs/feature_dictionary.csv`, các dòng `ask_to_feedback_count`, `ask_feedback_write_count`; `notebooks/04_feature_engineering.ipynb`, mục 4.7–4.9; `outputs/remediation_sequence_summary.json`.]

## 2.6. Các phương pháp đánh giá mô hình

Outer RepeatedKFold 5×5 cho 25 lần đánh giá trên phần giữ lại; mỗi sinh viên được dự đoán một lần trong mỗi repeat. Inner KFold 5 chọn siêu tham số bằng MAE trên dữ liệu train của outer fold. Các cặp E5−E0 hoặc E5−Dummy được so trên cùng phân công fold. Vì outer folds lặp chồng lấn, 25 chênh lệch không được xem là 25 mẫu độc lập để suy ra kiểm định t đơn giản. Bootstrap ở cấp sinh viên giữ toàn bộ năm sai số OOF của mỗi người, nhưng khoảng của E5 vẫn có điều kiện trên bước chọn E5 từ tám cấu hình. [Nguồn: `outputs/cv_fold_assignments.csv`; `notebooks/07_ablation_study.ipynb`, mục 7.10–7.11; `notebooks/08_interpretation_robustness.ipynb`, mục 8.18–8.26.]

Trong $K$-fold CV, dữ liệu được chia $K$ phần: fit trên $K-1$ phần và kiểm tra ở phần còn lại, lặp $K$ lượt. `RepeatedKFold(5,5)` tạo năm lần phân chia, mỗi lần gồm năm fold, giảm phụ thuộc vào một cách chia duy nhất nhưng vẫn dùng lại **cùng 275 người**. Với nested CV, vòng trong dùng train của vòng ngoài để chọn tham số; vòng ngoài giữ test không tham gia tuning. Thiết kế này giảm leakage từ chọn alpha, song không tự giải quyết việc chọn báo cáo E5 sau khi nhìn cả tám kết quả outer test [7], [8].

Mỗi fold $k$ có $MAE_k$; giá trị trình bày là $\overline{MAE}_{fold}=\frac{1}{25}\sum_{k=1}^{25}MAE_k$. Với các test fold bằng nhau trong cùng protocol, mean MAE gần/đúng về mặt trọng số với MAE gộp OOF, nhưng RMSE và R² nói chung **không bằng** metric gộp vì có căn bậc hai và mẫu số theo fold. `outputs/audit_metric_recalculation.csv` lưu cả hai cách và là nguồn kiểm tra nhầm lẫn này.

**Data leakage** xảy ra nếu thông tin thuộc test fold đi vào một bước học trước khi dự đoán fold đó. Imputation, lọc variance và scaling phải được fit trong train. Loại cột hằng/trùng trên toàn 275 người trong bản lịch sử là một cảnh báo về việc nhìn thấy phân bố predictor của test dù không dùng target. Phase 10 đã đưa phép lọc đó vào train và inner fold, đối chiếu toàn bộ E0–E7: không có thay đổi dự đoán vượt 1e-10 trong dữ liệu đã kiểm tra. Kết quả này giải quyết cảnh báo **số học của Phase 7**, không trở thành định lý rằng mọi tiền xử lý toàn tập đều an toàn. [Nguồn: `outputs/audit_final_report.md`; `outputs/remediation_final_validation.md`.]

## 2.7. Giải thích mô hình và đánh giá độ vững

**Permutation importance** đo mức tăng MAE khi xáo trộn một predictor trong outer test, giữ mô hình đã fit. Nếu predictor quan trọng cho dự đoán trong điều kiện các cột còn lại, sai số thường tăng. Tuy nhiên, với hai cột tương quan, xáo một cột có thể cho importance thấp vì mô hình còn cột kia; với nhóm cột, hoán vị cùng row index của cả nhóm có thể đo mức phụ thuộc tập thể nhưng tạo tổ hợp đặc trưng hiếm gặp [8]. Vì thế importance là thuộc tính của mô hình, tập test và phép hoán vị, không phải hiệu ứng can thiệp lên sinh viên.

**Hệ số Ridge** cho chiều liên hệ tuyến tính sau chuẩn hóa. Dấu của hệ số có thể ổn định qua 25 fits nhưng vẫn không xác nhận quan hệ nhân quả; sự tương quan giữa cột làm hệ số khó gán nghĩa độc lập. **Phân tích lỗi cấp sinh viên** ghép năm dự đoán held-out của cùng một người theo ID để không đếm người đó thành năm quan sát độc lập. **Bootstrap cụm sinh viên** lấy mẫu có hoàn lại 275 ID, giữ cả năm lỗi OOF mỗi ID, tạo phân bố của chênh lệch MAE. Khoảng percentile 95% được lấy ở phân vị 2,5% và 97,5% của 2.000 lần lấy mẫu; việc chứa 0 cho thấy dấu chênh lệch chưa bền trong phân tích có điều kiện này. [Nguồn triển khai: `notebooks/08_interpretation_robustness.ipynb`, mục 8.7–8.26; `outputs/phase8_analysis_config.json`.]

## 2.8. Tổng quan nghiên cứu liên quan

Li và cộng sự [1] công bố bộ dữ liệu FLoRA với 275 sinh viên, gồm hội thoại GenAI, log viết/tương tác, bài đề xuất có điểm do người đánh giá và khảo sát. Công trình [1] là **bài báo dữ liệu**; kết quả MAE, RMSE và ablation trong báo cáo này do repository nghiên cứu hiện tại tạo ra. Phạm vi người học, nhiệm vụ và nền tảng của bộ dữ liệu khiến kết luận chỉ mang tính nội bộ; không suy rộng sang mọi môn học hoặc mọi cách sử dụng GenAI.

**Bảng 2.1. Các công trình được xác minh và quan hệ với đề tài.**

| Công trình | Dữ liệu và phương pháp | Mục tiêu, kết quả chính được tác giả báo cáo | Liên hệ với đề tài |
|---|---|---|---|
| Li *et al.* (2026) [1] | 275 sinh viên FLoRA; công bố bộ dữ liệu đa phương thức | Cung cấp hội thoại, trace, bài đề xuất và điểm, khảo sát; không công bố kết quả ablation E0–E7 của dự án này | Nguồn dữ liệu thực nghiệm. |
| Yan *et al.* (2024) [2] | Bài perspective, tổng hợp khoa học học tập và GenAI | Phân tích cơ hội hỗ trợ và thách thức khi đánh giá việc học với GenAI | Khung bối cảnh; không là bằng chứng hiệu quả FLoRA. |
| Winne (2020) [3] | Bài lý thuyết về trace data trong learning analytics | Nhấn mạnh tính hợp lệ của suy luận từ dấu vết | Giới hạn diễn giải event log. |
| Fan *et al.* (2022) [4] | Nghiên cứu 44 người học, đối chiếu trace với think-aloud | Đề xuất cách đánh giá tính hợp lệ của phép đo quá trình tự điều chỉnh | Minh họa nhu cầu kiểm chứng proxy; không so sánh trực tiếp với dự án. |
| Namoun và Alshanqiti (2021) [5] | Tổng quan hệ thống 62 bài về dự đoán kết quả học tập | Mô tả nhiều định nghĩa đầu ra và thuật toán được sử dụng | Nhắc phải định nghĩa chính xác `proposal_score`. |
| López-Zambrano *et al.* (2021) [6] | Tổng quan hệ thống về dự đoán sớm | Thời điểm có dữ liệu quyết định ý nghĩa “early prediction” | Làm rõ vì sao dự án hiện chỉ dự đoán hồi cứu. |
| Cawley và Talbot (2010) [7] | Phân tích phương pháp chọn mô hình và đánh giá | Chỉ ra nguy cơ quá khớp tiêu chí chọn và selection bias | Cơ sở thận trọng khi diễn giải E5. |

*Nguồn bảng:* các công trình gốc và metadata xác minh trong `reports/reference_verification.md`. Bảng chỉ tóm lược câu hỏi, thiết kế và kết luận của từng tác giả; không coi các kết quả ngoài FLoRA là kết quả dự án đã tái tạo.

### Khoảng trống nghiên cứu và hướng tiếp cận của đề tài

Các nguồn trên cho thấy dự đoán điểm học tập là một lĩnh vực rộng, còn FLoRA cung cấp một trường hợp có log chi tiết về GenAI và quá trình làm bài. Trong phạm vi dự án, chưa rõ liệu bổ sung P, S và A vào B có giúp dự đoán `proposal_score` tốt hơn một mốc trung bình và tốt hơn B riêng lẻ trên cùng 275 người. Hướng tiếp cận là dựng bảng cấp sinh viên, giữ protocol đánh giá nhất quán, tách câu hỏi “thuật toán nào” khỏi câu hỏi “nhóm đặc trưng nào”, rồi kiểm tra mức bất định và các tuyên bố có thể đưa ra. Đây là câu hỏi **dự đoán nội bộ**, không là giả thuyết nhân quả về tác dụng của GenAI.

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

## 3.2. Mô tả dữ liệu FLoRA

**Bảng 3.1. Nguồn dữ liệu và vai trò.**

| Nguồn | Vai trò trong nghiên cứu |
|---|---|
| `5.1_dialogue data.xlsx` | Hội thoại/prompt và phản hồi cho B. |
| `5.2_system_interaction_trace_data_1.xlsx`, `_2.xlsx` | Nguồn dấu vết hành động, thời gian và chuỗi cho P/S. |
| `5.3_writing_log.xlsx` | Nguồn raw được kiểm kê và kiểm tra ID/thời gian; không xuất hiện như nguồn predictor trong `feature_dictionary.csv` hiện tại. |
| `5.4_proposal_and_score.xlsx` | Điểm `proposal_score` làm biến đích. |
| `5.5_pre-task_biographic_survey.xlsx`, `5.6_pre-prio_knowledge_survey.xlsx` | Biến kiểm soát trước nhiệm vụ trong Phase 6. |
| `5.8_annotation_log_cleaned.xlsx` | Đặc trưng A. |
| `5.7_post-experience_using_platform_survey.xlsx` | Có trong raw nhưng không dùng làm predictor vì thu sau nhiệm vụ. |

*Nguồn bảng:* `data/raw/`; `outputs/feature_dictionary.csv`, cột `source_dataset`; `notebooks/02_data_preparation.ipynb`, mục 3–6; `notebooks/04_feature_engineering.ipynb`, mục Leakage Audit. Tên workbook viết rút gọn; đường dẫn đầy đủ dưới `data/raw/`.

Phase 4 ghép dữ liệu theo `user_id`, tạo một dòng/sinh viên và lưu `outputs/features_baseline.csv`, `features_improved.csv`, `features_controls.csv`. Hai bảng hành vi có cùng 275 ID và điểm; Phase 9 kiểm tra không thiếu target, không có ID trùng. Trong Baseline có 48 predictor thô và 47 sau bỏ trùng; Improved có 128 thô, 2 hằng, 1 trùng, còn 125. Bảng controls có 6 predictor và không chứa target. [Nguồn: `outputs/audit_dataset_integrity.csv`; `outputs/audit_feature_counts.csv`.]

Việc dùng `user_id` làm khóa liên kết khác với việc xem ID là thuộc tính giải thích điểm. Code Phase 5 loại ID khỏi $X$; cùng một người chỉ xuất hiện một lần trong bảng tổng hợp. Raw workbooks chứa nhiều hàng trên mỗi người, nên số event hàng triệu không phải số quan sát độc lập của bài toán hồi quy. Bảng kết quả đánh giá dựa trên 275 đơn vị sinh viên, không dựa trên 7,5 triệu event như 7,5 triệu mẫu. [Nguồn: `outputs/audit_dataset_integrity.csv`, `n_rows/unique_user_id`; `outputs/remediation_sequence_summary.json`, `total_trace_rows`; `notebooks/05_baseline_ml.ipynb`, ô mã 1.]

## 3.3. Data Preparation

Phase 2 đọc các workbook gốc, đối chiếu roster 275 `user_id`, kiểm tra cột bắt buộc, giá trị thiếu, trùng ID ở bảng điểm và khảo sát, đồng thời xem định dạng thời gian. Với hai file system trace rất lớn, notebook dùng `openpyxl` chế độ `read_only` để duyệt từng hàng thay vì nạp toàn bộ workbook một lần; kiểm tra dấu vân tay hàng trùng dùng SQLite tạm. Phase 2 là bước kiểm kê, chưa tạo đặc trưng hoặc huấn luyện mô hình. [Nguồn: `notebooks/02_data_preparation.ipynb`, mục 3–7; `outputs/audit_notebook_execution.csv`, dòng Phase 2.]

Ở Phase 4, bảng hội thoại được gộp theo người để tạo số lượt, độ dài và nhãn; trace được gộp thành đếm và thứ tự hành động; annotation được đếm theo người; điểm proposal liên kết theo cùng khóa. Khảo sát trước nhiệm vụ chỉ đi vào các cấu hình controls ở Phase 6; khảo sát sau nhiệm vụ không vào predictor. Các bước cụ thể khác nhau theo nguồn, nên không xem “xử lý trùng” là xóa toàn bộ hàng log lặp: nhiều sự kiện cùng nhãn hoặc timestamp có thể là sự kiện thật. [Nguồn: `notebooks/04_feature_engineering.ipynb`, mục 4.1–4.17; `outputs/feature_dictionary.csv`, cột `source_dataset/aggregation`.]

Phase 10 quét lại 7.542.124 hàng trace từ hai workbook, đối chiếu các phép đếm Process, Dialogue, Annotation và target với bảng lưu; các kiểm tra đó ghi 0 sai lệch. Phát lại thứ tự sự kiện dùng timestamp mili giây và thứ tự hàng nguồn để phân định 339.231 cặp sự kiện liền kề cùng timestamp; 11.275 ô đặc trưng Sequence đã kiểm tra khớp. Đó là **kiểm tra provenance của phép tổng hợp**, không chứng minh ID thuộc đúng cá nhân ngoài hệ thống ghi log hoặc mọi sự kiện đều xảy ra trước nộp bài. [Nguồn: `outputs/remediation_raw_summary.json`, các trường `trace_rows/*_mismatches`; `outputs/remediation_sequence_summary.json`, `equal_timestamp_adjacent_pairs/n_feature_cells_checked/n_mismatches`; `outputs/remediation_final_validation.md`.]

**Bảng 3.4. Quy mô và phạm vi kiểm tra nguồn raw.**

| Thành phần | Số hàng đã kiểm tra | Phạm vi đối chiếu với artifact |
|---|---:|---|
| Hai workbook system trace | 7.542.124 | ID trong roster, timestamp, nhóm hành động, count/ratio P và sequence. |
| Workbook dialogue | 3.542 | Đếm số lượt hội thoại theo sinh viên. |
| Workbook annotation | 2.124 | Đếm annotation theo sinh viên. |
| Workbook proposal/score | 275 | Ghép target `proposal_score` theo ID. |
| Workbook writing log | 496.733 | Quét ID và timestamp; không dùng làm nguồn feature trong dictionary hiện tại. |

*Nguồn bảng:* `outputs/remediation_raw_provenance_checks.csv`, cột `check/status/observed`; `outputs/feature_dictionary.csv`, cột `source_dataset`; `outputs/remediation_raw_summary.json`, `writing_rows`. Các hàng ở đây là bản ghi nguồn, không là số mẫu ML. Bảng cũng làm rõ phạm vi: kiểm tra writing log không có nghĩa đã đưa writing log vào predictor.

Về chất lượng bảng sau ghép, `outputs/audit_dataset_integrity.csv` xác nhận cả Baseline và Improved đều có 275 ID duy nhất, không thiếu `user_id` hoặc target, không có ô predictor thiếu hay giá trị vô cực trong hai bảng hành vi. Bảng Controls cũng có 275 ID nhưng còn 270 ô predictor thiếu; các ô này được xử lý **bên trong train fold** ở Phase 6 bằng median hoặc mode theo loại biến, không được điền thiếu một lần trên toàn tập trước CV. Việc nêu con số thiếu riêng cho Controls quan trọng vì bốn biểu diễn Phase 6 không có cùng nhu cầu preprocessing. [Nguồn: `outputs/audit_dataset_integrity.csv`, các dòng Baseline/Improved/Controls; `notebooks/06_improved_ml_comparison.ipynb`, ô mã 6.]

## 3.4. Exploratory Data Analysis

Phase 3 quan sát phân bố điểm, hội thoại, hành vi hệ thống và khảo sát trước nhiệm vụ; chưa fit mô hình. Điểm có trung bình 11,812, trung vị 12,0, độ lệch chuẩn 1,991, khoảng 0–15; các điểm thấp như 0, 3,5, 5,0 vẫn được giữ. Phân tích nhóm điểm và tương quan trong notebook mang tính mô tả. [Nguồn: `notebooks/03_eda_FIXED.ipynb`, mục 3.1–3.5; `notebooks/05_baseline_ml.ipynb`, ô Markdown 20; `outputs/audit_dataset_integrity.csv`, `target_min/target_max`.]

EDA có ba mục đích thực tế. Thứ nhất, xem phân bố điểm để nhận ra các điểm thấp hiếm và nguy cơ dự đoán co về trung bình. Thứ hai, đếm prompt/ý định và loại hành động nhằm xác định nhóm feature có dữ liệu thực để xây. Thứ ba, quan sát tương quan đơn biến để phát hiện dấu hiệu cần kiểm tra, **không** dùng tương quan quan sát để kết luận tác động của AI. Biểu đồ phân bố điểm, nhãn hội thoại, log và ma trận tương quan trong Chương 4 là ảnh đã lưu trong output của `notebooks/03_eda_FIXED.ipynb`, không phải đồ thị dựng từ dữ liệu ước lượng. [Nguồn: notebook Phase 3, các ô 3, 5, 8, 13; script xuất ảnh `reports/make_report_figures.py`.]

## 3.5. Feature Engineering

Đặc trưng B tổng hợp số lượt, độ dài và nhãn hội thoại; không dùng trực tiếp nội dung ngữ nghĩa của toàn bộ văn bản làm predictor. P tổng hợp hành động đọc, viết, hỏi và các tỷ lệ/thời lượng; S mã hóa sự chuyển tiếp giữa các hành động và một số tóm tắt chuỗi; A tổng hợp annotation. Các phép đếm, tỷ lệ và log1p được định nghĩa trong `outputs/feature_dictionary.csv` thay vì suy diễn từ tên cột. Phase 4 loại cột rubric, văn bản bài làm, survey sau trải nghiệm và ID khỏi predictor. [Nguồn: `notebooks/04_feature_engineering.ipynb`, mục 4.3–4.17; `outputs/feature_dictionary.csv`.]

**Bảng 3.2. Nhóm đặc trưng và phép tính đại diện.**

| Nhóm | Số cột thô | Cột đại diện và cách tính đã lưu | Ý nghĩa và giới hạn |
|---|---:|---|---|
| B — Dialogue | 48 | `total_prompts = count(events)`; `avg_prompt_length_words = mean(prompt_words)`; `intent_task_clarification_ratio = intent_task_clarification_count / total_prompts` | Lượng và loại hội thoại; không đo chất lượng suy nghĩ. |
| P — Process | 39 | `total_system_actions = count(all events)`; `ask_chatbot_ratio = ask_chatbot_count / total_system_actions`; `task_duration_minutes = (last−first timestamp)/60000`; `avg_event_gap_seconds = mean(adjacent gaps)/1000` | Mức/nhịp thao tác; duration gồm cả thời gian ngừng. |
| S — Sequence | 39 | `collapsed_sequence_events = count(consecutive distinct mapped actions)`; `ask_to_feedback_count = count(collapsed ask→feedback)`; `ask_feedback_write_count = count(collapsed ask→feedback→write)` | Giữ một phần thứ tự; chuyển tiếp hiếm có thể rất thưa. |
| A — Annotation | 2 | `annotation_count = count(annotation rows)`; `used_annotation = 1` nếu count > 0 | Dấu vết chú thích; không đo nội dung/chất lượng ghi chú. |

*Nguồn bảng:* `outputs/audit_final_report.md`, `group counts`; `outputs/feature_dictionary.csv`, các hàng mang đúng tên cột và cột `formula/notes`; `outputs/phase7_feature_group_audit.csv`, E7 `n_raw_features=128`. Mỗi giá trị cột là tổng hợp cấp sinh viên; công thức chia 0 được code xử lý an toàn (`notebooks/_build_phase4.py`, hàm `safe_div`).

### 3.5.1. Hội thoại và mục đích sử dụng (B)

Các cột B bao phủ số lượt, độ dài prompt theo từ/ký tự, số lượt theo nhãn ý định, tỷ lệ nhãn, kiểu phản hồi và khoảng thời gian giữa các prompt. Ví dụ, `response_answer_suggestion_ratio` là số phản hồi nhãn Answer-Suggestion chia cho tổng prompt theo dictionary. Nhóm B là biểu diễn tối thiểu có ý nghĩa đối với câu hỏi “liệu dấu vết tương tác GenAI tự nó có dự đoán điểm không?”. Nó không đọc trực tiếp nội dung ngữ nghĩa của từng câu trả lời để đánh giá độ đúng. Trong E0, 48 cột thô còn 47 vì `total_chatbot_responses` trùng chính xác `total_prompts`; không có lý do để coi hai cột đó là hai nguồn thông tin độc lập. [Nguồn: `outputs/feature_dictionary.csv`; `notebooks/05_baseline_ml.ipynb`, ô Markdown 20.]

### 3.5.2. Quá trình thao tác (P)

Nhóm P bổ sung các nhãn `ASK_CHATBOT`, `READ_FEEDBACK`, `READING`, `REREADING`, `WRITE`, `PASTE`, `NAVIGATION` và các hành động khác sau ánh xạ từ nhãn raw. Mỗi hành động có thể có số lần và tỷ lệ trong `total_system_actions`; các ratio chéo như `paste_per_write` đo số lần paste trên số lần write theo công thức dictionary. `log1p_navigation_count` nén độ lệch của số thao tác chuyển trang; `task_duration_minutes` là chênh lệch thời điểm cuối và đầu, không phải thời gian làm việc liên tục. P kiểm tra giả thuyết biểu diễn rằng quá trình quanh chatbot có thông tin ngoài số prompt; nó không cho biết vì sao sinh viên đọc hoặc viết nhiều. [Nguồn: `outputs/feature_dictionary.csv`, các hàng `navigation_count`, `paste_per_write`, `task_duration_minutes`; `notebooks/04_feature_engineering.ipynb`, mục 4.3–4.6.]

Dictionary không có cột thời gian lưu lại trên một trang hay một tài liệu được xác minh như **dwell time**; `task_duration_minutes` và `avg_event_gap_seconds` chỉ là khoảng quan sát giữa timestamp. Vì vậy báo cáo không đổi tên chúng thành thời gian tập trung đọc hoặc viết. [Nguồn: `outputs/feature_dictionary.csv`, các dòng `task_duration_minutes/avg_event_gap_seconds` và cột `notes`.]

### 3.5.3. Chuỗi hành động (S)

S dùng thứ tự timestamp để tạo đặc trưng tóm tắt (số sự kiện thô/gộp, tỷ lệ giảm khi gộp) và số bigram/trigram. Ví dụ, dãy thô `ask, ask, feedback, write` được gộp thành `ask, feedback, write`, làm `ask_to_feedback_count` và `ask_feedback_write_count` tăng một. Đây là ví dụ giải thích **quy tắc tính**, không phải một dòng dữ liệu được khẳng định đã quan sát. Phase 7 còn kiểm tra độ nhạy khi chỉ dùng các transition features: `B+S_transition` có MAE 1,5277, cao hơn B 1,5229; điều này không hỗ trợ kết luận chỉ thêm chuyển tiếp sẽ giúp dự đoán trong cấu hình đã thử. [Nguồn: `outputs/feature_dictionary.csv`; `outputs/phase7_sequence_sensitivity.csv`, `configuration/mean_MAE`; `notebooks/07_ablation_study.ipynb`, mục 7.12.]

Không phải mọi chuyển tiếp đều phổ biến như `ask→feedback`. Trong `outputs/feature_quality_report.csv` (dòng `dataset=improved`), `reading_ask_feedback_count` bằng 0 ở 66,91% sinh viên. Hai cột `ask_feedback_paste_count` và `ask_feedback_paste_ratio` bằng 0 ở toàn bộ 275 người nên bị nhận diện là cột hằng và loại khỏi tập E7. Sự thưa và hằng này cho thấy việc xây nhiều transition có thể tăng số chiều mà không tăng lượng thông tin hữu dụng; nó là lý do phải kiểm tra chất lượng từng cột trước khi diễn giải một nhóm S chung. Ngược lại, `ask_to_feedback_count` không thưa theo cùng báo cáo. Do đó, không nên gọi toàn bộ S là “dữ liệu thưa” theo một nghĩa đồng nhất. [Nguồn: `outputs/feature_quality_report.csv`, các cột `feature_name/zero_pct/constant_flag/sparse_flag`; `outputs/audit_feature_counts.csv`, dòng Improved.]

### 3.5.4. Chú thích (A)

Hai cột A được rút từ annotation log: số hàng chú thích và chỉ báo có ít nhất một chú thích. A cung cấp thông tin về sự hiện diện của thao tác ghi dấu, không đánh giá tính sâu sắc của chú thích. Vì có rất ít cột, E3 và E5 giúp xem A có thay đổi sai số khi đi cùng B hoặc B+P; chúng không cô lập tác dụng nhân quả của việc chú thích. [Nguồn: `outputs/feature_dictionary.csv`, các hàng `annotation_count`, `used_annotation`; `outputs/phase7_feature_group_audit.csv`, E3/E5.]

`annotation_count` bằng 0 ở 46,55% người trong bảng Improved, theo `outputs/feature_quality_report.csv`. Điều đó khiến biến chỉ báo `used_annotation` có ý nghĩa mô tả “có/không” bên cạnh số lượng, nhưng cả hai cùng bắt nguồn từ một hành động và có thể trùng lặp thông tin. Một permutation importance dương của `annotation_count` trong E5 không thể được diễn giải là “nên chú thích để tăng điểm”, bởi nghiên cứu không phân ngẫu nhiên người học vào nhóm chú thích và không đánh giá chất lượng ghi chú. [Nguồn: `outputs/feature_quality_report.csv`, dòng `annotation_count`; `outputs/phase8_permutation_summary.csv`, E5.]

## 3.6. Tiền xử lý cho Machine Learning

Tạo các cột hành vi từ quy tắc xác định trước là một bước tổng hợp dữ liệu; các bước **học thống kê từ phân bố $X$** phải nằm trong train fold. Pipeline Ridge không có controls gồm `SimpleImputer(strategy="median")`, `VarianceThreshold`, `StandardScaler`, rồi `Ridge`. Forest/Boosting dùng imputer và variance filter nhưng không scaling; Dummy dùng imputer và trung bình target train. Với controls, Phase 6 dùng `ColumnTransformer`: median cho numeric, mode rồi one-hot cho categorical, `handle_unknown="ignore"`. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô mã 7; `notebooks/06_improved_ml_comparison.ipynb`, ô mã 6.]

Bản Phase 6–8 lịch sử loại cột hằng/trùng theo toàn bộ $X$ trước outer CV, dù không nhìn $y$. Audit Phase 9 đánh dấu đây là cảnh báo vì quyết định giữ cột có thể dùng phân bố của test fold. Phase 10 đưa `TrainOnlyFeatureFilter` vào pipeline và trong `GridSearchCV`, để inner/outer fit chỉ thấy train của bước tương ứng. Kết quả số học E0–E7 không đổi trong lần kiểm tra này, nhưng báo cáo vẫn ghi rõ cách kiểm định thay vì xóa dấu vết của cảnh báo lịch sử. [Nguồn: `outputs/audit_final_report.md`; `notebooks/remediation_fold_safe.py`, lớp `TrainOnlyFeatureFilter`; `outputs/remediation_final_validation.md`.]

## 3.7. Baseline Machine Learning

Phase 5 fit Dummy, Ridge, Random Forest và Gradient Boosting trên B, dùng cùng phân công outer folds; các bước xử lý phụ thuộc dữ liệu train nằm trong pipeline. Kết quả báo trung bình và độ lệch chuẩn fold, với MAE làm chỉ tiêu chính. Dummy được trình bày riêng là mốc đơn giản, dù nó đạt MAE thấp hơn các mô hình học từ B. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô mã 5, 7–10; `outputs/baseline_model_results.csv`.]

Việc chọn ba mô hình học không dựa trên khẳng định một thuật toán chắc chắn tốt nhất. Ridge cung cấp đối chứng tuyến tính có regularization, hai ensemble cây cho phép quan hệ phi tuyến. Mỗi thuật toán được fit độc lập trên cùng 25 outer splits; inner grid cố định trước khi xem outer test. `baseline_fold_metrics.csv`, `baseline_oof_predictions.csv` và `baseline_best_params.csv` lưu metric theo fold, từng dự đoán held-out và tham số được chọn, cho phép audit phép tổng hợp ở Chương 4.

## 3.8. Improved Machine Learning

Phase 6 đối chiếu Baseline, Baseline+Controls, Improved và Improved+Controls với bốn thuật toán trên cùng outer assignments. Bổ sung controls là so sánh riêng, không là thành phần của ablation B/P/S/A. Các kết quả Improved cho Ridge chỉ gợi ý cải thiện rất nhỏ; không suy ra đóng góp nhân quả của bất kỳ nhóm hành vi nào. [Nguồn: `outputs/phase6_model_results.csv`; `notebooks/06_improved_ml_comparison.ipynb`, mục 6.1, 6.9–6.11.]

Controls gồm sáu biến từ khảo sát trước nhiệm vụ, ví dụ trình độ, chuyên ngành, kinh nghiệm và mức quen thuộc GenAI (`outputs/features_controls.csv`). Mục đích là xem thêm bối cảnh trước nhiệm vụ có thay đổi dự đoán khi giữ thuật toán cố định; chúng không dùng để “điều chỉnh nhân quả” vì thiết kế quan sát và thông tin nền chưa đủ cho một mô hình tác động. Phase 6 tái dùng assignment của Phase 5 và đối chiếu hàng Baseline để bảo đảm sự khác biệt do bộ biểu diễn chứ không do chia dữ liệu mới. [Nguồn: `outputs/features_controls.csv`, các cột; `outputs/phase6_baseline_reproduction_check.csv`; `notebooks/06_improved_ml_comparison.ipynb`, mục 6.1–6.14.]

## 3.9. Ablation Study

**Bảng 3.3. Tám cấu hình Ridge và số predictor sau lọc.**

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

Ablation giữ Ridge, grid alpha, outer assignments và quy tắc tổng hợp metric cố định; chỉ thay nhóm cột đầu vào. E0 là B; E1, E2, E3 lần lượt thêm P, S, A; E4, E5, E6 kết hợp hai nhóm bổ sung; E7 chứa tất cả. Không một cấu hình E0–E7 nào có controls. Việc so E1 với E0 mô tả giá trị tăng thêm của P **trong điều kiện B**, còn so E7 với E5 mô tả việc thêm S **trong điều kiện B+P+A**. Các chênh lệch này phụ thuộc mô hình Ridge và dữ liệu quan sát, không thể nâng thành phát biểu một nhóm hành vi “gây ra” điểm cao hơn. [Nguồn: `notebooks/07_ablation_study.ipynb`, mục 7.4–7.10; `outputs/phase7_feature_group_audit.csv`.]

## 3.10. Interpretation và Robustness

Phase 8 tái fit Ridge E0/E5/E7 trên outer train folds, kiểm tra dự đoán khớp Phase 7 rồi mới tính permutation importance trên outer test (10 hoán vị), hệ số Ridge đã chuẩn hóa, chênh lệch ghép theo fold và sinh viên, phân tích theo vùng điểm và bootstrap 2.000 lần ở cấp sinh viên. Các phép này mô tả mô hình và độ bất định có điều kiện, không chứng minh biến hành vi tác động đến điểm. [Nguồn: `notebooks/08_interpretation_robustness.ipynb`, mục 8.5–8.26; `outputs/phase8_analysis_config.json`.]

Phase 8 còn hoán vị cả nhóm B/P/S/A để tránh chỉ nhìn một cột có thể bị che bởi cột tương quan. Tính ổn định hệ số được mô tả bằng số fold mang dấu dương/âm, không diễn giải hệ số như “thêm một hành động sẽ tăng điểm bao nhiêu”. Sai số theo vùng điểm dùng điểm thật để phân nhóm **sau** khi dự đoán. Phân tích bỏ từng sinh viên khỏi phép tính delta đánh giá độ nhạy của metric, không refit mô hình như leave-one-out CV. Bootstrap 2.000 lần lấy lại ID sinh viên có hoàn lại; mỗi ID mang toàn bộ năm lỗi OOF để giữ cấu trúc lặp. [Nguồn: `notebooks/08_interpretation_robustness.ipynb`, mục 8.16–8.26; `outputs/phase8_influential_student_analysis.csv`.]

## 3.11. Audit và kiểm định kỹ thuật

Phase 9 rà soát bảng dữ liệu, leakage, CV, phép tính metric và claim. Phase 10 đưa lọc hằng/trùng vào train fold, căn khóa 11.000 dự đoán E0–E7 so với bản lịch sử, rồi tái lập từ feature CSV đã xác minh trong workspace sạch dùng Python hiện tại. Quét raw và phát lại thứ tự sự kiện cung cấp bằng chứng về các phép tổng hợp đã kiểm tra; chưa tương đương Run All toàn pipeline từ raw. [Nguồn: `outputs/audit_final_report.md`; `outputs/remediation_final_validation.md`; `outputs/remediation_final_status.json`.]

Quy trình kiểm định có ba tầng. Tầng **artifact** đối chiếu ID, target, số cột, OOF, metric, hash và tính nhất quán giữa Phase 5–8. Tầng **phương pháp** so kết quả lịch sử với fold-safe filter trên đúng outer splits và inner tuning. Tầng **nguồn raw** phát lại các phép đếm/chuyển tiếp để kiểm tra feature provenance. Các tầng này trả lời những câu hỏi khác nhau: số liệu có nhất quán không, cảnh báo preprocessing có làm đổi kết quả không, và phép tổng hợp có khớp raw ở những cột đã xét không. Chúng không thay thế một lần chạy mới xuyên suốt Phase 2–8 trong môi trường package độc lập. [Nguồn: `outputs/audit_final_report.md`; `outputs/remediation_final_validation.md`; `outputs/remediation_final_status.json`.]

# CHƯƠNG 4. THỰC NGHIỆM VÀ ĐÁNH GIÁ

## 4.1. Thiết lập thực nghiệm

Tất cả các bảng metric chính dùng 25 outer folds từ RepeatedKFold 5×5, `random_state=42`; mỗi outer train fold dùng inner KFold 5, shuffle và `random_state=42` để chọn cấu hình theo MAE. Ridge thử alpha 0,01; 0,1; 1; 10; 100; 1000. Dự đoán OOF và assignment được lưu theo `user_id`, `repeat`, `fold`. Đây là đánh giá nội bộ với các test folds lặp, không phải test set ngoài cohort. [Nguồn: `outputs/cv_fold_assignments.csv`; `outputs/phase8_analysis_config.json`; `notebooks/05_baseline_ml.ipynb`, ô mã 5, 7.]

Đối với Random Forest, grid Phase 5–6 gồm bốn cấu hình với `n_estimators` 60/100, `max_depth` None/4/6, `min_samples_leaf` 2/3/5 và `max_features` 0,5/0,7/1,0 ở những tổ hợp định sẵn. Gradient Boosting cũng có bốn cấu hình với `n_estimators` 60/100, `learning_rate` 0,03/0,05/0,1, `max_depth` 1/2/3, `min_samples_leaf` 5/10 và `subsample` 0,8/1,0. Các tập giá trị này **không** là lưới tích Descartes của mọi tổ hợp; mỗi hàng dictionary trong code là một cấu hình được thử. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô mã 7; `notebooks/06_improved_ml_comparison.ipynb`, ô mã 6.]

`outputs/remediation_final_clean_environment.json` ghi Python 3.13.12 cùng NumPy 2.4.3, pandas 3.0.1, scikit-learn 1.9.1 và SciPy 1.17.1 **cho lượt kiểm tra tái lập từ feature CSV**. Tệp này cũng ghi `separately_installed_packages=false`. Repository không chứng minh đó là phiên bản phần mềm khi tạo toàn bộ kết quả lịch sử; báo cáo không gán thông số phần cứng hoặc thời gian chạy mà không có artifact. MAE là chỉ tiêu chính để sắp xếp cấu hình; RMSE và R² được báo song song để nhận diện sai số lớn và chất lượng tương đối trên mỗi fold.

## 4.2. Kết quả khám phá dữ liệu

Trên 275 người, `proposal_score` trải từ 0 đến 15, trung bình 11,812 và trung vị 12,0. Phân tích sai số Phase 8 theo ba vùng điểm cho thấy 121 người nhóm Low, 84 người Middle, 70 người High theo ngưỡng 11,5 và 13,0. Các nhóm này được xác định bằng điểm thật để phân tích sau đánh giá, không phải input mô hình. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô Markdown 20; `outputs/phase8_score_group_error.csv`, `n_students/lower_tertile_cut/upper_tertile_cut`.]

**Bảng 4.1. Các mô tả EDA được lưu trong notebook Phase 3.**

| Chỉ báo | Giá trị | Ý nghĩa trong phân tích |
|---|---:|---|
| `proposal_score`: trung bình; trung vị; Q1–Q3 | 11,812; 12,0; 10,5–13,5 | Điểm tập trung ở vùng cao của thang 0–15. |
| Số điểm ngoại lệ theo quy tắc IQR | 3 | Cần xem sai số vùng điểm thấp, không tự động loại người học. |
| Số prompt; trung vị prompt/người; khoảng | 3.542; 11; 2–64 | Mức hội thoại khác nhau giữa người học. |
| Nhãn `Idea-exploration-Judgement`; `Writing-Advice` | 1.543 (43,56%); 795 (22,44%) | Hai nhãn chiếm phần lớn prompt, nhưng không đo chất lượng hỏi. |
| Số event hệ thống; người có log | 7.542.124; 275 | Event nhiều hơn rất nhiều số đơn vị hồi quy. |
| Spearman `reading_count` với điểm | 0,1219 | Liên hệ đơn biến yếu, không là tác động nhân quả. |

*Nguồn bảng:* `notebooks/03_eda_FIXED.ipynb`, output đã lưu ở ô mã 3, 5, 7, 12; các con số prompt là số lượt trong notebook EDA, không thay thế đếm theo bảng feature nếu quy tắc khác.

![Hình 4.1. Phân bố và boxplot điểm đề xuất.](figures/eda_score_distribution.png)

*Hình 4.1.* Nguồn: ảnh lưu trong output ô 3 của `notebooks/03_eda_FIXED.ipynb`, trích xuất nguyên ảnh bằng `reports/make_report_figures.py`. Phần lớn điểm nằm khoảng 10–15, song vẫn có những điểm thấp. Hình này giải thích vì sao chỉ báo lỗi trung bình có thể che lỗi lớn ở sinh viên vùng thấp.

![Hình 4.2. Phân bố số prompt và nhãn ý định.](figures/eda_dialogue_intents.png)

*Hình 4.2.* Nguồn: output ô 5 của `notebooks/03_eda_FIXED.ipynb`, trích xuất bằng `reports/make_report_figures.py`. Số lượt hỏi phân tán; nhãn Judgement và Writing-Advice thường gặp. Điều này hỗ trợ tách đặc trưng tần suất khỏi tỷ lệ mục đích hội thoại, song không nói nhãn nào làm điểm tăng.

![Hình 4.3. Phân bố nhóm sự kiện hệ thống.](figures/eda_process_actions.png)

*Hình 4.3.* Nguồn: output ô 8 của `notebooks/03_eda_FIXED.ipynb`. `READ_FEEDBACK_CHATBOT`, `WRITE_ESSAY` và `READING_MATERIALS` có số event lớn nhất trong nhóm hiển thị; các hành động annotation/paste ít gặp hơn. Thang số lần rất lệch, là cơ sở thực tế cho ratio và log1p trong Phase 4.

![Hình 4.4. Tương quan Spearman giữa các chỉ báo EDA và điểm.](figures/eda_correlations.png)

*Hình 4.4.* Nguồn: output ô 13 của `notebooks/03_eda_FIXED.ipynb`. Tương quan với điểm thấp hơn nhiều so với tương quan giữa một số predictor với nhau; `prompt_Revise` và `revise_count` trùng hoàn toàn trong bảng EDA. Đây là dấu hiệu cần chú ý tới cột trùng và đa cộng tuyến, không là kết luận rằng mọi biến đều vô ích trong mô hình đa biến.

## 4.3. Kết quả Baseline

**Bảng 4.2. Kết quả 25 outer folds trên B (đơn vị MAE/RMSE: điểm).**

| Mô hình | MAE | RMSE | R² |
|---|---:|---:|---:|
| DummyRegressor | 1,5191 | 1,9795 | -0,0539 |
| Ridge | 1,5229 | 1,9970 | -0,0721 |
| Gradient Boosting | 1,5577 | 2,0371 | -0,1235 |
| Random Forest | 1,5939 | 2,0656 | -0,1666 |

*Nguồn bảng:* `outputs/baseline_model_results.csv`, cột `model/mean_MAE/mean_RMSE/mean_R2`. Dummy có MAE nhỏ nhất trong bốn hàng; không thể kết luận các đặc trưng B đã tạo lợi thế dự đoán so với mốc đơn giản. Ridge tiếp tục được dùng làm thuật toán học cố định cho câu hỏi so sánh biểu diễn. Các R² âm củng cố việc hiệu quả dự đoán vẫn yếu.

Trên thang 15 điểm, MAE Dummy 1,5191 tương đương sai số tuyệt đối trung bình khoảng 1,52 điểm cho một dự đoán held-out; Ridge là 1,5229. Tỷ lệ MAE/thang điểm khoảng 10% chỉ là cách quy đổi đơn vị, không là tỷ lệ “chính xác 90%”. RMSE Dummy cũng thấp nhất trong bốn thuật toán, cho thấy đổi sang lỗi bình phương không đảo kết luận baseline. Dù Ridge là mô hình học tốt nhất theo MAE trong ba mô hình học, nó vẫn thua Dummy khoảng 0,0039 điểm MAE và chỉ thắng Dummy 11/25 fold ghép. [Nguồn: `outputs/baseline_model_results.csv`, `mean_MAE/mean_RMSE`; `notebooks/05_baseline_ml.ipynb`, ô Markdown 20.]

Một điểm phương pháp cần giữ là việc chọn Ridge cho Phase 7 không phải chứng cứ baseline đã thành công. Nó là quyết định giữ **cùng thuật toán học** để so nhóm đặc trưng, vì Dummy không sử dụng predictor và không thể trả lời liệu thêm P/S/A có ích hay không. Sự hiện diện của mốc Dummy trong mọi so sánh chính giữ cho kết quả ablation không bị diễn giải theo chiều chỉ “đánh bại một Ridge baseline yếu”.

Độ lệch chuẩn MAE giữa 25 folds là 0,1490 cho Dummy, 0,1573 cho Ridge, 0,1580 cho Gradient Boosting và 0,1370 cho Random Forest. Những giá trị này lớn hơn nhiều chênh lệch mean MAE giữa Dummy và Ridge; cách chia và thành phần test có ảnh hưởng đáng kể đến lỗi của từng fold. Tuy vậy, vì folds từ năm lần lặp chia sẻ người học, không thể lấy 25 fold làm 25 quan sát độc lập rồi lập một khoảng tin cậy t thông thường. [Nguồn: `outputs/baseline_model_results.csv`, `std_MAE/n_folds`; `notebooks/05_baseline_ml.ipynb`, ô Markdown 20.]

Một số điểm rất thấp, gồm 0, 3,5 và 5,0, được giữ lại thay vì xem là lỗi dữ liệu và loại bỏ. Dummy luôn dự đoán quanh trung bình train, nên những trường hợp này dễ có sai số lớn; các mô hình học từ B cũng chưa cải thiện rõ theo MAE. Bài học từ baseline là phải xem **phân bố sai số theo điểm thật** song song với một metric toàn tập, được triển khai ở Phase 8. [Nguồn: `notebooks/05_baseline_ml.ipynb`, ô Markdown 20; `outputs/baseline_error_analysis.csv`, `score_group/absolute_error`.]

## 4.4. Kết quả Improved

**Bảng 4.3. Ridge trong bốn biểu diễn Phase 6.**

| Biểu diễn | MAE | RMSE | R² |
|---|---:|---:|---:|
| Baseline | 1,5229 | 1,9970 | -0,0721 |
| Baseline+Controls | 1,5189 | 2,0038 | -0,0802 |
| Improved | 1,5152 | 1,9843 | -0,0623 |
| Improved+Controls | 1,5106 | 1,9899 | -0,0687 |

*Nguồn bảng:* `outputs/phase6_model_results.csv`, lọc `model=Ridge`, cột `experiment/mean_MAE/mean_RMSE/mean_R2`. Improved+Controls có MAE nhỏ nhất trong bảng này, nhưng RMSE và R² không đồng thời tốt nhất. Bảng 4.3 không dùng để chọn E5; E5 thuộc không gian tám cấu hình không có controls ở Phase 7.

**Bảng 4.4. MAE trung bình của cả bốn thuật toán trong Phase 6.**

| Biểu diễn | Dummy | Ridge | Random Forest | Gradient Boosting |
|---|---:|---:|---:|---:|
| Baseline | 1,5191 | 1,5229 | 1,5939 | 1,5577 |
| Baseline+Controls | 1,5191 | 1,5189 | 1,5811 | 1,5511 |
| Improved | 1,5191 | 1,5152 | 1,5665 | 1,5698 |
| Improved+Controls | 1,5191 | 1,5106 | 1,5602 | 1,5620 |

*Nguồn bảng:* `outputs/phase6_model_results.csv`, `experiment/model/mean_MAE`. Dummy không thay đổi theo biểu diễn vì chỉ dự đoán mean target train. Ridge giảm MAE khi chuyển Baseline→Improved khoảng 0,0077, nhưng chỉ thắng ở 14/25 fold ghép; Random Forest cũng giảm MAE khoảng 0,0274, còn Gradient Boosting **tăng** MAE khoảng 0,0121. Do vậy, thêm đặc trưng không cải thiện nhất quán mọi thuật toán. [Nguồn: `notebooks/06_improved_ml_comparison.ipynb`, ô Markdown 19; `outputs/phase6_paired_comparison.csv`.]

Với Ridge, thêm controls vào Improved giảm MAE từ 1,5152 xuống 1,5106 nhưng RMSE tăng từ 1,9843 lên 1,9899 và R² giảm từ -0,0623 xuống -0,0687. Cách đọc đúng là tín hiệu nhỏ và phụ thuộc metric, không là bằng chứng các biến nền gây tác động lên kết quả. Trong cả bốn biểu diễn, RMSE của Dummy 1,9795 vẫn thấp hơn Ridge; mọi R² trung bình của các mô hình học trong bảng Phase 6 âm. [Nguồn: `outputs/phase6_model_results.csv`, các cột `mean_RMSE/mean_R2`.]

## 4.5. Kết quả Ablation E0–E7

**Bảng 4.5. Ridge theo nhóm đặc trưng (trung bình 25 outer folds).**

| Mã | Nhóm | Predictor dùng | MAE | RMSE | R² | ΔMAE so E0 | Thắng/thua E0 |
|---|---|---:|---:|---:|---:|---:|---:|
| E0 | B | 47 | 1,5229 | 1,9970 | -0,0721 | 0,0000 | — |
| E1 | B+P | 86 | 1,5159 | 1,9898 | -0,0664 | -0,0070 | 17/8 |
| E2 | B+S | 84 | 1,5254 | 1,9913 | -0,0677 | +0,0024 | 10/15 |
| E3 | B+A | 49 | 1,5206 | 1,9966 | -0,0716 | -0,0023 | 20/5 |
| E4 | B+P+S | 123 | 1,5188 | 1,9857 | -0,0639 | -0,0041 | 13/12 |
| E5 | B+P+A | 88 | 1,5126 | 1,9884 | -0,0648 | -0,0104 | 18/7 |
| E6 | B+S+A | 86 | 1,5223 | 1,9905 | -0,0668 | -0,0006 | 11/14 |
| E7 | B+P+S+A | 125 | 1,5152 | 1,9843 | -0,0623 | -0,0077 | 14/11 |

*Nguồn bảng:* `outputs/phase7_ablation_results.csv`, cột `experiment_id/feature_groups/mean_MAE/mean_RMSE/mean_R2/delta_MAE_vs_E0/folds_win_E0/folds_lose_E0`; `outputs/phase7_feature_group_audit.csv`, `n_final_features`. Số liệu làm tròn bốn chữ số thập phân. E5 có MAE thấp nhất trong **tám cấu hình này**; E7 có RMSE thấp nhất trong bảng. E2 cho thấy việc chỉ thêm S vào B làm MAE cao hơn. Không có bằng chứng về lợi ích tăng thêm ổn định của S. Mọi R² trung bình vẫn âm, và E5 được chọn sau khi xem nhiều cấu hình; “thấp nhất đã quan sát” không đồng nghĩa với vượt trội đã được chứng minh.

![Hình 4.5. MAE trung bình của tám cấu hình Ridge và mốc Dummy.](figures/ablation_mean_mae.png)

*Hình 4.5.* Nguồn: `outputs/phase7_ablation_results.csv`, `mean_MAE` và `outputs/baseline_model_results.csv`, Dummy `mean_MAE`; vẽ bằng `reports/make_report_figures.py`. Trục tung được phóng để thấy các chênh lệch nhỏ; **không** bắt đầu từ 0, nên cần đọc số ghi trên từng điểm. E5 thấp nhất nhưng cách E7 chỉ khoảng 0,0027 điểm MAE.

Số predictor không quyết định thứ hạng: E7 dùng 125 cột và kém E5 dùng 88 cột theo MAE, còn E2 dùng 84 cột vẫn kém E0 dùng 47. E3 thắng E0 ở 20/25 fold nhưng lợi thế mean MAE chỉ 0,0023; số fold thắng một mình không phản ánh kích thước cải thiện. Phân tích chỉ dùng transition features cho S cũng không đảo kết luận: `B+S_transition` có MAE 1,5277, `B+P+S_transition` 1,5198, so với B 1,5229 và B+P 1,5159. [Nguồn: `outputs/phase7_sequence_sensitivity.csv`, `configuration/mean_MAE`; `outputs/phase7_ablation_results.csv`.]

## 4.6. Giải thích mô hình

Trong E5, ba đặc trưng có mean permutation importance lớn nhất là `task_duration_minutes` (0,006440), `annotation_count` (0,003235) và `log1p_navigation_count` (0,002890) điểm MAE. Hoán vị cả nhóm làm MAE E5 tăng trung bình 0,014642 với P, 0,008257 với B và 0,003441 với A. Các giá trị nhỏ, chịu ảnh hưởng tương quan giữa predictor và cấu hình mô hình. [Nguồn: `outputs/phase8_permutation_summary.csv`, E5, `mean_importance_MAE`; `outputs/phase8_summary.csv`, `finding=group_importance`.]

**Bảng 4.6. Năm cột có mean permutation importance cao nhất trong E5.**

| Đặc trưng | Nhóm | Tăng MAE khi hoán vị | Fold dương/25 |
|---|---|---:|---:|
| `task_duration_minutes` | P | 0,006440 | 20 |
| `annotation_count` | A | 0,003235 | 22 |
| `log1p_navigation_count` | P | 0,002890 | 20 |
| `response_answer_suggestion_ratio` | B | 0,002590 | 20 |
| `avg_event_gap_seconds` | P | 0,002328 | 22 |

*Nguồn bảng:* `outputs/phase8_permutation_summary.csv`, E5, sắp theo `mean_importance_MAE`, cột `feature_name/feature_group/positive_folds`. Độ lớn ở thang phần nghìn điểm MAE; khác biệt vài phần nghìn không chứng minh tầm quan trọng giáo dục của một hành vi.

![Hình 4.6. Các đặc trưng có permutation importance cao nhất.](../outputs/phase8_figure_01_top_features.png)

*Hình 4.6.* Nguồn: `outputs/phase8_figure_01_top_features.png`, tạo từ kết quả Phase 8. Trục importance biểu thị thay đổi MAE khi hoán vị trên outer test; không là hệ số nhân quả. Cùng một đặc trưng có thể được mô hình sử dụng nhưng không làm giảm MAE tổng thể khi thêm cả nhóm, do thông tin chồng lấn và nhiễu.

![Hình 4.7. Permutation importance theo nhóm.](../outputs/phase8_figure_03_groups.png)

*Hình 4.7.* Nguồn: `outputs/phase8_figure_03_groups.png`; bảng số tương ứng ở `outputs/phase8_group_importance.csv` và `outputs/phase8_summary.csv`. Trong E5, P có importance quan sát cao hơn B và A; trong E7, S cũng có giá trị dương, nhưng E7 vẫn kém E5 theo MAE. Importance **bên trong một mô hình đã fit** khác với hiệu quả tăng thêm khi đưa nhóm vào một mô hình mới.

Hệ số Ridge chuẩn hóa bổ sung một góc nhìn khác: `task_duration_minutes` có mean coefficient +0,0501 và dấu dương 25/25 fold; `response_answer_suggestion_ratio` có -0,0368 và dấu âm 25/25. Dấu ổn định là một đặc tính của fit trên các fold lặp, **không** cho phép nói thời gian làm bài làm điểm tăng hoặc tỷ lệ gợi ý làm điểm giảm. Cả hai cột có thể phản ánh các điều kiện nền chưa đo hoặc phụ thuộc vào cột tương quan. [Nguồn: `outputs/phase8_coefficient_stability.csv`, E5, `mean_coefficient/positive_folds/negative_folds`; [3].]

![Hình 4.8. Hệ số Ridge chuẩn hóa qua 25 folds của E5.](../outputs/phase8_figure_02_coefficients.png)

*Hình 4.8.* Nguồn: `outputs/phase8_figure_02_coefficients.png`; dữ liệu ở `outputs/phase8_coefficient_stability.csv`. Hình cho thấy phân bố hệ số của các cột được chọn trong 25 lần fit; chúng không là mức thay đổi điểm do một hành động đơn lẻ.

## 4.7. Độ vững và phân tích sai số

**Bảng 4.7. Bootstrap 2.000 lần ở cấp 275 sinh viên cho ΔMAE (ứng viên − đối chứng).**

| So sánh | ΔMAE quan sát | Khoảng percentile 95% |
|---|---:|---:|
| E5 − E0 | -0,01036 | [-0,03123; 0,01100] |
| E5 − Dummy | -0,00651 | [-0,03949; 0,02650] |
| E5 − E7 | -0,00268 | [-0,01615; 0,01030] |

*Nguồn bảng:* `outputs/phase8_bootstrap_uncertainty.csv`, `candidate/reference/observed_delta_MAE/ci_2_5/ci_97_5/n_students/n_bootstrap`. Cả ba khoảng chứa 0. Đây là bất định có điều kiện trên cohort, các mô hình đã fit và việc chọn E5 sau khi xem các cấu hình; không phải kiểm định xác nhận độc lập.

Chênh lệch E5−Dummy âm ở 13/25 fold và dương ở 12/25; E5−E0 âm ở 18/25. Điều này giải thích vì sao một mean delta âm không đủ mô tả độ vững so với mốc đơn giản. `outputs/phase8_influential_student_analysis.csv` cho thấy phép loại contribution của từng người khỏi delta không đảo dấu ở ba cặp E5−E0, E5−Dummy, E5−E7; tuy nhiên phép này **không refit** nên chỉ kiểm tra độ nhạy của metric đã có. [Nguồn: `outputs/phase8_summary.csv`, các dòng `fold_delta`; `outputs/phase8_influential_student_analysis.csv`, cột `sign_reversal`.]

![Hình 4.9. Phân bố bootstrap của chênh lệch MAE E5−Dummy.](../outputs/phase8_figure_05_bootstrap_dummy.png)

*Hình 4.9.* Nguồn: `outputs/phase8_figure_05_bootstrap_dummy.png`; khoảng percentile tương ứng ở `outputs/phase8_bootstrap_uncertainty.csv`. Biểu đồ cho thấy phân bố resample của E5−Dummy, vạch đỏ là chênh lệch quan sát và vạch đen là 0. Khoảng 95% cắt qua 0, phù hợp với nhận định chưa có bằng chứng xác nhận lợi thế ổn định.

Phân tích theo nhóm điểm cho E5 cho thấy MAE trung bình sinh viên ở Low là 1,7287, Middle 0,6784, High 2,1398. Sai số cao ở vùng cực trị gợi ý dự đoán co về vùng giữa; đây là mô tả lỗi, không là kiểm định phân nhóm công bằng. [Nguồn: `outputs/phase8_score_group_error.csv`, E5, `n_students/mean_student_OOF_MAE/mean_signed_error`.]

**Bảng 4.8. Sai số E5 và Dummy theo vùng điểm thật.**

| Vùng điểm | Số sinh viên | MAE E5 | MAE Dummy | Sai số có dấu E5 |
|---|---:|---:|---:|---:|
| Low | 121 | 1,7287 | 1,7250 | +1,7166 |
| Middle | 84 | 0,6784 | 0,6983 | -0,6503 |
| High | 70 | 2,1398 | 2,1480 | -2,1382 |

*Nguồn bảng:* `outputs/phase8_score_group_error.csv`, `score_group/model/n_students/mean_student_OOF_MAE/mean_signed_error`. Sai số có dấu là $\hat y-y$: dương ở Low nghĩa dự đoán cao hơn điểm thật; âm ở High nghĩa thấp hơn. E5 cải thiện một phần ở Middle/High nhưng kém Dummy nhẹ ở Low. Vì nhóm được xác định từ điểm thật sau đánh giá, bảng này không thể dùng để phân nhóm người học trước khi biết điểm.

![Hình 4.10. Sai số theo vùng điểm thật.](../outputs/phase8_figure_06_score_groups.png)

*Hình 4.10.* Nguồn: `outputs/phase8_figure_06_score_groups.png`; bảng số gốc `outputs/phase8_score_group_error.csv`. Lỗi lớn ở hai vùng cực trị làm rõ hạn chế thực tế bị che bởi một MAE toàn tập.

![Hình 4.11. Chênh lệch lỗi của E5 so với E0 ở cấp sinh viên.](../outputs/phase8_figure_04_student_delta.png)

*Hình 4.11.* Nguồn: `outputs/phase8_figure_04_student_delta.png`; bảng số `outputs/phase8_student_errors.csv`, cột `delta_E5_vs_E0`. Mỗi cột histogram đếm **sinh viên**, sau khi gộp năm lỗi OOF của cùng người. Phân bố có cả giá trị âm lẫn dương: lợi ích trung bình của E5 không có nghĩa mọi sinh viên được dự đoán tốt hơn. Đường mean nằm rất gần 0 so với độ trải theo người.

![Hình 4.12. Chênh lệch MAE ghép theo outer fold.](../outputs/phase8_figure_07_fold_deltas.png)

*Hình 4.12.* Nguồn: `outputs/phase8_figure_07_fold_deltas.png`; bảng số `outputs/phase8_fold_robustness.csv`, `candidate/reference/repeat/fold/delta_MAE`. Hình cho thấy các so sánh E5−E0, E7−E0, E5−E7 và E5−Dummy có fold nghiêng theo cả hai chiều. Đây là phân bố mô tả của 25 test folds **chồng lấn giữa các repeat**, không phải cơ sở cho một kiểm định độc lập trên 25 mẫu.

Hai hình trên bổ sung hai góc nhìn cho bảng bootstrap. Hình 4.11 hỏi chênh lệch được phân bố **giữa người học** như thế nào; Hình 4.12 hỏi chênh lệch thay đổi **giữa các lần chia fold** ra sao. Bootstrap ở Bảng 4.7 lấy mẫu lại cấp sinh viên, không trực tiếp lấy 25 fold làm đơn vị độc lập. Việc E5 thắng E0 ở 18 fold nhưng chỉ thắng Dummy ở 13 fold phù hợp với mức chênh lệch rất nhỏ: kết quả phụ thuộc đối chứng được chọn, và đối chứng quan trọng nhất cho giá trị ứng dụng vẫn là Dummy. [Nguồn: `outputs/phase8_summary.csv`, các dòng `fold_delta`; `outputs/phase8_bootstrap_uncertainty.csv`.]

## 4.8. Audit và khả năng tái lập

**Bảng 4.9. Tình trạng kiểm định chính.**

| Nội dung | Kết quả đã lưu | Cách dùng trong báo cáo |
|---|---|---|
| Lọc hằng/trùng trong train fold, E0–E7 | 8/8 PASS; 11.000 OOF khớp khóa, 0 dự đoán đổi >1e-10; max sai khác 1,776e-15 | Có thể dùng bảng Phase 7 với giới hạn. |
| Tái lập từ feature CSV đã xác minh | PASS trong workspace sạch với Python hiện tại | Chỉ khẳng định phạm vi này. |
| Quét raw và kiểm tra sequence | 7.542.124 trace events; 11.275 ô sequence kiểm tra, 0 sai lệch | Bằng chứng cho phép tổng hợp đã đối chiếu. |
| Run All từ raw đến Phase 8; môi trường package độc lập | NOT VERIFIED | Không khẳng định tái lập đầu cuối. |
| Khóa danh tính độc lập; timestamp nộp bài; external cohort | Chưa có bằng chứng xác minh | Giữ diễn giải hồi cứu và nội bộ. |

*Nguồn bảng:* `outputs/remediation_final_validation.md`; `outputs/remediation_final_comparison.csv`, `status/n_changed_predictions/max_abs_OOF_prediction_difference`; `outputs/remediation_sequence_summary.json`; `outputs/remediation_final_status.json`; `outputs/remediation_final_issue_register.csv`. Phase 9 từng đánh dấu dự án NOT READY do cảnh báo lọc toàn tập và nguồn raw; Phase 10 đã giải quyết phần **sai khác số học E0–E7** nhưng không giải quyết mọi giới hạn dữ liệu và tái lập. [Nguồn lịch sử: `outputs/audit_final_report.md`; `outputs/remediation_final_report.md`.]

So sánh fold-safe có 8/8 cấu hình PASS, 11.000 dự đoán OOF căn theo `(experiment_id,user_id,repeat,fold)`, không có dự đoán đổi trên ngưỡng 1e-10; sai khác lớn nhất khoảng 1,78×10⁻¹⁵. Best alpha và số cột giữ lại cũng không đổi ở mọi fold. Đây là bằng chứng mạnh cho việc **cảnh báo lọc toàn tập không làm sai khác kết quả Phase 7 trong lần kiểm tra hiện có**. Nó không xác minh các cấu hình hoặc phương pháp chưa chạy, và không biến các ước lượng CV thành kiểm định ngoài cohort. [Nguồn: `outputs/remediation_final_comparison.csv`, `n_changed_predictions/n_changed_best_params`; `outputs/remediation_final_validation.md`.]

Tái lập trong workspace sạch đã fit lại từ các feature CSV được xác minh với Python hiện tại và khớp 11.000 OOF với lượt remediation, max sai khác 0 theo artifact. Không có bằng chứng cho một lần chạy Phase 2–8 từ raw workbooks trong môi trường package cài độc lập. Quét 7.542.124 trace events và phát lại 11.275 ô sequence là kiểm tra nguồn có giá trị, song câu hỏi “sự kiện có xảy ra trước khi nộp?” vẫn không thể trả lời khi file proposal thiếu completion timestamp. Vì vậy trạng thái kiểm định là **dùng được các con số E0–E7 cho báo cáo nội bộ hồi cứu có giới hạn**, không phải “tái lập đầu cuối hoàn toàn”. [Nguồn: `outputs/remediation_final_clean_comparison.csv`; `outputs/remediation_final_clean_environment.json`; `outputs/remediation_final_status.json`; `outputs/remediation_sequence_summary.json`.]

Audit Phase 9 kiểm tra ba lớp rò rỉ cần phân biệt. Ở lớp **target**, báo cáo audit không tìm thấy `proposal_score`, rubric, nội dung proposal cuối hoặc survey sau nhiệm vụ trong ma trận predictor. Ở lớp **tiền xử lý**, việc lọc cột hằng/trùng trên toàn $X$ được đánh dấu `WARNING`; Phase 10 xử lý bằng so sánh fold-safe. Ở lớp **thời gian**, Phase 9 cảnh báo đặc trưng hành vi tổng hợp toàn bộ log; Phase 10 xác nhận workbook proposal không có mốc hoàn thành để phân định trước/sau nộp. Khắc phục cảnh báo thứ hai không tự động giải quyết cảnh báo thứ ba. [Nguồn: `outputs/audit_leakage_review.csv`, các dòng `target/CV preprocessing/temporal`; `outputs/remediation_final_issue_register.csv`, RF-01, RF-05.]

Về nguồn và tính toàn vẹn, kiểm tra raw đối chiếu số lượt hội thoại, annotation, target và count/ratio Process với bảng đã lưu mà không thấy chênh lệch trong phạm vi kiểm tra. Kiểm tra sequence phát lại thứ tự 7.542.124 event theo timestamp và thứ tự hàng nguồn, kể cả 339.231 cặp timestamp bằng nhau; 11.275 ô feature đã đối chiếu đều khớp. Kiểm tra hash 69/69 file lịch sử trong Phase 10 xác nhận các artifact liên quan không bị thay đổi trong quá trình remediation. Các kết quả này giúp truy vết số liệu báo cáo, song không thay cho một bộ package độc lập và lần Run All từ raw. [Nguồn: `outputs/remediation_raw_provenance_checks.csv`; `outputs/remediation_sequence_summary.json`; `outputs/remediation_final_validation.md`, mục “Toàn vẹn và việc còn lại”.]

## 4.9. Thảo luận

Kết quả cho thấy tín hiệu dự đoán, nếu có, rất nhỏ so với sai số khoảng 1,5 điểm và mốc Dummy. E5 thấp nhất theo MAE trong tám cấu hình, song lợi thế so E0 và Dummy chỉ khoảng 0,010 và 0,007 điểm; các khoảng bootstrap chứa 0. R² trung bình âm ở mọi cấu hình. Đặc trưng P có importance quan sát, nhưng việc hoán vị không xác lập cơ chế gây ra điểm tốt hơn. [Nguồn: Bảng 4.2, 4.5, 4.7; `outputs/phase8_summary.csv`.]

Giới hạn chủ yếu gồm 275 sinh viên ở một bối cảnh FLoRA, tỷ lệ predictor/người cao, nhiều predictor liên quan nhau, E5 được chọn từ nhiều cấu hình, sự kiện có thể không có mốc trước nộp bài, và chưa có kiểm định ngoài cohort. Phase 10 không thấy sai lệch trong các phép kiểm tra raw/sequence nhưng `user_id` trong log chưa được đối chiếu với nguồn danh tính độc lập. [Nguồn: `outputs/remediation_final_validation.md`; `outputs/remediation_final_issue_register.csv`, RF-04–RF-06.]

**Trả lời RQ1.** Trong Baseline B, không mô hình học nào có MAE trung bình thấp hơn Dummy. Điều đó cho thấy dấu vết hội thoại B trong các thuật toán và tuning đã thử chưa đem lại lợi ích dự đoán rõ ràng so với trung bình train; không chứng minh “hội thoại AI không liên quan đến học tập”. **Trả lời RQ2.** Một số tổ hợp thêm P/A có MAE quan sát thấp hơn E0, E5 thấp nhất trong tám tổ hợp Ridge, còn S không cho cải thiện MAE nhất quán. **Trả lời RQ3.** Phân tích importance xác định cột mô hình dùng, nhưng chênh lệch E5 rất nhỏ và khoảng bootstrap chứa 0; do đó chưa đủ bằng chứng gọi E5 là mô hình hiệu quả hay vượt trội ở quần thể mới.

Một cách giải thích **có thể** cho kết quả yếu là điểm proposal phụ thuộc vào chất lượng lập luận, kiến thức nền và điều kiện nhiệm vụ mà các phép đếm sự kiện không đo trực tiếp; đây là giả thuyết suy luận, chưa được kiểm nghiệm bởi nghiên cứu này. Một khả năng khác là 125 predictor so với 275 người tạo nhiễu và quá khớp trong một số thuật toán, phù hợp với việc Gradient Boosting kém hơn khi mở rộng biểu diễn, nhưng cũng chưa phải chẩn đoán nhân quả về cơ chế lỗi. Vì thế thảo luận ưu tiên ranh giới của phép đo và đánh giá hơn việc diễn giải hậu nghiệm từng cột có importance dương.

### 4.9.1. Tính hợp lệ của phép đo

Tên đề tài dùng khái niệm rộng “kết quả học tập”, nhưng biến thực tế là điểm của một bản đề xuất dự án. Điểm này có giá trị vì gắn với sản phẩm được chấm, song không đại diện đầy đủ cho hiểu biết lâu dài, kết quả học phần hay năng lực làm việc. Tương tự, `total_prompts` đo số lượt, `task_duration_minutes` đo khoảng từ event đầu đến cuối, và `annotation_count` đo số hàng log; các cột ấy không trực tiếp đo tư duy phản biện, mức tập trung hay chất lượng câu hỏi. Winne [3] và Fan và cộng sự [4] nhắc rằng sự chuyển từ trace sang khái niệm học tập cần lập luận về tính hợp lệ. Trong dự án này, cách diễn giải có thể bảo vệ là **dấu vết quan sát được liên hệ với điểm bài đề xuất trong đánh giá hồi cứu**, chứ chưa phải phát hiện một chiến lược học tập hiệu quả.

Một số cột cùng mô tả một hành vi dưới các dạng đếm, tỷ lệ và log1p; dữ liệu có thể chứa thông tin trùng hoặc tương quan. Phép lọc chỉ loại hằng và trùng chính xác, không loại mọi dạng đồng tuyến tính. Việc importance của P cao trong E5 vì thế cho biết mô hình phụ thuộc vào một nhóm cột P **sau khi đã fit**, không cho biết từng cột P là một cấu trúc lý thuyết riêng. Đây cũng là lý do không đồng nhất “mô hình dùng thông tin” với “thêm thông tin làm MAE giảm đáng kể”. [Nguồn: `outputs/feature_dictionary.csv`, các dòng count/ratio/log1p; `outputs/phase8_group_importance.csv`; [8].]

### 4.9.2. Tính hợp lệ của so sánh mô hình

Nested CV bảo vệ outer test khỏi việc chọn alpha trong mỗi lượt fit, và việc dùng cùng assignments khiến chênh lệch giữa các biểu diễn có thể ghép theo fold. Tuy nhiên, sau khi xem kết quả tám cấu hình E0–E7, việc nhấn mạnh E5 là một quyết định chọn mô hình ở tầng cao hơn. Bootstrap Phase 8 lấy mẫu lại lỗi của các mô hình đã fit và đã chọn; nó không lặp lại toàn bộ quá trình tìm cấu hình ở một cohort mới. Vì vậy khoảng chứa 0 đã là lý do thận trọng, nhưng khoảng đó cũng không phải chứng minh chính thức rằng không có bất kỳ hiệu ứng dự đoán nào. Để xác nhận lợi thế E5 cần đánh giá trên dữ liệu chưa tham gia lựa chọn, như lập luận phương pháp của Cawley và Talbot [7].

R² âm của toàn bộ cấu hình ablation cho một góc nhìn khác với bảng MAE: ngay cả khi E5 thấp hơn Dummy vài phần nghìn điểm MAE, dự đoán trên từng test fold vẫn có tổng lỗi bình phương kém một mốc trung bình xác định theo điểm thật của fold. Hai kết luận không mâu thuẫn vì MAE, RMSE và R² tối ưu hóa/chuẩn hóa khác nhau. Tính cạnh tranh của Dummy cho thấy cần giữ một mốc đơn giản khi đánh giá giá trị thực tế; nếu không, một cải thiện nhỏ so với E0 có thể bị hiểu nhầm là mô hình đã đủ dùng. [Nguồn: `outputs/baseline_model_results.csv`; `outputs/phase7_ablation_results.csv`; `outputs/audit_metric_recalculation.csv`.]

### 4.9.3. Phạm vi khái quát hóa và ứng dụng

FLoRA được thu trong một bối cảnh nhiệm vụ tạo đề xuất khoa học dữ liệu với công cụ hội thoại tích hợp [1]. Dự án chỉ dùng 275 người của bộ dữ liệu đó; không có cohort độc lập hoặc loại nhiệm vụ khác. Người học ở môn, trình độ, nền tảng GenAI hoặc chính sách sử dụng AI khác có thể tạo log và điểm theo quy luật khác. Do vậy, không suy rộng mức MAE, tầm quan trọng của `task_duration_minutes` hay thứ hạng E5 sang lớp học khác. Cũng không thể triển khai kết quả này để tự động chấm bài hoặc can thiệp vào người học khi sai số ở vùng điểm thấp/cao còn lớn và chưa có kiểm định ngoài.

Giới hạn thời gian còn làm rõ điều kiện sử dụng: dù các dấu vết có timestamp, thiếu mốc nộp bài có nghĩa không thể chứng minh mọi predictor đều có trước target ở thời điểm muốn dự đoán. Một hệ thống cảnh báo sớm cần quy định thời điểm dự đoán và chỉ dùng dữ liệu tồn tại trước thời điểm đó; nghiên cứu này chưa làm vậy. Cách ghi **retrospective score prediction** vì thế là ranh giới phương pháp, không chỉ là lựa chọn thuật ngữ. [Nguồn: `outputs/remediation_final_issue_register.csv`, RF-05–RF-06; [6].]

# CHƯƠNG 5. KẾT LUẬN

## 5.1. Tổng kết công việc thực hiện

Dự án đã tạo bảng đặc trưng cấp sinh viên, baseline, so sánh biểu diễn, tám cấu hình ablation và phân tích importance/robustness. Trên 275 sinh viên FLoRA, E5 (B+P+A) cho MAE trung bình 1,5126, thấp nhất trong E0–E7, nhưng chỉ thấp hơn Dummy 0,0065 và có R² trung bình -0,0648. Kiểm định fold-safe cho cả tám cấu hình không phát hiện thay đổi dự đoán vượt ngưỡng 1e-10. [Nguồn: `outputs/phase7_ablation_results.csv`; `outputs/baseline_model_results.csv`; `outputs/remediation_final_validation.md`.]

Luồng công việc đã đi từ kiểm tra dữ liệu và EDA đến 48 cột B, 39 cột P, 39 cột S và 2 cột A; tiếp đó xây baseline bốn thuật toán, so bốn biểu diễn, tám tổ hợp Ridge, phân tích importance/robustness và audit. Mỗi chặng để lại artifact riêng, giúp tách phương pháp đã thực hiện khỏi kế hoạch chưa triển khai. Bài báo FLoRA [1] là nguồn dữ liệu và bối cảnh, trong khi pipeline hồi quy cùng các kết quả số học ở đây là sản phẩm của dự án. [Nguồn: `outputs/feature_dictionary.csv`; `outputs/phase6_model_results.csv`; `outputs/phase7_ablation_results.csv`; `outputs/audit_final_report.md`.]

## 5.2. Đóng góp nghiên cứu

Đóng góp của nghiên cứu là quy trình đánh giá có đối chứng Dummy, cùng outer folds cho các biểu diễn, bảng ablation nhóm B/P/S/A, phân tích sai số và kiểm tra lại tiền xử lý trong train fold. Kết quả hiện chỉ hỗ trợ nhận định mô tả rằng bổ sung P và A cùng B tương ứng với MAE quan sát thấp nhất trong tám cấu hình Ridge. Lợi thế rất nhỏ, không ổn định rõ qua bootstrap, chưa có external validation; do đó không đề xuất dùng mô hình làm công cụ chấm điểm hay can thiệp học tập ở giai đoạn này. [Nguồn: `outputs/phase8_bootstrap_uncertainty.csv`; `outputs/remediation_final_issue_register.csv`.]

Về **quy trình**, dự án lưu outer assignments và OOF theo ID để các Phase 6–8 dùng cùng phép chia; kiểm định fold-safe cuối cùng làm rõ một cảnh báo phương pháp. Về **biểu diễn**, dự án thiết kế các nhóm B/P/S/A và thử những tổ hợp đủ để phân biệt vai trò của nhóm quá trình với chuỗi và annotation trong phạm vi Ridge. Về **bằng chứng thực nghiệm**, dự án báo cả kết quả không thuận lợi: Dummy cạnh tranh mạnh, R² âm, Sequence không đem lại lợi ích tăng thêm nhất quán và E5 chỉ giảm MAE rất nhỏ. Không có đóng góp về thuật toán học máy mới hoặc một hệ thống chấm điểm có thể triển khai ngay.

## 5.3. Hạn chế

Mẫu gồm 275 người từ một loại nhiệm vụ FLoRA, trong khi biểu diễn đầy đủ có 125 cột sau lọc. Nhiều cột cùng phát sinh từ một hoạt động, khiến tác động của từng cột khó tách. Tất cả mean fold R² của các cấu hình ablation âm; lợi thế MAE E5 so Dummy chỉ -0,0065 và các khoảng bootstrap 95% của các so sánh chính đều chứa 0. E5 được chọn sau khi xem tám cấu hình, nên những khoảng bất định có điều kiện chưa điều chỉnh trọn rủi ro selection bias. [Nguồn: `outputs/phase7_ablation_results.csv`; `outputs/phase8_bootstrap_uncertainty.csv`; [7].]

Thời điểm hoàn thành/nộp bài không có trong workbook proposal, nên chưa xác minh được một temporal cutoff trước kết quả; dữ liệu hiện là toàn nhiệm vụ và bài toán chỉ mang tính hồi cứu. ID trong log đã được so với roster nhưng chưa có nguồn danh tính độc lập để xác nhận đúng con người ở ngoài hệ thống ghi log. Chưa có external validation, chưa có Run All từ raw tới Phase 8 trong môi trường package độc lập. Những giới hạn này không đồng nghĩa code hiện có đã sai; chúng xác định mức độ kết luận có thể bảo vệ bằng bằng chứng. [Nguồn: `outputs/remediation_final_validation.md`; `outputs/remediation_final_status.json`; `outputs/remediation_final_issue_register.csv`, RF-02, RF-04–RF-06.]

## 5.4. Hướng phát triển

Cần tài liệu hóa mốc hoàn thành/nộp bài và khóa định danh độc lập nếu muốn đánh giá thời điểm hợp lệ của dấu vết; thực hiện Run All từ raw trong môi trường package được khóa để kiểm tra tái lập đầu cuối. Với timestamp đáng tin, nghiên cứu sau có thể thiết kế dự đoán tại các mốc trước nộp và đánh giá riêng theo từng mốc; hiện không có bằng chứng cho kết quả đó. Với dữ liệu nhiều nhiệm vụ hoặc cohort khác, có thể tách bộ chọn feature/mô hình khỏi bộ kiểm định cuối, xem xét lựa chọn đặc trưng ít chiều hơn và kiểm tra các nhóm hành vi cụ thể. Chỉ khi có thêm dữ liệu và đánh giá độc lập mới nên thử các phương pháp phức tạp hơn để xem chúng có cải thiện ngoài mẫu hay không. [Nguồn cho nhu cầu kiểm định: `outputs/remediation_final_issue_register.csv`; `outputs/remediation_final_status.json`; cơ sở phương pháp selection bias: [7].]

# TÀI LIỆU THAM KHẢO

[1] X. Li, K. Yang, J. Wei, Y. Cheng, D. Gašević và G. Chen, “Dataset of GenAI-Assisted Information Problem Solving in Education,” *Scientific Data*, article in press, 2026. DOI: [10.1038/s41597-026-08054-w](https://doi.org/10.1038/s41597-026-08054-w).

[2] L. Yan, S. Greiff, Z. Teuber và D. Gašević, “Promises and challenges of generative artificial intelligence for human learning,” *Nature Human Behaviour*, vol. 8, pp. 1839–1850, 2024. DOI: [10.1038/s41562-024-02004-5](https://doi.org/10.1038/s41562-024-02004-5).

[3] P. H. Winne, “Construct and consequential validity for learning analytics based on trace data,” *Computers in Human Behavior*, vol. 112, art. 106457, 2020. DOI: [10.1016/j.chb.2020.106457](https://doi.org/10.1016/j.chb.2020.106457).

[4] Y. Fan *et al.*, “Towards investigating the validity of measurement of self-regulated learning based on trace data,” *Metacognition and Learning*, vol. 17, pp. 949–987, 2022. DOI: [10.1007/s11409-022-09291-1](https://doi.org/10.1007/s11409-022-09291-1).

[5] A. Namoun và A. Alshanqiti, “Predicting Student Performance Using Data Mining and Learning Analytics Techniques: A Systematic Literature Review,” *Applied Sciences*, vol. 11, no. 1, art. 237, 2021. DOI: [10.3390/app11010237](https://doi.org/10.3390/app11010237).

[6] J. López-Zambrano, J. A. Lara Torralbo và C. Romero, “Early Prediction of Student Learning Performance Through Data Mining: A Systematic Review,” *Psicothema*, vol. 33, no. 3, pp. 456–465, 2021. DOI: [10.7334/psicothema2021.62](https://doi.org/10.7334/psicothema2021.62).

[7] G. C. Cawley và N. L. C. Talbot, “On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation,” *Journal of Machine Learning Research*, vol. 11, pp. 2079–2107, 2010. [Bài gốc](https://www.jmlr.org/beta/papers/v11/cawley10a.html).

[8] *scikit-learn User Guide / API Reference*, các mục [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html), [Nested cross-validation](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html) và [Permutation importance](https://scikit-learn.org/stable/modules/permutation_importance.html), truy cập khi lập báo cáo.

Thông tin kiểm chứng từng mục ở `reports/reference_verification.md`. Nguồn kết quả **nội bộ** là các notebook Phase 2–10 và CSV/JSON/PNG trong `outputs/`, liệt kê ở từng bảng/hình và trong `reports/figure_table_manifest.md`; chúng không được đánh số như bài báo ngoài. `documents/paper/DACN_NguyenThiThuTrang.pdf` chỉ tham khảo bố cục, không cung cấp số liệu hoặc danh tính cho báo cáo này.

# PHỤ LỤC

## Phụ lục A. Cấu trúc artifact và cách truy số liệu

`data/raw/` giữ các workbook FLoRA; `notebooks/02_data_preparation.ipynb` đến `10_audit_remediation.ipynb` mô tả từng Phase; `outputs/features_*.csv` là bảng cấp sinh viên; `outputs/baseline_*`, `phase6_*`, `phase7_*`, `phase8_*` là kết quả đánh giá; `outputs/audit_*` và `remediation_*` là dấu vết kiểm định. `reports/evidence_inventory.md` và `reports/figure_table_manifest.md` chỉ đường đến cột hoặc cell cho các phát biểu định lượng. Phụ lục này mô tả vị trí bằng chứng để người đọc kiểm tra, không thêm kết quả mới.

## Phụ lục B. Siêu tham số và định nghĩa đặc trưng

Grid Ridge là alpha `[0.01, 0.1, 1, 10, 100, 1000]`; Random Forest và Gradient Boosting có bốn cấu hình định sẵn mỗi mô hình, ghi nguyên trong `notebooks/05_baseline_ml.ipynb` ô mã 7 và được tái dùng ở Phase 6. Danh mục 128 cột thô Improved cùng `source_dataset`, `formula`, `missing_handling` ở `outputs/feature_dictionary.csv`, đối chiếu thành viên nhóm bằng `outputs/phase7_feature_membership_audit.csv`. Thay vì sao chép 128 dòng vào bản thảo, phụ lục dẫn tới bảng đã kiểm định để tránh lệch phiên bản.

## Phụ lục C. Giới hạn kiểm định

Các artifact kiểm tra số học E0–E7 là `outputs/remediation_final_comparison.csv`, `outputs/remediation_final_clean_comparison.csv` và `outputs/remediation_final_validation.md`. Các điểm chưa xác minh được liệt kê ở `outputs/remediation_final_status.json` và `reports/report_v2_review.md`. Phụ lục không mở rộng các trạng thái PASS vượt quá phạm vi được ghi trong chính artifact.

## Phụ lục D. Grid siêu tham số đã sử dụng

**Bảng PL.1. Các cấu hình trong inner CV của Phase 5–6.**

| Mô hình | Mã cấu hình | Tham số được thử |
|---|---|---|
| Dummy | D | `strategy=mean`; không có grid. |
| Ridge | R | `alpha ∈ {0.01, 0.1, 1, 10, 100, 1000}`. |
| Random Forest | RF1 | `n_estimators=60`, `max_depth=None`, `min_samples_leaf=2`, `max_features=1.0`. |
| Random Forest | RF2 | `n_estimators=100`, `max_depth=6`, `min_samples_leaf=3`, `max_features=0.7`. |
| Random Forest | RF3 | `n_estimators=100`, `max_depth=None`, `min_samples_leaf=5`, `max_features=0.7`. |
| Random Forest | RF4 | `n_estimators=60`, `max_depth=4`, `min_samples_leaf=2`, `max_features=0.5`. |
| Gradient Boosting | GB1 | `n_estimators=60`, `learning_rate=0.05`, `max_depth=2`, `min_samples_leaf=5`, `subsample=0.8`. |
| Gradient Boosting | GB2 | `n_estimators=100`, `learning_rate=0.05`, `max_depth=2`, `min_samples_leaf=10`, `subsample=1.0`. |
| Gradient Boosting | GB3 | `n_estimators=60`, `learning_rate=0.1`, `max_depth=1`, `min_samples_leaf=5`, `subsample=1.0`. |
| Gradient Boosting | GB4 | `n_estimators=100`, `learning_rate=0.03`, `max_depth=3`, `min_samples_leaf=10`, `subsample=0.8`. |

*Nguồn bảng:* `notebooks/05_baseline_ml.ipynb`, ô mã 7, biến `model_specs`; `notebooks/06_improved_ml_comparison.ipynb`, ô mã 6, biến `grids`. Mỗi RF/GB là một dictionary cấu hình định sẵn, không phải tích mọi giá trị trong bảng. Từng cấu hình được chọn bằng mean MAE của inner KFold 5 trên outer train, rồi fit lại outer train trước khi dự đoán outer test. Cách ghi cụ thể này cho phép phân biệt “có tuning” với “đã thử mọi tổ hợp có thể”, vốn là hai phạm vi khác nhau.

## Phụ lục E. Đối chiếu kết quả fold-safe

**Bảng PL.2. Kiểm tra kết quả E0–E7 sau khi đưa lọc hằng/trùng vào train fold.**

| Cấu hình | Predictor giữ lại trong mọi outer fold | Số OOF thay đổi >1e-10 | Số best alpha thay đổi | Max sai khác dự đoán | Trạng thái |
|---|---:|---:|---:|---:|---|
| E0 | 47 | 0 | 0 | 0 | PASS |
| E1 | 86 | 0 | 0 | 1,776×10⁻¹⁵ | PASS |
| E2 | 84 | 0 | 0 | 1,776×10⁻¹⁵ | PASS |
| E3 | 49 | 0 | 0 | 1,776×10⁻¹⁵ | PASS |
| E4 | 123 | 0 | 0 | 1,776×10⁻¹⁵ | PASS |
| E5 | 88 | 0 | 0 | 0 | PASS |
| E6 | 86 | 0 | 0 | 1,776×10⁻¹⁵ | PASS |
| E7 | 125 | 0 | 0 | 0 | PASS |

*Nguồn bảng:* `outputs/remediation_final_comparison.csv`, cột `experiment_id/n_retained_predictors_min/n_retained_predictors_max/n_changed_predictions/n_changed_best_params/max_abs_OOF_prediction_difference/status`. Mỗi cấu hình có 1.375 dự đoán OOF trên 275 sinh viên × 5 repeat; tổng cộng 11.000 dự đoán. Bảng này chỉ kiểm tra chênh lệch giữa hai cách đặt bước lọc trong cùng dữ liệu/môi trường đã chạy; nó không đo khả năng tổng quát hóa ra sinh viên khác hoặc thời điểm dự đoán sớm.
