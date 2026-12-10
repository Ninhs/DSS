# Mô phỏng dịch cúm trong trường đại học (Mesa)

Đồ án môn **Hệ thống hỗ trợ ra quyết định (DSS)**, UEH. Đề 04: nền tảng agent-based **Mesa 3.5.3**.

Mô hình dựa trên tác tử (ABM) mô phỏng dịch cúm lây trong khuôn viên trường, để giúp Ban quản lý trường chọn chính sách phòng dịch: tiêm vaccine, đeo khẩu trang, học online, hoặc kết hợp.

> Chọn chính sách nào để đỉnh dịch và tổng số ca nhiễm thấp nhất, với mức can thiệp hợp lý, khi chưa biết chủng cúm năm nay lây yếu hay mạnh?

Mô hình thuộc nhóm Model-driven DSS (agent-based simulation) và không dùng dữ liệu sinh viên thật.

Đặc tả đầy đủ (mô hình, tham số, nguồn, kết quả, hạn chế) nằm ở [docs/spec.md](docs/spec.md) (v2.0). README này chỉ tóm tắt.

## Cài đặt

Cần **Python 3.12 trở lên**, vì Mesa 3.4+ yêu cầu như vậy.

```powershell
python --version
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

- Nếu PowerShell chặn script khi kích hoạt `.venv`: chạy `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- Máy có nhiều bản Python: xem bằng `py --list`, rồi tạo môi trường bằng bản đích danh, ví dụ `py -3.13 -m venv .venv`.
- VS Code: `Ctrl+Shift+P` → **Python: Select Interpreter** → chọn `.venv`.

## Chạy

```powershell
python model.py                 # tự kiểm tra, bảng hiệu chỉnh p, 11 phương án × 3 trạng thái
python quyet_dinh.py            # chọn phương án theo 4 bước (mục "Chọn phương án")
python -m solara run app.py     # giao diện web tại http://localhost:8765
```

Mỗi lệnh `model.py` và `quyet_dinh.py` chạy vài trăm lượt mô phỏng, mất vài phút.

**Trên giao diện:**
1. Nhập tham số rồi bấm **Reset**.
2. Bấm **▶ Play** để chạy liên tục, hoặc **Next ▶ / ◀ Back** để xem từng ngày.

Khung chính gồm:
- thẻ KPI;
- lưới khuôn viên trường (xanh dương: khỏe, vàng: ủ bệnh, đỏ: bị bệnh, xám: đã khỏi);
- biểu đồ theo ngày, có tô màu những ngày học online.

Thử nhanh: Seed 42, 300 sinh viên, 3 ca ban đầu, 60 ngày, ngưỡng 5, p = 0,20 (trạng thái S3).

Có thể tạo file `.env` (không đưa lên Git) để ẩn dòng "This website runs on Solara" và đặt tên tab:

```
SOLARA_THEME_SHOW_BANNER=False
SOLARA_THEME_TITLE=Mô phỏng dịch cúm
```

## Cấu trúc

| File | Nội dung | Thành phần DSS |
|---|---|---|
| `agents.py` | Trạng thái `State` (S, E, I, R), hằng số dịch tễ, agent `SinhVien` và `BanQuanLy` | Knowledge base |
| `model.py` | `DichCumModel`, `tom_tat_kpi()`, 11 phương án `KICH_BAN`, `so_sanh_kich_ban()` dùng `batch_run`, `hieu_chinh_p()`, `kiem_tra()` | Model + Data management |
| `quyet_dinh.py` | Ràng buộc sức chứa C, TOPSIS, Maximin, phân tích độ nhạy | Model (ra quyết định) |
| `app.py` | Giao diện SolaraViz: ô nhập, thanh trượt, lưới, thẻ KPI, biểu đồ, nút Play/Next/Back | User interface |
| `docs/spec.md` | Đặc tả mô hình v2.0 (15 mục) | Tài liệu |

## Mô hình SEIRS

- **Môi trường:** lưới 30×30, dạng xuyến (torus), lân cận Moore (8 ô kề).
  - 1 ô = 1,8 m × 1,8 m, vì giọt bắn cúm có thể bay xa tới 6 feet (CDC, 2014). Cả lưới ≈ 54 m × 54 m, ví dụ sân, căng tin, sảnh.
  - 1 bước = 1 ngày. Mỗi ngày, mỗi sinh viên sang 1 ô kề ngẫu nhiên.
  - Mô hình dừng khi đạt số ngày tối đa hoặc khi E + I = 0.
- **Trạng thái** (tên lớp theo Hethcote, 2000, tr. 601):

  | Ký hiệu | Tên | Thời gian | Lây cho người khác? |
  |---|---|---|---|
  | S | Khỏe, có thể bị nhiễm | Không giới hạn | Không |
  | E | Ủ bệnh: đã nhiễm nhưng chưa có khả năng lây | 2 ngày | Không |
  | I | Bị bệnh | D = 3–5 ngày, ngẫu nhiên theo từng sinh viên | Có |
  | R | Đã khỏi | Đến hết mô phỏng, được bảo vệ 99,99% | Không |

  Các bước chuyển: S → E khi bị lây; E → I sau 2 ngày; I → R sau D ngày; R → E khi tái nhiễm (xác suất rất nhỏ). Trong Hethcote, lớp R có miễn dịch vĩnh viễn. Mức bảo vệ 99,99%, tức vẫn có thể tái nhiễm, là **giả định của nhóm**; vì có bước R → E nên mô hình được gọi là SEIRS.
- **`SinhVien`** là tác tử phản ứng (reactive).
- **`BanQuanLy`** là tác tử phản ứng theo luật ngưỡng (reactive). Mỗi ngày đếm số ca I:
  - I > T: chuyển học online, toàn bộ sinh viên rời lưới;
  - I < T/2, hoặc hết dịch: cho đi học lại, sinh viên quay về các ô ngẫu nhiên;
  - T = 0 nghĩa là tắt chính sách online.

### Luật lây

1. k = số sinh viên đang ở **I** trong ô của mình và 8 ô kề.
2. Mỗi người trong số k người đó là một lần thử lây độc lập, với xác suất:

   ```
   p_eff = p × (1 − 0,05·m) × (1 − E_vac·v) × (1 − 0,9999·h)
   ```

   m = 1 nếu đeo khẩu trang; v = 1 nếu đã tiêm vaccine; h = 1 nếu đang ở R.

   Ví dụ: p = 0,10, đeo khẩu trang, đã tiêm (E_vac = 0,8), đang ở S → p_eff = 0,10 × 0,95 × 0,2 = 0,019.
3. Xác suất bị lây trong một ngày = 1 − (1 − p_eff)^k.
4. Khi học online, không ai lây cho ai, nhưng bệnh vẫn tiến triển theo ngày.

Mỗi ngày chạy theo thứ tự:
1. Ban quản lý quyết định học online hay học lại.
2. Từng sinh viên, theo thứ tự ngẫu nhiên, tính trạng thái mới (`step`).
3. Tất cả sinh viên cùng áp dụng trạng thái mới và di chuyển (`advance`).
4. Thu thập dữ liệu.

### Tham số và nguồn

| Tham số | Giá trị | Nguồn |
|---|---|---|
| Hiệu quả vaccine (E_vac) | 0,7–0,9, bốc đều 1 lần mỗi lượt chạy | Viện Pasteur TP.HCM, mục 7.1.2: tỷ lệ bảo vệ 70–90% |
| Hiệu quả khẩu trang | 0,05 (= 1 − RR 0,95) | Jefferson et al. (2023), Cochrane: RR 0,95 |
| Tỷ lệ cảm nhiễm ban đầu | 0,9 (10% sinh viên bắt đầu ở R) | Viện Pasteur TP.HCM, mục 6: cảm nhiễm với chủng mới có thể tới 90% |
| Thời gian ủ bệnh | 2 ngày | Viện Pasteur TP.HCM, mục Nguồn truyền nhiễm: 1–5 ngày, trung bình 2 ngày |
| Thời gian bị bệnh (D) | 3–5 ngày | Viện Pasteur TP.HCM, mục Nguồn truyền nhiễm: đào thải vi rút 3–5 ngày sau khi có triệu chứng |
| Mức bảo vệ sau khi khỏi | 99,99% | Giả định của nhóm (trong Hethcote, R có miễn dịch vĩnh viễn) |
| Xác suất di chuyển | 1,0 | Giả định của nhóm |
| Kích thước lưới | 30×30 | Giả định của nhóm |
| Kích thước 1 ô | 1,8 m × 1,8 m | CDC (2014): giọt bắn bay xa tới 6 feet |
| Sức chứa phòng y tế (C) | 10 ca | Giả định của nhóm |
| Số sinh viên / số ca ban đầu / số ngày | 300 / 3 / 60 khi chạy hàng loạt (giao diện mặc định 0) | Giả định của nhóm |

### Trạng thái tự nhiên (p)

| Trạng thái | p | Ghi chú |
|---|---|---|
| S1 – Cúm mùa | 0,10 | Tỷ lệ nhiễm ≈ 6,0%, nằm trong mức tỷ lệ tấn công 5–10% ở người lớn (Viện Pasteur TP.HCM, mục Đặc điểm dịch tễ học) |
| S2 – Trung gian | 0,14 | Tỷ lệ nhiễm ≈ 13,9% |
| S3 – Chủng mới | 0,20 | Tỷ lệ nhiễm ≈ 38,5% |

Kết quả hiệu chỉnh p (`hieu_chinh_p()`, phương án K0, 20 lần chạy):

| p | 0,07 | 0,10 | 0,12 | 0,14 | 0,16 | 0,18 | 0,20 | 0,25 | 0,30 |
|---|---|---|---|---|---|---|---|---|---|
| % sinh viên từng nhiễm | 2,9 | 6,0 | 8,8 | 13,9 | 19,9 | 27,4 | 38,5 | 51,9 | 65,6 |
| Đỉnh dịch (ca) | 3,6 | 4,8 | 6,1 | 8,1 | 10,2 | 14,4 | 16,4 | 22,0 | 30,3 |

## Phương án (11)

| Nhóm | Nội dung | Các mức |
|---|---|---|
| K0 | Không can thiệp | – |
| K1 | Chỉ tiêm vaccine | V = 30%, 60% |
| K2 | Chỉ đeo khẩu trang | M = 50%, 80% |
| K3 | Chỉ học online | T = 5, 10, 15 |
| K4 | Kết hợp | V = 30% + M = 50% + T = 5, 10, 15 |

Không dùng T nhỏ hơn số ca ban đầu (3), vì khi đó trường chuyển online ngay ngày đầu, tương đương đóng cửa trường.

**KPI:**
- đỉnh dịch (số ca I lớn nhất trong một ngày);
- ngày đạt đỉnh (chỉ để tham khảo);
- tổng ca nhiễm (số ca ban đầu + số lần bị lây, tính cả tái nhiễm);
- số ngày học online.

Mỗi phương án chạy 20 lần (seed 0–19) với n = 300, 3 ca ban đầu, 60 ngày, rồi lấy trung bình. Cùng seed thì máy nào chạy cũng ra cùng số.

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

## Chọn phương án (`quyet_dinh.py`)

1. **Ràng buộc C = 10:** loại phương án có đỉnh dịch ở S3 lớn hơn 10 ca (sức chứa phòng y tế).
   - Bị loại: K0, K2 M=50%, K2 M=80%, K3 T=10, K3 T=15.
   - Còn lại 6 phương án.
2. **TOPSIS ở S3**, 5 tiêu chí, tất cả đều càng nhỏ càng tốt:

   | Tiêu chí | Trọng số |
   |---|---|
   | Đỉnh dịch | 0,35 |
   | Tổng ca nhiễm | 0,30 |
   | Số ngày học online | 0,15 |
   | % tiêm vaccine (đại diện cho chi phí) | 0,12 |
   | % đeo khẩu trang (đại diện cho chi phí) | 0,08 |

   | Hạng | Phương án | C* |
   |---|---|---|
   | 1 | **K1 V=60%** | 0,687 |
   | 2 | K4 V=30% M=50% T=5 | 0,591 |
   | 3 | K1 V=30% | 0,585 |
   | 4 | K4 V=30% M=50% T=15 | 0,498 |
   | 5 | K3 T=5 | 0,493 |
   | 6 | K4 V=30% M=50% T=10 | 0,473 |
3. **Maximin (thận trọng):** với mỗi phương án, lấy tổng ca nhiễm xấu nhất trong S1–S3, rồi chọn phương án có giá trị này nhỏ nhất.

   | Phương án | Tổng ca nhiễm xấu nhất (S1–S3) |
   |---|---|
   | **K4 V=30% M=50% T=5** | **17,1** ← được chọn |
   | K3 T=5 | 18,4 |
   | K1 V=60% | 18,5 |
   | K1 V=30% | 38,6 |
   | K4 V=30% M=50% T=10 | 41,4 |
   | K4 V=30% M=50% T=15 | 46,2 |
4. **Độ nhạy:**
   - *Trọng số* (đổi từng tiêu chí từ 0 đến 0,6): K1 V=60% giữ hạng 1 trong hầu hết trường hợp. Phương án hạng 1 chỉ đổi khi:
     - trọng số % tiêm vaccine = 0,2: K4 T=5 lên hạng 1; từ 0,3 trở lên: K3 T=5 lên hạng 1;
     - trọng số tổng ca nhiễm ≤ 0,1: K1 V=30% lên hạng 1;
     - trọng số số ngày online = 0: K3 T=5 lên hạng 1.
   - *Ngưỡng T* (5, 10, 15): TOPSIS luôn chọn K1 V=60%. Maximin chọn K4 T=5 khi T = 5, và K1 V=60% khi T = 10 hoặc 15.
   - *Sức chứa C* (5, 10, 15): TOPSIS luôn chọn K1 V=60%. Maximin chọn K1 V=60% khi C = 5 (chỉ còn 1 phương án), và K4 T=5 khi C = 10 hoặc 15.

**Khuyến nghị:**
- K1 V=60% (tiêm vaccine 60%) là phương án bền vững nhất: hạng 1 TOPSIS và giữ hạng 1 qua hầu hết phép thử độ nhạy.
- Nếu Ban quản lý muốn thận trọng nhất, chọn K4 (vaccine 30% + khẩu trang 50% + học online khi T = 5). Tổng ca xấu nhất của hai phương án chỉ chênh 1,4 ca.

## Giả định và giới hạn

- Viện Pasteur ghi người bệnh đào thải vi rút khoảng 1–2 ngày trước khi khởi phát, nhưng mô hình theo định nghĩa của Hethcote: E chưa lây. Vì vậy mô hình có thể đánh giá thấp tốc độ lây.
- Tỷ lệ cảm nhiễm 90% được Pasteur nêu cho chủng mới, nhưng mô hình áp dụng cho cả 3 trạng thái.
- Theo Cochrane, đeo khẩu trang trong cộng đồng có thể tạo ra ít hoặc không có khác biệt (bằng chứng độ chắc chắn vừa phải). Vì vậy chỉ đeo khẩu trang (K2) gần như không khác không can thiệp.
- Khi học online, mô hình coi như sinh viên không lây cho nhau, nên chính sách online có lợi thế.
- Với vaccine 30% + khẩu trang 50%, ngưỡng T = 15 không bao giờ kích hoạt (0 ngày online ở cả 3 trạng thái); T = 10 chỉ kích hoạt ở S3, trung bình khoảng 1 ngày.
- Mốc 6 feet chỉ đúng với giọt bắn; vi rút trong giọt nhỏ hơn có thể bay xa hơn.
- Mức bảo vệ sau khi khỏi, sức chứa C và trọng số TOPSIS là giả định của nhóm.
- Mô hình chưa có lịch học, các khu vực khác nhau trong trường, hay người ngoài ra vào.

## Nguồn

- Viện Pasteur TP.HCM. (n.d.). *Bệnh cúm*. http://www.pasteurhcm.gov.vn/news/benh-cum-86.html
- Jefferson, T., et al. (2023). Physical interventions to interrupt or reduce the spread of respiratory viruses. *Cochrane Database of Systematic Reviews*. https://www.cebm.ox.ac.uk/publication/1327316
- Centers for Disease Control and Prevention. (2014). *Do your part to slow the spread of flu* [Fact sheet]. https://stacks.cdc.gov/view/cdc/44595
- Hethcote, H. W. (2000). The mathematics of infectious diseases. *SIAM Review, 42*(4), 599–653. https://eventos.fct.unl.pt/5imw/files/2000siamrev.pdf
- ter Hoeven, E., et al. (2025). Mesa 3: Agent-based modeling with Python in 2025. *Journal of Open Source Software*.
- Sánchez-Marrè, M. (2022). *Intelligent Decision Support Systems*. Springer.

## Lỗi thường gặp

| Lỗi | Cách sửa |
|---|---|
| `batch_run() got an unexpected keyword argument 'rng'` | Mesa cũ hơn 3.4. Nâng cấp Mesa (cần Python 3.12+). |
| `No object with name Page found` | Chạy giao diện bằng `python -m solara run app.py`. |
| `address already in use` (cổng 8765) | Đang có một app khác chạy. Tắt nó (`Ctrl+C`) rồi chạy lại. |
| `python` vẫn chạy bản cũ | Tắt hẳn VS Code rồi mở lại, kiểm tra bằng `where.exe python`, hoặc gọi `py -3.x`. |
| Code trên mạng dùng `self.schedule`, `RandomActivation` | Đó là API của Mesa 2. Hãy làm theo tutorial chính thức của Mesa 3. |

## Nhóm

| Thành viên | Vai trò |
|---|---|
| Đỗ Đăng Ninh | Leader, Dev: đặc tả, code, demo |
| TV2 | Lý thuyết, biên tập báo cáo |
| TV3 | Kiến trúc Mesa, `examples/`, video demo |
| TV4 | Mô hình, kết quả, bảng và biểu đồ |

Giảng viên: thầy Phan Hiền.
