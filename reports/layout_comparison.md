# Đối chiếu bố cục PDF mẫu và báo cáo FLoRA

Đã xem trực tiếp các trang 1–8, 26, 34 và 40 của `documents/paper/DACN_NguyenThiThuTrang.pdf`, đồng thời đối chiếu các trang tương ứng của `reports/report_draft_v2.pdf`. PDF mẫu có 41 trang A4. Các nhận xét dưới đây chỉ về hình thức; nội dung nghiên cứu của tác giả mẫu không được dùng trong báo cáo FLoRA.

| Thành phần | PDF mẫu | Bản v2 | Quy tắc sửa |
|---|---|---|---|
| Bìa | Hai dòng tên trường ở trên, logo giữa, tên loại báo cáo và ngành, đề tài, khối thông tin sinh viên, địa điểm/năm ở chân trang; không đánh số | Thiếu dòng ĐHQGHN, ngành và logo; có chữ “bản nháp”; số 1 ở bìa | Bố cục lại theo trật tự mẫu, dùng đúng danh tính đã được người nghiên cứu xác nhận, bỏ chữ “bản nháp” và số trang bìa. |
| Tóm tắt | Trang riêng, tiêu đề in hoa căn giữa, 3 đoạn văn và từ khóa cuối trang | Chung trang với lời cảm ơn; có đường dẫn nội bộ | Viết 4 đoạn 350–500 từ, tách trang, bỏ đường dẫn kỹ thuật. |
| Lời cảm ơn | Trang riêng, tiêu đề căn giữa, các đoạn ngắn trang trọng | Một đoạn ngắn cùng trang tóm tắt | Viết 4 đoạn theo các đối tượng được yêu cầu và tách trang. |
| Mục lục, danh sách bảng/hình | Trang riêng, phân cấp, dấu chấm dẫn và số trang | Danh sách thủ công không có số trang, gộp nhiều mục trên một trang | Tạo từ chính tiêu đề/chú thích của tài liệu và cập nhật số trang theo PDF sau dàn trang. |
| Chương và tiểu mục | Chương bắt đầu ở trang mới, dòng “Chương n” và tên chương lớn; tiểu mục phân cấp rõ | Chương có ngắt trang nhưng tiêu đề một dòng và phong cách như Markdown | Tách dòng số/tên chương, phân cấp 1.1/1.1.1, tránh tiêu đề cuối trang. |
| Thân bài | Times New Roman đen, căn đều, thụt đầu dòng, lề trái rộng hơn | Font cơ bản đúng nhưng đoạn chưa thụt; mã đường dẫn chen vào văn bản | A4, Times New Roman 13 pt, giãn dòng 1,4, căn đều, thụt 7 mm, lề trái 30 mm, phải 20 mm, trên/dưới 25 mm. |
| Công thức | Ký hiệu toán rõ, riêng hàng khi cần | Một số ký hiệu lỗi hoặc không hiện khi xuất Markdown | Chuyển LaTeX thành MathML khi xuất PDF; soát tất cả biểu thức có trong nguồn. |
| Bảng | Bảng thật, viền mảnh, tiêu đề trên bảng, chữ đọc được | Một số cột hẹp làm vỡ từ và lộ tên file | Bảng HTML/DOCX thật, viền mảnh, không ngắt giữa từ, tránh tách hàng. |
| Hình | Căn giữa, kích thước đủ đọc, chú thích ở dưới | Một số chú thích chứa đường dẫn kỹ thuật | Giữ hình dữ liệu gốc, căn giữa và dùng chú thích học thuật không có đường dẫn nội bộ. |
| Tài liệu tham khảo | Danh mục tài liệu đánh số | Có nguồn học thuật nhưng kèm ghi chú kiểm toán nội bộ | Giữ nguồn IEEE [1]–[8], bỏ ghi chú kỹ thuật khỏi bản chính thức. |

Quy tắc thống nhất: chỉ dùng số liệu/kết quả FLoRA đã có trong báo cáo v2; đường dẫn và bằng chứng truy vết tiếp tục nằm ở `reports/evidence_inventory.md` và `reports/figure_table_manifest.md`. Số trang trong mục lục và danh sách được lấy từ PDF sau khi dàn trang, không ước lượng thủ công.
