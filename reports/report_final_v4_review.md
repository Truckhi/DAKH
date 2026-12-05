# Biên bản rà soát báo cáo v4

Ngày kiểm tra: 21/11/2026. Bản PDF nộp gồm **48 trang A4**. DOCX được Microsoft Word cập nhật ba trường mục lục và phân trang thành 52 trang; sự khác biệt do hai bộ dàn trang. Bản v3 được giữ nguyên.

## Lỗi đã sửa và vị trí trong PDF v4

| Vị trí | Chỉnh sửa |
|---|---|
| Tr. 2 | Viết ngắn đoạn cuối Tóm tắt, bỏ câu kết về kiểm định nhóm độc lập; giữ mức cải thiện nhỏ và diễn giải thận trọng. |
| Tr. 16 | Đổi tên Bảng 2.1 thành “Tổng hợp các nghiên cứu liên quan đến đề tài”; chú thích nguồn chỉ liệt kê [1]–[7], đúng bảy công trình trong bảng. |
| Tr. 18 | Bổ sung DOI Figshare `https://doi.org/10.6084/m9.figshare.32321499` ở mục 3.2, giữ trích dẫn bài báo dữ liệu [1]. Dựng lại Hình 3.1 thành sơ đồ sáu bước rõ thứ tự. |
| Tr. 18–20 | Sửa các câu bắt đầu bằng “giai đoạn” viết thường; biên tập câu mô tả kiểm kê và ghép dữ liệu. Bảng 3.2 đặt trọn ở tr. 20, tên bảng và đầu cột dùng “dữ liệu gốc”. |
| Tr. 27–28 | Viết gọn mục 4.1 theo văn phong phương pháp, chuyển chi tiết cấu hình sang Bảng PL.1; bỏ `separately_installed_packages=false` khỏi văn xuôi. Đổi tên Bảng 4.1 đúng yêu cầu và giữ trọn bảng ở tr. 28. |
| Tr. 28–39 | Dựng lại 11 biểu đồ từ bảng kết quả đã lưu hoặc các bảng dữ liệu gốc, làm rõ trục và Việt hóa nhãn mô tả. Tên biến, mã hành động và giá trị vẽ được giữ. Hình 4.4 giữ các tên cột gốc vì chúng là tên biến. |
| Tr. 46 | Bỏ “Bài gốc” ở [7], bổ sung số bài 70 theo trang JMLR, dùng URL trang nhà xuất bản; đổi [8] sang URL tài liệu phiên bản 1.9 và trình bày danh mục với thụt đầu dòng treo theo IEEE. |

## Kiểm tra số liệu và nguồn

- 16 bảng của v3 và v4 được đối chiếu theo thứ tự; các chuỗi số trong ô bảng giống nhau. Các bảng MAE, RMSE, R², E0–E7 và khoảng bootstrap không đổi.
- Các biểu đồ v4 dùng cùng nguồn số liệu đã lưu. Riêng hình bootstrap E5–Dummy được dựng lại với hạt 202608, 2.000 mẫu lặp và cho đúng hai đầu khoảng 95% như tệp kết quả gốc. Dữ liệu điểm của 275 sinh viên vẫn có trung bình 11,812 và trung vị 12,0.
- E5 chỉ được mô tả là cấu hình MAE thấp nhất trong E0–E7; không đồng nhất với Improved+Controls. Dummy tiếp tục là đối chứng; R² âm và khoảng bootstrap chứa 0 vẫn được trình bày. Phân tích hoán vị không được diễn giải thành tác động nhân quả.
- [DOI Figshare](https://doi.org/10.6084/m9.figshare.32321499) đã được đối chiếu với [kho dữ liệu do nhóm tác giả dẫn](https://github.com/Xinyu-Li/FLoRA_Open_Data_IPS). [Tài liệu scikit-learn 1.9](https://scikit-learn.org/1.9/user_guide.html) hiển thị phiên bản 1.9.1; [trang JMLR](https://www.jmlr.org/papers/v11/cawley10a.html) xác nhận thông tin của [7]. Không thêm tài liệu tham khảo mới.

## Kết quả kiểm tra trực quan và cấu trúc

- Đã dựng và **mở xem toàn bộ 48 trang PDF v4** ở ba bảng ảnh liên hệ; xem thêm ở độ phân giải cao các trang có sơ đồ, bảng 3.2, bảng 4.1, bảng 4.5, các công thức và tài liệu tham khảo. Không phát hiện trang trắng bất thường, bảng lẻ một dòng, hình/caption tách rời, chữ chồng hoặc tràn khung.
- Các công thức hồi quy, MAE, RMSE, R², Ridge và trung bình 25 fold được xem ở tr. 12–15; các biểu thức dài nằm riêng và căn giữa. DOCX chứa phần tử toán học Word.
- Bảng 3.2 nằm trọn tr. 20; Bảng 4.1 trọn tr. 28; Bảng 4.5 trọn tr. 33. Toàn bộ bảng có hàng tiêu đề và được đặt tránh ngắt giữa bảng trong bản PDF.
- Mục lục/danh sách bảng/hình: 85/85 mục được dò thấy, số trang khớp bản PDF. Không có khối chữ vượt trang theo kiểm tra tọa độ PDF. DOCX là tệp ZIP hợp lệ, có 16 bảng, 14 ảnh (gồm logo), ba trường mục lục; Word đã mở, cập nhật và lưu tệp.
- Quét nội dung v4 không còn `.]`, `Phase`, “Bài gốc”, `separately_installed_packages=false` hoặc câu bắt đầu bằng “giai đoạn” viết thường. Không thấy run chữ đậm trong đoạn văn DOCX thông thường; chữ đậm được giữ ở tiêu đề, caption, đầu bảng và bìa.

## Điểm còn giới hạn và thay đổi nội dung

- Tên biến, mã hành động và nhãn gốc của dữ liệu (ví dụ `READ_FEEDBACK_CHATBOT`) vẫn giữ nguyên tiếng Anh để người đọc đối chiếu được với bộ dữ liệu. Một số thuật ngữ phương pháp chuẩn vẫn giữ dạng tiếng Anh khi là tên thuật toán hoặc biến.
- Nghiên cứu vẫn chưa có kiểm định trên nhóm độc lập, chưa xác minh mốc cắt trước nộp bài và chưa tái lập toàn bộ từ dữ liệu gốc trong môi trường độc lập. Các giới hạn này vẫn được giữ ở phần thảo luận và hạn chế.
- Word phân trang 52 trang, khác PDF 48 trang; mục lục của mỗi tệp đã được cập nhật trong chính tệp đó. Việc xuất riêng DOCX sang PDF bằng Word để soát trực quan không hoàn tất trong lần kiểm tra này; bản PDF v4 nêu trên là bản đã được kiểm tra đầy đủ để nộp.
- Không thay đổi kết quả hoặc code nghiên cứu. Thay đổi nội dung gồm đoạn kết Tóm tắt, mô tả phương pháp ở mục 4.1, tên bảng/hình, DOI dữ liệu và thông tin thư mục [7]–[8]; chúng không tạo kết luận khoa học mới.
