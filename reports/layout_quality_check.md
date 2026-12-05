# Kiểm tra hình thức bản báo cáo cuối

Ngày kiểm tra: 21/11/2026.

## Tệp và số trang

- `reports/report_final_layout.pdf`: **44 trang A4**. Bìa không đánh số; mục lục và các danh sách dùng số trang phần thân bắt đầu từ Chương 1 = 1.
- `reports/report_final_layout.docx`: **47 trang khi phân trang bằng Microsoft Word**. Chương 1 bắt đầu lại từ trang 1. Ba danh mục tự động đã được Word cập nhật và lưu; khi chỉnh sửa nội dung sau này cần cập nhật lại các trường.
- Nội dung chính: Times New Roman 13 pt, giãn dòng 1,4; lề trái 30 mm, phải 20 mm, trên/dưới 25 mm. Bảng dùng cỡ chữ thống nhất 11,4 pt trong PDF để giữ độ đọc được.

## Các lỗi đã sửa

1. Bìa theo trật tự của PDF mẫu: tên ĐHQGHN và trường, logo, loại báo cáo, ngành, đề tài, thông tin sinh viên và giảng viên, địa điểm/năm. Không dùng tên tác giả hoặc số liệu của báo cáo mẫu.
2. Tóm tắt riêng một trang, bốn đoạn khoảng 500 đơn vị từ tách theo khoảng trắng, có từ khóa; lời cảm ơn riêng một trang, bốn đoạn.
3. Mục lục và danh sách **16 bảng, 13 hình** có dấu chấm dẫn, phân cấp và số trang. Đối chiếu tự động **85/85** tiêu đề/chú thích với vị trí trong PDF sau lần xuất cuối, không có sai lệch.
4. Năm chương đều bắt đầu trang mới. Tiêu đề mục chính dùng tiếng Việt thống nhất; tên riêng và thuật ngữ kỹ thuật được giữ khi cần.
5. Các biểu thức LaTeX trong nguồn được chuyển thành MathML trong PDF; DOCX chứa **29 đối tượng Word Equation (OMML)**. Đã xem trực quan các trang có ký hiệu hồi quy, MAE, RMSE, R², Ridge và đánh giá chéo.
6. Bảng được dàn bằng bảng thật có viền; tiêu đề ở trên, hàng đầu lặp lại khi bảng dài. Tên workbook ở Bảng 3.1 được đổi thành mô tả nguồn ngắn để tránh cột bị vỡ chữ. Hình dùng ảnh từ dự án, căn giữa, chú thích ở dưới.
7. Đường dẫn nội bộ, tên `.csv`/`.ipynb`/`.json` và các ghi chú `[Nguồn: ...]` dạng kiểm toán đã được bỏ khỏi PDF. Các nguồn học thuật [1]–[8] vẫn nằm trong tài liệu tham khảo; bằng chứng nội bộ vẫn có trong `reports/evidence_inventory.md` và `reports/figure_table_manifest.md`.

## Kiểm tra sau xuất

- Đã render và quét trực quan toàn bộ **44/44 trang** dưới dạng ảnh tổng quan. Xem chi tiết: trang 1–8 (bìa, tóm tắt, lời cảm ơn, danh mục, mở đầu Chương 1), 11–13 (Chương 2 và công thức), 16–20 (bảng, sơ đồ và Chương 3), 25–36 (Chương 4, bảng và hình), 40–44 (Chương 5, tài liệu tham khảo, phụ lục và trang cuối).
- Kiểm tra bằng trình đọc PDF: không có trang trống, không có ký tự thay thế `�`, không có mã LaTeX thô, không có khối chữ nằm ngoài biên trang. Tất cả trang có kích thước A4.
- DOCX mở được bằng Microsoft Word; ba bảng mục lục/danh sách đã cập nhật, có 16 bảng, 13 ảnh và 29 phương trình OMML.

## Giới hạn còn lại và việc kiểm tra thủ công

- PDF có **44 trang**, dưới mốc tham khảo 50–60 trang; nội dung không được kéo dài chỉ để đạt số trang.
- Một số nhãn trục trong ảnh biểu đồ gốc vẫn bằng tiếng Anh. Giữ nguyên ảnh và dữ liệu thực nghiệm của dự án; chú thích báo cáo bằng tiếng Việt.
- Word và Chromium phân trang khác nhau nên số trang DOCX (47) khác PDF (44); mỗi tệp có danh mục được cập nhật theo chính định dạng của nó. Nếu biên tập DOCX tiếp, cập nhật các trường mục lục/danh sách trước khi nộp.
- Nên xem bản in thực tế một lần trên máy nộp bài để xác nhận cỡ chữ biểu đồ và khả năng hiển thị của font được cài trên máy đó.
