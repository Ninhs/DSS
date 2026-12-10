# ĐẶC TẢ MÔ HÌNH – ĐỀ 04: MESA (v2.0)
Mô phỏng dịch cúm trong khuôn viên trường để hỗ trợ ra quyết định phòng dịch

## 1. Bài toán quyết định
- Người ra quyết định: Ban quản lý trường.
- Câu hỏi: chọn chính sách phòng dịch nào (tiêm vaccine, đeo khẩu trang, học online hoặc kết hợp) để đỉnh dịch và tổng số ca nhiễm thấp nhất, với mức can thiệp hợp lý.
- Yếu tố không chắc chắn: chưa biết chủng cúm năm nay lây yếu hay mạnh (3 trạng thái S1–S3).
- Công cụ: mô hình dựa trên tác tử (ABM), viết bằng Mesa 3 (Python).

## 2. Môi trường
- Lưới 30×30, dạng xuyến (torus), lân cận Moore (8 ô kề), đại diện cho khuôn viên trường.
- Quy ước kích thước: 1 ô = 1,8 m × 1,8 m, vì giọt bắn cúm có thể bay xa tới 6 feet (CDC, 2014). Lưới 30×30 tương ứng khu vực sinh hoạt chung khoảng 54 m × 54 m (≈ 2.900 m²), ví dụ sân, căng tin, sảnh.
- Mỗi ô không giới hạn số sinh viên đứng cùng lúc. Với n = 300, mật độ ≈ 0,10 sinh viên/m².
- 1 bước mô phỏng = 1 ngày.
- Mỗi ngày, mỗi sinh viên di chuyển sang 1 ô kề ngẫu nhiên (xác suất di chuyển = 1,0).
- Khi trường chuyển sang học online, toàn bộ sinh viên rời khỏi lưới. Khi học lại, sinh viên quay về các ô ngẫu nhiên.

## 3. Tác tử
### 3.1 Sinh viên (SinhVien), tác tử phản ứng
| Thuộc tính | Ý nghĩa |
|---|---|
| state | Trạng thái S / E / I / R |
| so_ngay_o_trang_thai | Số ngày đã ở trạng thái hiện tại |
| so_ngay_benh (D) | Số ngày ở trạng thái I, bốc ngẫu nhiên 3–5 cho từng sinh viên |
| vaccinated | Đã tiêm vaccine hay chưa |
| wears_mask | Có đeo khẩu trang hay không |

### 3.2 Ban quản lý (BanQuanLy), tác tử phản ứng theo luật ngưỡng
- Mỗi ngày đếm số sinh viên đang ở trạng thái I.
- Nếu I > T thì chuyển sang học online.
- Nếu I < T/2, hoặc khi hết dịch, thì cho đi học lại.
- T = 0 nghĩa là tắt chính sách online.

## 4. Mô hình trạng thái SEIRS
| Ký hiệu | Tên | Màu | Thời gian | Có lây cho người khác? |
|---|---|---|---|---|
| S | Khỏe, có thể bị nhiễm | Xanh dương | Không giới hạn | Không |
| E | Ủ bệnh (đã nhiễm, chưa lây) | Vàng | 2 ngày, cố định | Không |
| I | Bị bệnh | Đỏ | D = 3–5 ngày, ngẫu nhiên theo từng sinh viên | Có |
| R | Đã khỏi | Xám | Đến hết mô phỏng, được bảo vệ 99,99% | Không |

Các bước chuyển trạng thái:
- S → E khi bị lây.
- E → I sau 2 ngày.
- I → R sau D ngày.
- R → E khi tái nhiễm (xác suất rất nhỏ).

Tên gọi các lớp S, E, I, R lấy theo Hethcote (2000, tr. 601): người khỏe tiếp xúc đủ để bị lây thì vào lớp E (đã nhiễm nhưng chưa có khả năng lây); hết thời kỳ ủ bệnh thì vào lớp I (có khả năng truyền bệnh); hết thời kỳ lây thì vào lớp R. Trong Hethcote, lớp R có miễn dịch vĩnh viễn. Nhóm điều chỉnh: R chỉ được bảo vệ 99,99% nên vẫn có thể tái nhiễm (R → E); vì có bước quay lại này, mô hình được gọi là SEIRS.

## 5. Quy tắc lây nhiễm
1. k = số sinh viên đang ở I trong ô của mình và 8 ô kề.
2. Mỗi người trong số k người đó là một lần thử lây độc lập, với xác suất:
   p_eff = p × (1 − 0,05·m) × (1 − E_vac·v) × (1 − 0,9999·h)
   - m = 1 nếu đeo khẩu trang, 0 nếu không.
   - v = 1 nếu đã tiêm vaccine, 0 nếu chưa.
   - h = 1 nếu đang ở R, 0 nếu đang ở S.
   Ví dụ: p = 0,10, đeo khẩu trang, đã tiêm (E_vac = 0,8), đang ở S → p_eff = 0,10 × 0,95 × 0,2 = 0,019.
3. Xác suất bị lây trong một ngày = 1 − (1 − p_eff)^k. Bị lây thì sang E từ ngày hôm sau.
4. Trong thời gian học online: không ai lây cho ai, nhưng bệnh vẫn tiến triển theo ngày. Khi đi học lại, ai còn ở I thì tiếp tục lây như bình thường.
5. Giả định: khẩu trang chỉ bảo vệ người đeo, không làm giảm khả năng lây của người bệnh.

## 6. Trình tự một ngày
1. Ban quản lý kiểm tra số ca I và quyết định học online hay học lại.
2. Từng sinh viên, theo thứ tự ngẫu nhiên, tính trạng thái mới (step):
   - Tăng số ngày ở trạng thái hiện tại.
   - Nếu ở S hoặc R: thử bị lây.
   - Nếu ở E đủ 2 ngày: chuyển sang I.
   - Nếu ở I đủ D ngày: chuyển sang R.
3. Tất cả sinh viên cùng áp dụng trạng thái mới (advance):
   - Đếm thêm 1 ca nếu chuyển sang E.
   - Đặt lại số ngày ở trạng thái về 0.
   - Di chuyển sang ô kề.
4. Thu thập dữ liệu.
5. Dừng khi đạt số ngày tối đa hoặc khi E + I = 0.

## 7. Tham số
### 7.1 Tham số người dùng điều chỉnh trên giao diện
| Tham số | Dạng | Mặc định | Giá trị khi chạy hàng loạt |
|---|---|---|---|
| Số sinh viên (n) | Ô nhập | 0 | 300 |
| Số ca ban đầu | Ô nhập | 0 | 3 |
| Số ngày tối đa | Ô nhập | 0 | 60 |
| Ngưỡng học online (T) | Ô nhập | 0 (tắt) | Theo phương án |
| Xác suất lây (p) | Thanh trượt 0,01–0,20 | 0,07 | Theo trạng thái S1–S3 |
| % tiêm vaccine (V) | Thanh trượt 0–1 | 0 | Theo phương án |
| % đeo khẩu trang (M) | Thanh trượt 0–1 | 0 | Theo phương án |
| Seed | Ô nhập | 42 | 0–19 |

### 7.2 Tham số cố định hoặc ngẫu nhiên trong mô hình
| Tham số | Giá trị | Cách lấy giá trị | Nguồn |
|---|---|---|---|
| Hiệu quả vaccine (E_vac) | 0,7–0,9 | Bốc đều 1 lần cho mỗi lượt chạy | Viện Pasteur TP.HCM, mục 7.1.2: tỷ lệ bảo vệ 70–90% |
| Hiệu quả khẩu trang | 0,05 | Cố định, = 1 − RR 0,95 | Jefferson et al. (2023), Cochrane: RR 0,95 |
| Tỷ lệ cảm nhiễm ban đầu | 0,9 | 10% sinh viên bắt đầu ở R | Viện Pasteur TP.HCM, mục 6: cảm nhiễm với chủng mới có thể tới 90% |
| Thời gian ủ bệnh | 2 ngày | Cố định | Viện Pasteur TP.HCM, mục Nguồn truyền nhiễm: 1–5 ngày, trung bình 2 ngày |
| Thời gian bị bệnh (D) | 3–5 ngày | Bốc ngẫu nhiên cho từng sinh viên | Viện Pasteur TP.HCM, mục Nguồn truyền nhiễm: đào thải vi rút 3–5 ngày sau khi có triệu chứng |
| Mức bảo vệ sau khi khỏi | 99,99% | Cố định | Giả định của nhóm (trong Hethcote, R có miễn dịch vĩnh viễn) |
| Xác suất di chuyển | 1,0 | Cố định | Giả định của nhóm |
| Kích thước lưới | 30×30 | Cố định | Giả định của nhóm |
| Kích thước 1 ô | 1,8 m × 1,8 m | Cố định | CDC (2014): giọt bắn bay xa tới 6 feet |
| Sức chứa phòng y tế (C) | 10 ca | Cố định | Giả định của nhóm |

## 8. Trạng thái tự nhiên (mức lây của chủng cúm)
| Trạng thái | p | Ghi chú |
|---|---|---|
| S1 – Cúm mùa | 0,10 | Tỷ lệ nhiễm ≈ 6,0%, nằm trong mức tỷ lệ tấn công 5–10% ở người lớn (Viện Pasteur, mục Đặc điểm dịch tễ học) |
| S2 – Trung gian | 0,14 | Tỷ lệ nhiễm ≈ 13,9% |
| S3 – Chủng mới | 0,20 | Tỷ lệ nhiễm ≈ 38,5% |

Kết quả hiệu chỉnh p (phương án K0, 20 lần chạy):

| p | 0,07 | 0,10 | 0,12 | 0,14 | 0,16 | 0,18 | 0,20 | 0,25 | 0,30 |
|---|---|---|---|---|---|---|---|---|---|
| % sinh viên từng nhiễm | 2,9 | 6,0 | 8,8 | 13,9 | 19,9 | 27,4 | 38,5 | 51,9 | 65,6 |
| Đỉnh dịch (ca) | 3,6 | 4,8 | 6,1 | 8,1 | 10,2 | 14,4 | 16,4 | 22,0 | 30,3 |

## 9. Phương án chính sách (11 phương án)
| Nhóm | Nội dung | Các mức | Số phương án |
|---|---|---|---|
| K0 | Không can thiệp | – | 1 |
| K1 | Chỉ tiêm vaccine | V = 30%, 60% | 2 |
| K2 | Chỉ đeo khẩu trang | M = 50%, 80% | 2 |
| K3 | Chỉ học online | T = 5, 10, 15 | 3 |
| K4 | Kết hợp | V = 30% + M = 50% + T = 5, 10, 15 | 3 |

Không dùng T nhỏ hơn số ca ban đầu (3): khi đó trường chuyển online ngay ngày đầu, tương đương đóng cửa trường.

## 10. Chỉ số đánh giá (KPI)
| KPI | Cách tính | Hướng tốt |
|---|---|---|
| Đỉnh dịch | Số ca I lớn nhất trong một ngày | Càng nhỏ càng tốt |
| Ngày đạt đỉnh | Ngày xảy ra đỉnh dịch | Chỉ để tham khảo |
| Tổng ca nhiễm | Số ca ban đầu + số lần bị lây (tính cả tái nhiễm) | Càng nhỏ càng tốt |
| Số ngày học online | Số ngày trường ở chế độ online | Càng nhỏ càng tốt |

Mỗi phương án chạy 20 lần (seed 0–19) với n = 300, 3 ca ban đầu, 60 ngày, rồi lấy trung bình.

## 11. Phương pháp ra quyết định
1. Ràng buộc: loại các phương án có đỉnh dịch ở S3 lớn hơn C = 10 ca (sức chứa phòng y tế).
2. TOPSIS ở trạng thái S3: 5 tiêu chí, tất cả đều càng nhỏ càng tốt.

| Tiêu chí | Trọng số |
|---|---|
| Đỉnh dịch | 0,35 |
| Tổng ca nhiễm | 0,30 |
| Số ngày học online | 0,15 |
| % tiêm vaccine (đại diện cho chi phí) | 0,12 |
| % đeo khẩu trang (đại diện cho chi phí) | 0,08 |

3. Maximin: với mỗi phương án, lấy tổng ca nhiễm xấu nhất trong S1–S3, rồi chọn phương án có giá trị này nhỏ nhất.
4. Phân tích độ nhạy:
   - Đổi trọng số của từng tiêu chí từ 0 đến 0,6.
   - Đổi ngưỡng T trong (5, 10, 15).
   - Đổi sức chứa C trong (5, 10, 15).

Kỹ thuật không dùng: số mờ (fuzzy number); giá trị kỳ vọng và cây quyết định (không có xác suất cho S1–S3); Maximax, Hurwicz, Leximin (chọn Maximin vì quyết định y tế cần thận trọng).

## 12. Kiểm thử tự động (kiem_tra)
- Mỗi ngày, S + E + I + R luôn bằng tổng số sinh viên.
- p = 0 thì không có ca mới.
- Cùng seed thì cho cùng kết quả.
- E kéo dài đúng 2 ngày; I kéo dài đúng D ngày, với D thuộc 3–5.
- Khi học online, sinh viên rời lưới và không có ca mới; khi học lại, sinh viên quay về lưới.
- Người ở I lây được; người ở E không lây.
- Có thể tái nhiễm từ R.
- Hiệu quả vaccine nằm trong khoảng 0,7–0,9.
- Tỷ lệ bắt đầu ở R nằm trong khoảng 7–13%.
- Với n = 0 hoặc số ngày tối đa = 0: mô hình không chạy; số ca ban đầu không vượt quá n.

## 13. Nguồn
### 13.1 Nguồn số liệu
- Viện Pasteur TP.HCM. (n.d.). Bệnh cúm. http://www.pasteurhcm.gov.vn/news/benh-cum-86.html
- Jefferson, T., et al. (2023). Physical interventions to interrupt or reduce the spread of respiratory viruses. Cochrane Database of Systematic Reviews. https://www.cebm.ox.ac.uk/publication/1327316
- Centers for Disease Control and Prevention. (2014). Do your part to slow the spread of flu [Fact sheet]. https://stacks.cdc.gov/view/cdc/44595
### 13.2 Nguồn ký hiệu và mô hình
- Hethcote, H. W. (2000). The mathematics of infectious diseases. SIAM Review, 42(4), 599–653. https://eventos.fct.unl.pt/5imw/files/2000siamrev.pdf
### 13.3 Công cụ và phương pháp
- ter Hoeven, E., et al. (2025). Mesa 3: Agent-based modeling with Python in 2025. Journal of Open Source Software.
- Sánchez-Marrè, M. (2022). Intelligent Decision Support Systems. Springer.
- Slide môn Hệ thống hỗ trợ ra quyết định, chương 1–3.

## 14. Kết quả hiện tại
### 14.1 KPI theo phương án (trung bình 20 lần chạy)
| Phương án | Đỉnh dịch S1 | Đỉnh dịch S2 | Đỉnh dịch S3 | Tổng ca nhiễm S3 | Số ngày online S3 |
|---|---|---|---|---|---|
| K0 Không can thiệp | 4,8 | 8,1 | 16,4 | 115,4 | 0,0 |
| K1 V=30% | 4,0 | 5,8 | 7,7 | 38,6 | 0,0 |
| K1 V=60% | 3,6 | 3,6 | 5,0 | 18,5 | 0,0 |
| K2 M=50% | 4,8 | 8,1 | 15,4 | 106,8 | 0,0 |
| K2 M=80% | 4,7 | 8,2 | 15,0 | 99,4 | 0,0 |
| K3 T=5 | 4,7 | 6,4 | 8,4 | 18,4 | 6,0 |
| K3 T=10 | 4,8 | 7,8 | 12,6 | 44,9 | 4,4 |
| K3 T=15 | 4,8 | 8,1 | 15,4 | 90,0 | 2,7 |
| K4 V=30% M=50% T=5 | 4,0 | 5,7 | 6,4 | 17,1 | 3,1 |
| K4 V=30% M=50% T=10 | 4,0 | 5,7 | 8,0 | 41,4 | 1,2 |
| K4 V=30% M=50% T=15 | 4,0 | 5,7 | 8,0 | 46,2 | 0,0 |

### 14.2 Bước 1 – Ràng buộc C = 10
Bị loại (đỉnh dịch S3 > 10): K0, K2 M=50%, K2 M=80%, K3 T=10, K3 T=15. Còn lại 6 phương án.

### 14.3 Bước 2 – TOPSIS ở S3
| Hạng | Phương án | C* |
|---|---|---|
| 1 | K1 V=60% | 0,687 |
| 2 | K4 V=30% M=50% T=5 | 0,591 |
| 3 | K1 V=30% | 0,585 |
| 4 | K4 V=30% M=50% T=15 | 0,498 |
| 5 | K3 T=5 | 0,493 |
| 6 | K4 V=30% M=50% T=10 | 0,473 |

### 14.4 Bước 3 – Maximin
| Phương án | Tổng ca nhiễm xấu nhất (S1–S3) |
|---|---|
| K4 V=30% M=50% T=5 | 17,1 |
| K3 T=5 | 18,4 |
| K1 V=60% | 18,5 |
| K1 V=30% | 38,6 |
| K4 V=30% M=50% T=10 | 41,4 |
| K4 V=30% M=50% T=15 | 46,2 |

Chọn: K4 V=30% M=50% T=5.

### 14.5 Bước 4 – Độ nhạy
- Trọng số: K1 V=60% giữ hạng 1 trong hầu hết trường hợp. Phương án hạng 1 chỉ đổi khi:
  - Trọng số % tiêm vaccine = 0,2: K4 T=5 lên hạng 1; từ 0,3 trở lên: K3 T=5 lên hạng 1.
  - Trọng số tổng ca nhiễm ≤ 0,1: K1 V=30% lên hạng 1.
  - Trọng số số ngày online = 0: K3 T=5 lên hạng 1.
- Ngưỡng T: TOPSIS luôn chọn K1 V=60%. Maximin chọn K4 T=5 khi T = 5, và K1 V=60% khi T = 10 hoặc 15.
- Sức chứa C: TOPSIS luôn chọn K1 V=60%. Maximin chọn K1 V=60% khi C = 5 (chỉ còn 1 phương án), và K4 T=5 khi C = 10 hoặc 15.

### 14.6 Khuyến nghị
- K1 V=60% (tiêm vaccine 60%) là phương án bền vững nhất: hạng 1 TOPSIS và giữ hạng 1 qua hầu hết phép thử độ nhạy.
- Nếu Ban quản lý muốn thận trọng nhất, chọn K4 (vaccine 30% + khẩu trang 50% + học online khi T = 5). Tổng ca xấu nhất của hai phương án chỉ chênh 1,4 ca.

## 15. Hạn chế
- Viện Pasteur ghi người bệnh đào thải vi rút khoảng 1–2 ngày trước khi khởi phát, nhưng mô hình theo định nghĩa của Hethcote: E chưa lây. Vì vậy mô hình có thể đánh giá thấp tốc độ lây.
- Tỷ lệ cảm nhiễm 90% được Pasteur nêu cho chủng mới, nhưng mô hình áp dụng cho cả 3 trạng thái.
- Theo Cochrane, đeo khẩu trang trong cộng đồng có thể tạo ra ít hoặc không có khác biệt (bằng chứng độ chắc chắn vừa phải). Vì vậy chỉ đeo khẩu trang (K2) gần như không khác không can thiệp.
- Khi học online, mô hình coi như sinh viên không lây cho nhau, nên chính sách online có lợi thế.
- Với vaccine 30% + khẩu trang 50%, ngưỡng T = 15 không bao giờ kích hoạt (0 ngày online ở cả 3 trạng thái); T = 10 chỉ kích hoạt ở S3, trung bình khoảng 1 ngày.
- Mốc 6 feet chỉ đúng với giọt bắn; vi rút trong giọt nhỏ hơn có thể bay xa hơn.
- Mức bảo vệ sau khi khỏi, sức chứa C và trọng số TOPSIS là giả định của nhóm.
- Mô hình chưa có lịch học, các khu vực khác nhau trong trường, hay người ngoài ra vào.