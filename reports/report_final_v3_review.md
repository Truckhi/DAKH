# Biên bản rà soát báo cáo v3

Ngày rà soát: 21/11/2026. Bản nộp chính: `report_final_v3.pdf` (A4, 46 trang). Bản chỉnh sửa: `report_final_v3.docx` (Microsoft Word phân trang thành 48 trang sau khi cập nhật trường). Hai bản `report_final_layout.pdf` và `.docx` trước đó được giữ nguyên.

## Phạm vi kiểm tra

- Đã mở và xem bản PDF cũ gồm 44 trang bằng ảnh dựng từng trang và các trang cần soi chi tiết; đã dựng lại, mở và xem cả 46 trang PDF v3 bằng ba bảng ảnh liên hệ, cùng các trang có công thức, bảng lớn và tài liệu tham khảo ở kích thước chi tiết.
- Đối chiếu hình thức với báo cáo mẫu `documents/paper/DACN_NguyenThiThuTrang.pdf`.
- Kiểm tra tự động văn bản PDF, cấu trúc DOCX, số trang, bảng, công thức, trích dẫn và các mục trong mục lục. Mục lục PDF đã cập nhật đủ 85/85 đề mục và nhãn bảng/hình. Ba mục lục của DOCX đã được cập nhật trong Word.

## Các lỗi đã sửa

1. Viết lại đoạn kết Tóm tắt theo kết quả chính, mức cải thiện nhỏ, bất định và đóng góp phương pháp; bỏ chi tiết nhật ký kiểm định khỏi Tóm tắt.
2. Bỏ chữ đậm trong đoạn văn và danh sách thông thường; giữ chữ đậm ở tiêu đề, chú thích, đầu bảng và trang bìa. Quét run trong DOCX không thấy chữ đậm ở đoạn văn thường sau trang bìa.
3. Loại các chú thích nguồn nội bộ gây ký tự thừa; PDF cuối không còn chuỗi `.]`, đường dẫn `outputs/`, `notebooks/`, `.csv` hoặc `.ipynb` trong thân bài.
4. Trình bày riêng, căn giữa các biểu thức MAE, RMSE, R², hàm mục tiêu Ridge và MAE trung bình 25 fold; DOCX dùng phần tử toán học Word. Các công thức được xem trực quan sau khi xuất PDF.
5. Đánh lại Bảng 3.2–3.4 theo thứ tự xuất hiện và cập nhật dẫn chiếu/danh sách bảng. Bảng 4.5 E0–E7 nằm trọn ở trang PDF 31; bảng kiểm định 4.9 nằm trọn ở trang 38.
6. Biên tập cách diễn đạt về dữ liệu, quy trình thực nghiệm và kiểm định; thay cách gọi “Phase” trong văn bản bằng tiếng Việt, giảm giọng nhật ký chạy chương trình. Phần kiểm định ở mục 3.11 và 4.8 nêu rõ kết quả cùng phạm vi suy luận.
7. Giữ tám tài liệu tham khảo theo thứ tự IEEE; bổ sung mục [8] về tài liệu scikit-learn. Trong nguồn biên tập, mỗi mục [1]–[8] đều được trích trong thân bài, theo thứ tự có số lần lần lượt là 9, 2, 4, 4, 2, 2, 4, 3. Đã đối chiếu thông tin thư mục với trang nhà xuất bản và tài liệu chính thức.

## Trang có thay đổi

- Trang PDF 2: Tóm tắt; trang 4–7: mục lục, danh sách bảng/hình và số trang.
- Trang 12–15: công thức và trình bày phương pháp; trang 19–25: bảng, thứ tự số bảng và biên tập quy trình; trang 26–43: kết quả, bảng 4.5, kiểm định, thảo luận và kết luận.
- Trang 44: tài liệu tham khảo; trang 45–46: phụ lục. Việc dàn lại toàn bộ tài liệu khiến một số vị trí trang thay đổi so với bản 44 trang.

## Kiểm tra cuối

- PDF: 46 trang A4, không có trang rỗng bất thường hoặc khối chữ vượt khung trang theo kiểm tra tọa độ; đã xem toàn bộ trang dựng sau lần xuất cuối.
- Các nhãn Bảng 3.2, 3.3, 3.4 xuất hiện ở các trang 19, 21, 24; Bảng 4.5 ở trang 31 và Bảng 4.9 ở trang 38.
- Không thay đổi số liệu thực nghiệm, phép chia dữ liệu, mô hình hoặc kết quả nghiên cứu. E5 chỉ được mô tả là có MAE thấp nhất trong E0–E7; không đồng nhất E5 với Improved+Controls. Dummy vẫn là mốc đối chứng; R² âm và khoảng bất định được diễn giải thận trọng; permutation importance không được coi là bằng chứng nhân quả.

## Giới hạn còn lại và thay đổi nội dung khoa học

- Một số nhãn nằm **bên trong hình gốc** vẫn bằng tiếng Anh; sửa hình sẽ cần dựng lại hình từ dữ liệu. Chú thích bên ngoài hình đã được biên tập.
- Word và Chrome dàn trang khác nhau (48 so với 46 trang), nên số trang mục lục của từng tệp được cập nhật theo chính tệp đó. Dùng PDF v3 làm bản nộp cố định.
- Chưa có kiểm định trên nhóm sinh viên độc lập, chưa xác minh mốc cắt trước nộp bài và chưa có lần tái lập toàn bộ từ dữ liệu gốc trong môi trường độc lập. Đây là giới hạn của nghiên cứu, không phải lỗi dàn trang; báo cáo tiếp tục trình bày rõ.
- Không thêm hoặc sửa kết quả khoa học. Các chỉnh sửa nội dung chỉ làm rõ phạm vi kiểm định, rủi ro tiền xử lý và mức độ chắc chắn của diễn giải; mục [8] được hoàn thiện thông tin thư mục.
