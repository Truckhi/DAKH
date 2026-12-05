# Rà soát báo cáo v5

Ngày rà soát: 22/11/2026. Bản PDF v5 có **46 trang vật lý**; phần nội dung chính bắt đầu ở trang PDF 8 (đánh số 1 trong báo cáo). Word dàn DOCX thành 51 trang trên máy kiểm tra; ba trường mục lục/danh sách trong DOCX đã được cập nhật theo cách dàn trang của Word. Bản v4 được giữ nguyên.

## Lỗi đã sửa và vị trí trong PDF v5

| Vị trí | Điều chỉnh |
|---|---|
| Trang 2, Tóm tắt | Rút gọn dòng từ khóa để “nhau” không đứng một dòng; bỏ nhận định lặp về E5 trong đoạn kết, giữ kết luận thận trọng và đóng góp của phép so sánh. |
| Trang 16, mục 2.8 và Bảng 2.1 | Gộp kết luận về khoảng trống nghiên cứu vào mục 2.8; bỏ tiểu mục gần như chiếm riêng một trang trong v4. Rút gọn đoạn kết mà giữ câu hỏi nghiên cứu. Điều chỉnh bốn cột của Bảng 2.1, khoảng đệm và cỡ chữ 10,8 pt; kiểm tra từng hàng không có từ bị cắt hoặc nội dung tràn. Giữ [1]–[7]. |
| Trang 17–18, Chương 3 | Trang mở chương có Hình 3.1 và đoạn dẫn nguồn dữ liệu; Bảng 3.1 ở đầu trang 18 để giữ bảng nguyên khối và cỡ chữ đọc được. |
| Trang 19 và 38, kiểm định Sequence | Sửa diễn đạt “11.275 giá trị đặc trưng chuỗi” thành phạm vi đúng: 39 đặc trưng Sequence và 2 đặc trưng thời gian hoạt động cho mỗi người. Trang 19 nêu tên hai cột và phép tính. |
| Trang 28, Hình 4.2–4.3 | Dàn hai biểu đồ trên cùng trang; tạo lại hình chỉ để thay tỉ lệ khung, giữ dữ liệu, nhãn, thứ tự nhóm và kích thước chữ trên hình. Trang 29 nay tiếp tục với Hình 4.4 và kết quả mô hình. |
| Trang 39–40, mục 4.9 | Tách RQ1, RQ2 và RQ3 thành ba đoạn riêng; đối chiếu với MAE, R² và khoảng bootstrap đã lưu. |
| Trang 44, tài liệu tham khảo | Kiểm tra trạng thái nguồn [1]; khôi phục nguyên văn nhan đề tiếng Anh của [3] và [4] sau khi biên tập thuật ngữ trong thân bài. |
| Xuyên suốt | Thay các cụm “repository nghiên cứu”, “artifact riêng”, “provenance của phép tổng hợp” bằng văn phong báo cáo tiếng Việt; giữ tên biến, mô hình, thuật toán và nhan đề tài liệu. |

## Chênh lệch 39/41 cột Sequence

Đọc trực tiếp `notebooks/remediation_sequence_validation.py`, `outputs/remediation_sequence_summary.json`, `outputs/feature_dictionary.csv` và đoạn tạo từ điển trong `notebooks/_build_phase4.py`:

- Script đối chiếu 41 giá trị mỗi sinh viên: 3 chỉ báo tổng quan chuỗi, 10 số đếm nhóm hành động, 13 mẫu bigram/trigram với 2 chỉ báo cho mỗi mẫu (26), và 2 đặc trưng thời gian. Tổng số cột Sequence là 3 + 10 + 26 = **39**.
- Hai cột còn lại là `task_duration_minutes` và `avg_event_gap_seconds`. Từ điển đặc trưng xếp chúng vào nhóm `activity_time`; script kiểm định vẫn đối chiếu chúng trong cùng vòng lặp. Chúng không phải hai cột Sequence bổ sung.
- Có 275 sinh viên, nên số ô kiểm tra là **275 × (39 + 2) = 11.275**. JSON ghi `n_feature_cells_checked = 11275`, `n_mismatches = 0`. Không thay đổi số liệu này.

## Đối chiếu số liệu và nguồn

- So sánh mã số trong 16 bảng v4/v5: 15 bảng giữ nguyên toàn bộ số; Bảng 4.9 chỉ thêm thông tin phân rã 39 + 2 cho 11.275 ô. Đối chiếu MAE/RMSE/R² với `outputs/baseline_model_results.csv`, `outputs/phase6_model_results.csv`, `outputs/phase7_ablation_results.csv`; E5 vẫn có MAE 1,5126 và R² −0,0648. Khoảng bootstrap E5–E0 vẫn là [−0,0312; 0,0110] sau làm tròn từ `outputs/phase8_bootstrap_uncertainty.csv`. E5 vẫn được phân biệt với Improved+Controls.
- Trang của 84/84 đề mục, bảng và hình được dò lại từ PDF sau dàn trang; mục lục và hai danh sách trong PDF dùng các số trang mới. Các trường tương ứng trong DOCX đã cập nhật bằng Word.
- Nguồn [1] được [trang danh sách bài của *Scientific Data*](https://www.nature.com/sdata/research-articles?page=34&searchType=journalSearch&sort=PubDate) ghi ngày 12/08/2026. [Trang bài báo của nhà xuất bản](https://www.nature.com/articles/s41597-026-08054-w) mô tả bản truy cập sớm của bài đã được chấp nhận, có DOI cố định và còn chờ phiên bản cuối; vì vậy giữ cách ghi “article in press, 2026” và DOI trong IEEE, chưa tự thêm số tập/số bài.

## Kiểm tra trực quan và giới hạn còn lại

Đã render và xem ba bản tổng quan bao phủ **toàn bộ 46 trang**, đồng thời phóng lớn các trang 2, 16–18, 28 và 39–41. Không thấy trang trắng bất thường, chữ tràn biên hoặc chồng lấn, công thức lỗi font, bảng đứt hàng, hay chữ đậm trong đoạn văn thường. Dòng từ khóa ở trang 2 nằm cùng một dòng. Bảng 2.1 và nhãn hai biểu đồ ở trang 28 đọc được ở khổ A4. Quét nội dung PDF không phát hiện trang nội dung dưới 100 ký tự, trừ các trang có hình/bảng là chủ đạo; quét tọa độ văn bản không phát hiện khối chữ vượt lề.

Các việc ngoài phạm vi biên tập vẫn chưa được xác minh: lần chạy đầu cuối từ dữ liệu gốc trong môi trường độc lập, khóa định danh người học đối chiếu ngoài hệ thống, mốc thời gian trước nộp bài, hiệu quả trên nhóm sinh viên khác và thông tin thư mục cuối cùng của nguồn [1] khi nhà xuất bản phát hành phiên bản hoàn chỉnh. DOCX và PDF dùng hai bộ dàn trang khác nhau nên số trang vật lý khác nhau (51 và 46); mỗi bản có mục lục được cập nhật theo chính bản đó.

Không sửa code nghiên cứu, mô hình hoặc kết quả thực nghiệm. Các thay đổi nội dung chỉ gồm rút gọn phần Tóm tắt/mục 2.8, diễn đạt lại câu trả lời RQ, làm rõ phạm vi kiểm định 39 + 2 cột và biên tập thuật ngữ.
