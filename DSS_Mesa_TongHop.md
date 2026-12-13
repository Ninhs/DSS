# Tổng hợp đồ án DSS – Đề 04: Mesa

> Môn: Hệ thống hỗ trợ ra quyết định (UEH) · GV: thầy Phan Hiền · Leader: Đỗ Đăng Ninh · Nhóm 4 người
> Cập nhật: 10/12/2026 · Repo: `Ninhs/DSS` · Đặc tả chuẩn: `docs/spec.md` (v2.0)

---

## Mục lục

1. [Đề tài yêu cầu gì](#1-đề-tài-yêu-cầu-gì)
2. [Core của đề tài](#2-core-của-đề-tài)
3. [Mesa là gì](#3-mesa-là-gì)
4. [Kiến trúc và thành phần Mesa](#4-kiến-trúc-và-thành-phần-mesa)
5. [Ví dụ demo: dịch cúm trong trường](#5-ví-dụ-demo-dịch-cúm-trong-trường)
6. [Liên hệ lý thuyết môn học](#6-liên-hệ-lý-thuyết-môn-học)
7. [Khung đặc tả kỹ thuật (theo Simon)](#7-khung-đặc-tả-kỹ-thuật-theo-simon)
8. [Code: cấu trúc, cài đặt, chạy, lỗi thường gặp](#8-code-cấu-trúc-cài-đặt-chạy-lỗi-thường-gặp)
9. [Phân công, GitHub, lịch làm việc](#9-phân-công-github-lịch-làm-việc)
10. [Báo cáo: dàn ý và định dạng](#10-báo-cáo-dàn-ý-và-định-dạng)
11. [Tài liệu đọc (theo thứ tự)](#11-tài-liệu-đọc-theo-thứ-tự)
12. [Tài liệu tham khảo và bài mẫu](#12-tài-liệu-tham-khảo-và-bài-mẫu)
13. [Câu hỏi tự kiểm tra trước khi bảo vệ](#13-câu-hỏi-tự-kiểm-tra-trước-khi-bảo-vệ)
14. [Việc còn mở / cần hỏi thầy](#14-việc-còn-mở--cần-hỏi-thầy)

---

## 1. Đề tài yêu cầu gì

Đề 04 thuộc **nhóm Agent-based** (NetLogo / **Mesa** / AnyLogic). File đề `De tai cuoi ky.pdf` có 4 yêu cầu:

| # | Yêu cầu của đề | Sản phẩm của nhóm |
|---|---|---|
| 1 | Tìm hiểu và giới thiệu nền tảng | Chương 1: ABM là gì, Mesa là gì, so sánh NetLogo / AnyLogic |
| 2 | Giới thiệu thành phần, kiến trúc nền tảng | Chương 2: các module Mesa, sơ đồ kiến trúc, code minh họa |
| 3 | Mô tả 1 ví dụ cho nhóm Agent-Based | Chương 3: đặc tả mô hình dịch cúm trong trường |
| 4 | Làm demo bằng công cụ với mô tả đó | Code Mesa + giao diện web + Chương 4: kết quả |

**Mục đích của thầy** (suy ra từ đề và slide): 3/4 yêu cầu là *hiểu và trình bày*, chỉ 1 yêu cầu là code. Ba nhóm đề (Agent-based, Fuzzy, Rule-based) ứng với 3 nhánh lý thuyết của môn. Điểm nằm ở: **giải thích được**, **nối được với lý thuyết**, **báo cáo rõ ràng**, không nằm ở code phức tạp.

---

## 2. Core của đề tài

**Dựng một "thế giới ảo" trên máy tính để thử trước các phương án, rồi chọn phương án tốt nhất mà không phải thử thật ngoài đời.** Giống phi công tập trên máy giả lập trước khi lái máy bay thật.

| Bộ phận | Là gì | Ví dụ (dịch cúm) |
|---|---|---|
| Agent | Các "nhân vật ảo" tự hành động | Sinh viên, Ban quản lý |
| Môi trường | Nơi agent sống và di chuyển | Lưới 30×30 ô tượng trưng khuôn viên |
| Luật | Quy tắc "nếu… thì…" | Nếu đứng cạnh người bệnh thì có thể bị lây |
| Phương án | Các "núm vặn" để thử | Khẩu trang, vaccine, học online |
| KPI | "Đồng hồ đo" kết quả | Đỉnh dịch, số ngày học online |
| Bộ chọn | So sánh, khuyến nghị | Ràng buộc sức chứa C + TOPSIS + Maximin (Chương 1) |

**Vòng chạy:** vặn núm (phương án) → agent tự hành động theo luật → đọc KPI → bộ chọn đưa ra khuyến nghị.

### Đề tài thuộc lĩnh vực nào của "agent"

| Lĩnh vực | Ví dụ | Đề tài? |
|---|---|---|
| AI agent / LLM agent | Chatbot gọi tool, workflow Dify | Không |
| Agent tự hành, robot | Xe tự lái | Không |
| Hệ đa agent giải bài toán | Agent thương lượng, chia việc | Không |
| **Mô phỏng dựa trên tác tử (ABS/ABM)** | **Dịch bệnh, giao thông, thị trường** | **Có** |

> Câu dán vào báo cáo: *Đề tài thuộc nhánh Agent-based simulation trong nhóm Model-driven IDSS, ứng dụng mô phỏng xã hội vào lĩnh vực dịch tễ học nhằm hỗ trợ ra quyết định chính sách phòng dịch.*

⚠️ **Agent trong Mesa ≠ agent LLM.** Agent Mesa là một object Python có vài thuộc tính và luật nếu–thì trong `step()`. Không có LLM, không gọi tool.

⚠️ **Không phải hệ thống giám sát.** Mô phỏng không dùng dữ liệu sinh viên thật, không phát hiện ai bệnh. Giám sát bằng dữ liệu thật (thiết bị đeo…) là *Data-driven DSS*; mô phỏng là *Model-driven DSS*. Ghép cả hai = *Compound DSS / digital twin* → đưa vào Chương 5 "Hướng phát triển" (kèm câu về quyền riêng tư).

---

## 3. Mesa là gì

- Thư viện **Python mã nguồn mở** để xây mô hình dựa trên tác tử; định vị là lựa chọn thay thế bằng Python cho NetLogo, Repast, MASON.
- Bản ổn định: **Mesa 3.5.x** (nhóm dùng **3.5.3**). Cần **Python ≥ 3.12** (từ bản 3.4.0). Mesa 4 đang pre-release → **không dùng**.
- Cài: `pip install -U "mesa[rec]"`
- Giấy phép Apache-2.0. Bài báo chính thức: ter Hoeven et al. (2025), *Mesa 3: Agent-based modeling with Python in 2025*, JOSS 10(107), 7668.

### So sánh (Chương 1) – cột NetLogo/AnyLogic cần kiểm tra lại trên trang chủ trước khi nộp

| Tiêu chí | Mesa | NetLogo | AnyLogic |
|---|---|---|---|
| Ngôn ngữ | Python | Ngôn ngữ riêng họ Logo | Java + kéo-thả |
| Chi phí | Miễn phí, mã nguồn mở | Miễn phí, mã nguồn mở | Thương mại, có bản PLE miễn phí |
| Giao diện | Web (Solara), tự khai báo | GUI có sẵn | IDE đồ họa đầy đủ |
| Phương pháp | ABM | ABM | ABM, discrete-event, system dynamics |
| Điểm mạnh | Dùng chung pandas, numpy, networkx; chạy hàng loạt kịch bản | Dễ học nhất, thư viện mẫu lớn | Mô hình công nghiệp lớn |
| Điểm yếu | Ít GUI có sẵn, API trực quan hóa còn đổi | Khó nối công cụ phân tích dữ liệu | Nặng, phụ thuộc bản quyền |

---

## 4. Kiến trúc và thành phần Mesa

Mesa chia 3 khối: **mô hình hóa** (Model, Agent, không gian) · **phân tích** (DataCollector, batch_run) · **trực quan hóa** (SolaraViz).

```
        SolaraViz (UI)              batch_run
   slider, bản đồ, biểu đồ     nhiều kịch bản × nhiều lần
            │ đặt tham số, gọi step()     │ tạo và chạy nhiều Model
            ▼                             ▼
   ┌──────────────────── Model ─────────────────────┐
   │  Agent / AgentSet   Không gian     Thời gian   │──────┐
   │  luật trong step()  discrete_space step(),     │      │ trả kết quả
   │                     ô biết hàng xóm run_for()  │      │
   └────────────────────────────────────────────────┘      │
            │ collect() mỗi bước                           │
            ▼                                              ▼
      DataCollector  ─────────────────────────▶  DataFrame (pandas)
```

| Thành phần | Vai trò | API chính |
|---|---|---|
| `Model` | "Thế giới" mô phỏng: agent, thời gian, bộ sinh ngẫu nhiên | `step()`, `run_for()`, `self.agents`, `self.rng` |
| `Agent` | Một tác tử, `unique_id` tự cấp, luật trong `step()` | `mesa.Agent`, `create_agents()` |
| `AgentSet` | Nhóm agent, thứ tự kích hoạt | `shuffle_do()`, `do()`, `select()`, `agg()`, `groupby()` |
| Không gian rời rạc | Lưới/mạng, ô biết hàng xóm | `OrthogonalMooreGrid`, `OrthogonalVonNeumannGrid`, `HexGrid`, `Network`, `VoronoiMesh` |
| Property layer | Mảng numpy lưu giá trị theo ô | `create_property_layer()`, `select_cells()` |
| Lập lịch sự kiện | Sự kiện một lần / định kỳ | `schedule_event()`, `schedule_recurring()` |
| `DataCollector` | Ghi biến model/agent mỗi bước → DataFrame | `collect()`, `get_model_vars_dataframe()` |
| `batch_run` | Chạy qua nhiều tham số và nhiều lần | `mesa.batch_run(..., rng=..., max_steps=...)` |
| `SolaraViz` | Giao diện web | `SolaraViz`, `SpaceRenderer`, `make_plot_component`, `Slider` |

Module cũ `mesa.space` (`MultiGrid`, `SingleGrid`) chỉ còn bảo trì, sẽ bỏ ở Mesa 4 → dùng `mesa.discrete_space`.

**Vòng đời một lần chạy:** khởi tạo Model (không gian, agent, DataCollector) → mỗi bước `agents.shuffle_do("step")` rồi `datacollector.collect(self)` → lặp đến khi dừng → lấy DataFrame / dùng `batch_run`.

### Ánh xạ sang 4 thành phần DSS (Chương 2, slide 5–9)

| Thành phần DSS | Trong Mesa / code nhóm |
|---|---|
| Data management | `DataCollector` + pandas |
| Model management | `Model`, `Agent`, không gian, `batch_run` |
| Knowledge base | Luật hành vi trong `Agent.step()` (luật lây, chuyển trạng thái S/E/I/R, luật ngưỡng của BanQuanLy) |
| User interface | `SolaraViz` (`app.py`) |

---

## 5. Ví dụ demo: dịch cúm trong trường

**Mô phỏng dịch cúm lây trong khuôn viên trường để Ban quản lý trường chọn chính sách phòng dịch.** Mục này tóm tắt `docs/spec.md` (v2.0); chi tiết và nguồn đầy đủ xem file đó.

> Mô tả ngắn: *Nhóm xây dựng mô hình dựa trên tác tử bằng Mesa, mô phỏng dịch cúm lây trong khuôn viên trường theo mô hình SEIRS. Mỗi sinh viên là một agent có trạng thái sức khỏe, di chuyển và tiếp xúc riêng; Ban quản lý là agent bật/tắt học online theo luật ngưỡng. Hệ thống chạy thử 11 phương án phòng dịch dưới 3 mức lây của chủng cúm, rồi chọn phương án bằng ràng buộc sức chứa phòng y tế, TOPSIS và Maximin.*

### Bài toán quyết định (spec.md mục 1)
- Người ra quyết định: Ban quản lý trường.
- Câu hỏi: chọn chính sách phòng dịch nào (tiêm vaccine, đeo khẩu trang, học online hoặc kết hợp) để đỉnh dịch và tổng số ca nhiễm thấp nhất, với mức can thiệp hợp lý.
- Yếu tố không chắc chắn: chưa biết chủng cúm năm nay lây yếu hay mạnh (3 trạng thái S1–S3).
- Loại: không chắc chắn; bán cấu trúc (Simon); tactical (Anthony).

### Đặc tả mô hình (spec.md mục 2–6)

| Thành phần | Mô tả |
|---|---|
| Môi trường | `OrthogonalMooreGrid` 30×30, torus, lân cận Moore (8 ô kề). 1 ô = 1,8 m × 1,8 m (CDC, 2014: giọt bắn bay xa tới 6 feet), lưới ≈ 54 m × 54 m. 1 bước = 1 ngày |
| Agent `SinhVien` (reactive) | `state` (S/E/I/R), `so_ngay_o_trang_thai`, `so_ngay_benh` (D = 3–5), `vaccinated`, `wears_mask`. Mỗi ngày sang 1 ô kề ngẫu nhiên |
| Agent `BanQuanLy` (reactive, phản ứng theo luật ngưỡng) | Mỗi ngày đếm số ca I. I > T → học online (sinh viên rời lưới); I < T/2 hoặc hết dịch → học lại (sinh viên về ô ngẫu nhiên). T = 0 thì tắt |
| Trạng thái SEIRS | S → E khi bị lây; E (ủ bệnh: đã nhiễm nhưng chưa lây) → I sau 2 ngày; I (bị bệnh) → R sau D ngày; R → E khi tái nhiễm. Tên các lớp theo Hethcote (2000, tr. 601). Trong Hethcote, R có miễn dịch vĩnh viễn; mức bảo vệ 99,99% của R là giả định của nhóm |
| Luật lây | k = số người đang ở I trong ô mình và 8 ô kề. Mỗi người là 1 lần thử độc lập với p_eff = p × (1 − 0,05·m) × (1 − E_vac·v) × (1 − 0,9999·h) (m: đeo khẩu trang, v: đã tiêm, h: đang ở R) |
| Học online | Không ai lây cho ai, nhưng bệnh vẫn tiến triển theo ngày |
| Trình tự 1 ngày | BanQuanLy → `SinhVien.step()` (thứ tự ngẫu nhiên) → `SinhVien.advance()` (áp dụng, rồi di chuyển) → DataCollector. Dừng khi hết số ngày tối đa hoặc E + I = 0 |
| KPI | Đỉnh dịch, ngày đạt đỉnh (tham khảo), tổng ca nhiễm (số ca ban đầu + số lần bị lây, tính cả tái nhiễm), số ngày học online |

**Tham số và nguồn (spec.md mục 7.2):**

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

**Trạng thái tự nhiên (spec.md mục 8):**

| Trạng thái | p | Ghi chú |
|---|---|---|
| S1 – Cúm mùa | 0,10 | Tỷ lệ nhiễm ≈ 6,0%, nằm trong mức tỷ lệ tấn công 5–10% ở người lớn (Viện Pasteur TP.HCM, mục Đặc điểm dịch tễ học) |
| S2 – Trung gian | 0,14 | Tỷ lệ nhiễm ≈ 13,9% |
| S3 – Chủng mới | 0,20 | Tỷ lệ nhiễm ≈ 38,5% |

### Tập phương án (11 phương án, spec.md mục 9)

| Nhóm | Nội dung | Các mức | Số phương án |
|---|---|---|---|
| K0 | Không can thiệp | – | 1 |
| K1 | Chỉ tiêm vaccine | V = 30%, 60% | 2 |
| K2 | Chỉ đeo khẩu trang | M = 50%, 80% | 2 |
| K3 | Chỉ học online | T = 5, 10, 15 | 3 |
| K4 | Kết hợp | V = 30% + M = 50% + T = 5, 10, 15 | 3 |

Không dùng T nhỏ hơn số ca ban đầu (3): khi đó trường chuyển online ngay ngày đầu, tương đương đóng cửa trường.

### Kết quả (spec.md mục 14; 20 seed mỗi phương án, Mesa 3.5.3)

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

→ Đây là **ma trận đầu ra O** (11 phương án × 3 trạng thái). Kết quả **tái lập được**: cùng seed thì máy nào chạy cũng ra cùng số.

1. **Ràng buộc C = 10:** loại K0, K2 M=50%, K2 M=80%, K3 T=10, K3 T=15 (đỉnh dịch S3 > 10). Còn lại 6 phương án.
2. **TOPSIS ở S3** (trọng số: đỉnh dịch 0,35 · tổng ca 0,30 · số ngày online 0,15 · % vaccine 0,12 · % khẩu trang 0,08): hạng 1 **K1 V=60%** (C* = 0,687), rồi K4 V=30% M=50% T=5 (0,591), K1 V=30% (0,585), K4 T=15 (0,498), K3 T=5 (0,493), K4 T=10 (0,473).
3. **Maximin** (tổng ca nhiễm xấu nhất qua S1–S3): chọn **K4 V=30% M=50% T=5** (17,1 ca); tiếp theo K3 T=5 (18,4), K1 V=60% (18,5).
4. **Độ nhạy:**
   - Trọng số: K1 V=60% giữ hạng 1 trong hầu hết trường hợp. Chỉ đổi khi trọng số % vaccine = 0,2 (K4 T=5) hoặc ≥ 0,3 (K3 T=5); tổng ca nhiễm ≤ 0,1 (K1 V=30%); số ngày online = 0 (K3 T=5).
   - Ngưỡng T: TOPSIS luôn chọn K1 V=60%; Maximin chọn K4 T=5 khi T = 5, K1 V=60% khi T = 10 hoặc 15.
   - Sức chứa C: TOPSIS luôn chọn K1 V=60%; Maximin chọn K1 V=60% khi C = 5 (chỉ còn 1 phương án), K4 T=5 khi C = 10 hoặc 15.

**Khuyến nghị:** K1 V=60% là phương án bền vững nhất (hạng 1 TOPSIS, giữ hạng 1 qua hầu hết phép thử độ nhạy). Nếu muốn thận trọng nhất thì chọn K4 (vaccine 30% + khẩu trang 50% + học online khi T = 5); tổng ca xấu nhất của hai phương án chỉ chênh 1,4 ca.

**Hạn chế (spec.md mục 15):**
- Pasteur ghi người bệnh đào thải vi rút khoảng 1–2 ngày trước khi khởi phát, nhưng mô hình theo Hethcote: E chưa lây → có thể đánh giá thấp tốc độ lây.
- Tỷ lệ cảm nhiễm 90% được Pasteur nêu cho chủng mới, nhưng mô hình áp dụng cho cả 3 trạng thái.
- Theo Cochrane, khẩu trang trong cộng đồng có thể tạo ra ít hoặc không có khác biệt → K2 gần như không khác K0.
- Khi học online, mô hình coi như sinh viên không lây cho nhau → chính sách online có lợi thế.
- Với vaccine 30% + khẩu trang 50%, T = 15 không bao giờ kích hoạt; T = 10 chỉ kích hoạt ở S3, trung bình khoảng 1 ngày.
- Mốc 6 feet chỉ đúng với giọt bắn; vi rút trong giọt nhỏ hơn có thể bay xa hơn.
- Mức bảo vệ sau khi khỏi, sức chứa C và trọng số TOPSIS là giả định của nhóm.
- Chưa có lịch học, các khu vực khác nhau trong trường, hay người ngoài ra vào.

### Đề tài thay thế (nếu muốn đổi)

| Đề tài | Quyết định | Độ khó | Ghi chú |
|---|---|---|---|
| Hàng đợi căng tin / quán cà phê giờ trưa | Mở mấy quầy / mấy nhân viên | Dễ nhất | Thu dữ liệu thật 1–2 buổi trưa, kiểm chứng được |
| Hàng đợi siêu thị | Mở bao nhiêu quầy | Dễ | Phải xin phép quan sát |
| Tin giả trên mạng xã hội | Gắn nhãn / gỡ bao nhiêu % | Dễ | Logic giống SIR trên mạng |
| Sơ tán tòa nhà | Số lối thoát, vị trí | Trung bình | |
| Gửi xe máy giờ tan học | Phân luồng cổng | Trung bình | Dữ liệu thật |

---

## 6. Liên hệ lý thuyết môn học

| Chương / slide | Lý thuyết | Dùng vào đâu |
|---|---|---|
| Ch.1 slide 4 | Certainty / uncertainty | Bối cảnh bất định của dịch |
| Ch.1 slide 5–6 | Simon (programmed / semi / non-programmed); Anthony (strategic / tactical / operational) | Phân loại quyết định |
| Ch.1 slide 7–8, 14 | Normative vs **descriptive** | Đề tài là mô hình mô tả, giải bằng mô phỏng |
| Ch.1 slide 12–17 | **Quy trình Simon 4 giai đoạn** | Khung của đặc tả và báo cáo |
| Ch.1 slide 15 | Generating alternatives, predicting outcomes, **scenario** | Tập 11 phương án (K0–K4) |
| Ch.1 slide 16 | Evaluation, selection, **sensitivity analysis** | So sánh kịch bản, phân tích độ nhạy |
| Ch.1 slide 18–19 | Ma trận A (phương án), S (trạng thái), O (đầu ra) | A = 11 phương án; S = S1–S3 theo p; O = các KPI |
| Ch.1 slide 20–21 | **Maximin**, Maximax, Alpha-index | Chọn chính sách thận trọng khi bất định (dùng Maximin) |
| Ch.1 slide 23–24 | **TOPSIS** | Xếp hạng chính sách đa tiêu chí |
| Ch.2 slide 5–9 | 4 thành phần DSS | Ánh xạ Mesa |
| Ch.2 slide 10 | Certainty / risk / uncertainty | Mục 1 đặc tả |
| Ch.2 slide 24–25 | Model-driven → AI models → **Agent-based** | Vị trí đề tài |
| Ch.3 slide 3–5 | Agent: autonomous, reactive, proactive, social; dynamic, unpredictable, unreliable | Thiết kế 2 loại agent |
| Ch.3 slide 6 | Kiến trúc deliberative / reactive / hybrid | SinhVien = reactive; BanQuanLy = reactive (phản ứng theo luật ngưỡng) |
| Ch.3 slide 7–8 | Communication, cooperation, **coordination** | BanQuanLy → SinhVien: chuyển online thì sinh viên rời lưới |
| Ch.3 slide 10 | Khung phân tích ví dụ: tác nhân, môi trường, nhiệm vụ, phương pháp | Xương sống Chương 3 |
| Ch.3 slide 14 | Luật "Nếu … thì …" | Luật lây, chuyển trạng thái, luật ngưỡng của BanQuanLy |
| Ch.3 slide 27 | Explanation | Giải thích khuyến nghị |
| Ch.4 | Luật mờ | Không áp dụng (xem bảng dưới) |
| Sách Sánchez-Marrè 5.2.2 (tr.125) | ABS = giao điểm agent computing, social sciences, computer simulation; lợi ích chính là phân tích kịch bản | Chương 1 |
| Sách 5.2.2.1 (tr.126–127) | **Quy trình 11 bước** triển khai ABS | Khung đặc tả, Chương 3 |
| Sách 5.2.2.2 (tr.127) | Ví dụ Southwest Airlines (giảm 75% bốc dỡ, +10 triệu USD) | Minh chứng ABM trong doanh nghiệp |

### Có áp dụng / Không áp dụng (theo spec.md mục 11)

| Kỹ thuật | Áp dụng? | Lý do |
|---|---|---|
| ABM (Mesa) | Có | Đề 04 thuộc nhóm Agent-based; mỗi sinh viên và Ban quản lý là một agent |
| Mô hình SEIRS | Có | Có giai đoạn ủ bệnh (E) và tái nhiễm (R → E); tên lớp theo Hethcote (2000) |
| Chạy lặp 20 seed | Có | Một lần chạy có thể khác xa trung bình; trung bình 20 lần ổn định hơn, cùng seed thì tái lập được |
| Ma trận A–S–O | Có | A = 11 phương án, S = S1–S3 theo p, O = các KPI |
| Ràng buộc C | Có | Loại phương án có đỉnh dịch S3 vượt sức chứa phòng y tế (C = 10 ca) |
| TOPSIS | Có | Xếp hạng đa tiêu chí có trọng số, ở trạng thái S3 |
| Maximin | Có | Quyết định y tế cần thận trọng |
| Phân tích độ nhạy | Có | Kiểm tra phương án được chọn có đổi khi đổi trọng số, ngưỡng T, sức chứa C |
| Số mờ (fuzzy number) | Không | Spec xếp vào kỹ thuật không dùng; bất định về mức lây đã biểu diễn bằng 3 trạng thái S1–S3 |
| Giá trị kỳ vọng / cây quyết định | Không | Không có xác suất cho S1–S3 |
| Maximax / Hurwicz / Leximin | Không | Chọn Maximin vì quyết định y tế cần thận trọng |
| Suy diễn mờ | Không | Thuộc nhóm đề Fuzzy (Ch.4); BanQuanLy dùng luật ngưỡng rõ |
| CLIPS | Không | Thuộc nhóm đề Rule-based, không phải nhóm Agent-based của đề 04 |

**Điểm mạnh nhất khi bảo vệ:** *Mô phỏng Mesa tạo ra ma trận đầu ra O → dùng TOPSIS/Maximin của Chương 1 để chọn chính sách theo quy trình Simon.* Nối Chương 1, 2, 3 thành một mạch.

Ánh xạ quy trình 11 bước của sách → đặc tả:

| Bước trong sách | Mục đặc tả |
|---|---|
| 1–2 Phân tích hệ thống, xác định thực thể | spec.md mục 1 (bài toán), mục 2 (môi trường) |
| 3–5 Loại agent, mục tiêu, nhận thức, hành động | spec.md mục 3–6 (tác tử, SEIRS, luật lây, trình tự) |
| 6–7 Xác định, đặc trưng kịch bản | spec.md mục 7–9 (tham số, trạng thái, phương án) |
| 8–11 Chạy, đánh giá, rút ra quyết định | spec.md mục 10–14 (KPI, phương pháp, kiểm thử, kết quả) |

---

## 7. Khung đặc tả kỹ thuật (theo Simon)

Đặc tả đã viết xong và lưu ở **`docs/spec.md` (v2.0)**, xuất từ Google Docs. Đây là nguồn chuẩn: README, file này và file Excel phải khớp với nó. Spec gồm 15 mục:

1. Bài toán quyết định
2. Môi trường
3. Tác tử
4. Mô hình trạng thái SEIRS
5. Quy tắc lây nhiễm
6. Trình tự một ngày
7. Tham số (7.1 trên giao diện, 7.2 cố định / ngẫu nhiên, có cột Nguồn)
8. Trạng thái tự nhiên (mức lây của chủng cúm)
9. Phương án chính sách (11 phương án)
10. Chỉ số đánh giá (KPI)
11. Phương pháp ra quyết định
12. Kiểm thử tự động (`kiem_tra`)
13. Nguồn
14. Kết quả hiện tại
15. Hạn chế

> Thầy không bắt bẻ con số, nhưng sẽ hỏi **con số lấy từ đâu** → luôn ghi cột "Nguồn".

---

## 8. Code: cấu trúc, cài đặt, chạy, lỗi thường gặp

### Cấu trúc 4 file (theo kiểu ví dụ chính thức của Mesa)

| File | Nội dung | Thành phần DSS |
|---|---|---|
| `agents.py` | `class State(Enum)` (SUSCEPTIBLE, EXPOSED, INFECTED, RECOVERED); hằng số dịch tễ; `class SinhVien(CellAgent)` với `xac_suat_bi_lay()`, `thu_bi_lay()`, `di_chuyen()`, `step()`, `advance()`; `class BanQuanLy(Agent)` | Knowledge base |
| `model.py` | `class DichCumModel(mesa.Model)` (lưới, tạo agent, DataCollector, `dem()`, `chuyen_online()`, `step()`); `tom_tat_kpi()`; `tao_kich_ban()` / `KICH_BAN` (11 phương án); `so_sanh_kich_ban()` dùng `batch_run`; `hieu_chinh_p()`; `kiem_tra()` | Model + Data management |
| `quyet_dinh.py` | `ma_tran_quyet_dinh()`, `topsis()`, `loc_suc_chua()`, `maximin()`, `do_nhay_trong_so()`, `chon()`, `kiem_tra_topsis()` | Model (ra quyết định) |
| `app.py` | Màu theo State, ô nhập + thanh trượt, `SpaceRenderer`, thẻ KPI, biểu đồ E/I và S/R, nút Reset / Play / Back / Next, `SolaraViz` | User interface |

Gọi theo 1 chiều: `app.py` → `model.py` → `agents.py`; `quyet_dinh.py` → `model.py`.

**Điểm kỹ thuật cần giải thích được:** mỗi ngày SinhVien chạy 2 giai đoạn. `step()` = mọi agent *quyết định* dựa trên cùng một "ảnh chụp" của hôm nay; `advance()` = *áp dụng* thay đổi đồng thời rồi di chuyển. Nhờ vậy kết quả không phụ thuộc thứ tự kích hoạt agent.

### Cài đặt (Windows)

```powershell
python --version                      # cần 3.12+
python -m pip install -U "mesa[rec]"
python -m pip show mesa               # nhóm dùng 3.5.3
```

- Có nhiều bản Python: dùng `py --list` để xem; `py -3.13 ...` gọi đích danh bản.
- Muốn `python` mặc định là bản mới: **Edit the system environment variables → Environment Variables → User variables → Path → Edit** → đưa dòng Python mới lên trên cùng (**Move Up**) → OK cả 3 cửa sổ → **tắt hẳn VS Code/terminal rồi mở lại** → `where.exe python` (dòng đầu là bản đang dùng).
- Môi trường ảo (khuyên dùng): `py -3.13 -m venv .venv` → `.venv\Scripts\Activate.ps1` (lỗi script: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`). VS Code: `Ctrl+Shift+P` → **Python: Select Interpreter** → chọn `.venv`.
- `requirements.txt`: `mesa[rec]==3.5.3` · `.gitignore`: `.venv/`, `.env`, `__pycache__/`, `~$*`

### Chạy

```powershell
python model.py                 # tự kiểm tra, bảng hiệu chỉnh p, 11 phương án × 3 trạng thái
python quyet_dinh.py            # chọn phương án theo 4 bước
python -m solara run app.py     # giao diện web http://localhost:8765
```

Trên giao diện: nhập tham số → **Reset** → **▶ Play** (chạy liên tục) hoặc **Next ▶ / ◀ Back** (xem từng ngày). Lưới: xanh dương = khỏe, vàng = ủ bệnh, đỏ = bị bệnh, xám = đã khỏi; biểu đồ tô màu những ngày học online.

### File `.env` (ẩn dòng "This website runs on Solara", đặt tên tab)

```
SOLARA_THEME_SHOW_BANNER=False
SOLARA_THEME_TITLE=Mô phỏng dịch cúm
```
Tạo bằng VS Code (Notepad hay tự thêm đuôi `.txt`).

### Lỗi đã gặp và cách sửa

| Lỗi | Nguyên nhân | Sửa |
|---|---|---|
| `batch_run() got an unexpected keyword argument 'rng'` | Mesa < 3.4 | Nâng cấp Mesa (cần Python 3.12+); code đã tự kiểm tra phiên bản |
| `No object with name Page found` | Chạy giao diện bằng file không có `page` | Chạy `python -m solara run app.py` (bản 3 file) |
| `Unknown option: -e` | Gõ `python -version` | Đúng là `python --version` |
| `python` vẫn ra bản cũ | Terminal chưa nhận PATH mới / thư mục Python trống | Tắt hẳn VS Code, mở lại; `where.exe python`; hoặc dùng `py -3.x` |
| Code trên mạng có `self.schedule`, `RandomActivation` | API Mesa 2 | Không chép; theo tutorial chính thức |

### Deploy (điểm cộng, tuần cuối)

- **Không dùng Vercel**: SolaraViz cần máy chủ chạy liên tục + WebSocket; WebSocket trên Vercel còn beta và bị cắt khi function hết thời lượng (~5 phút) → mất trạng thái model.
- Nên dùng: **Hugging Face Spaces** (Docker, cổng 8765), **Ploomber Cloud** (Solara giới thiệu, miễn phí), **Render** Web Service (gói free ngủ khi ít truy cập → mở trước giờ bảo vệ).
- Khi bảo vệ: chạy `localhost` là ổn định nhất + video dự phòng.

---

## 9. Phân công, GitHub, lịch làm việc

### Phân công

| Người | Phụ trách | Báo cáo | Slide |
|---|---|---|---|
| Ninh: Leader + Dev | Repo, chia việc, họp tuần; đặc tả; toàn bộ code; 2 buổi giải thích code | Review kỹ thuật cả báo cáo | Demo trực tiếp |
| TV2: Lý thuyết + biên tập | ABM, Mesa, NetLogo, AnyLogic; ghép, định dạng báo cáo; tài liệu tham khảo | Ch.1, Ch.5 | Mở đầu; ghép slide |
| TV3: Kiến trúc | Từng module Mesa, code minh họa nhỏ (`examples/`); README; video demo | Ch.2 | Kiến trúc |
| TV4: Mô hình + kết quả | Đặc tả → văn bản ODD; chạy script kịch bản, bảng, biểu đồ | Ch.3, Ch.4 | Ví dụ, kết quả |

Mỗi thành viên phải tự chạy được demo và trả lời được 3 câu: agent có thuộc tính gì · luật lây chạy thế nào · `batch_run` so sánh kịch bản ra sao.

Leader giao việc kèm: **hạn chót + tiêu chí "xong"** · **hỏi tiến độ giữa tuần** · **review trước khi nhận**.

### GitHub (repo cá nhân `Ninhs/DSS`)

- Repo cá nhân **không** giới hạn được "ai push nhánh nào" (chỉ Organization mới có). Cách thực tế: **khóa `main`**.
- **Settings → Branches → Add classic branch protection rule** → pattern `main` → tick **Require a pull request before merging** + **Require approvals = 1** → **không** tick *Do not allow bypassing* → **Create**.
- Mời: **Settings → Collaborators → Add people**.
- Nhánh: `nin/model`, `tv3/examples`, `tv4/results` (TV2 viết Word/Docs, không cần nhánh).
- Thư mục: `model/` (chỉ Ninh sửa), `examples/` (TV3), `results/` (TV4), `docs/spec.md`.
- Quy trình thành viên: `git clone` → `git checkout <nhánh>` → sửa → `git add .` → `git commit -m "..."` → `git push` → **Pull requests → New pull request** (base `main` ← compare nhánh) → Ninh review, **Merge**.
- Muốn khóa chặt mỗi người một nhánh: chuyển repo sang Organization free (**Settings → General → Transfer ownership**) → mục *Restrict who can push to matching branches*; hoặc dùng fork.

### Lịch (cập nhật 25/11, giả định nộp 15/12)

**Đã xong:** repo GitHub · code demo lõi (không giao diện + SolaraViz + vaccine, khẩu trang, BanQuanLy + batch_run 6×20) · TV4 đọc ODD.

**Đợt 1 (25–29/11): cả nhóm bắt kịp**
- [ ] Cả nhóm: Python 3.12+, `pip install -r requirements.txt`
- [ ] Cả nhóm: clone repo, chạy `python model.py` và `python -m solara run app.py`
- [ ] Cả nhóm: tutorial Creating Your First Model
- [ ] Ninh: đặc tả theo khung Simon → gửi Claude review
- [ ] Ninh: buổi giải thích code lần 1 (online, cuối tuần)
- [ ] TV2: gom tài liệu, bắt đầu nháp Ch.1 · TV3: đọc Overview, liệt kê module · TV4: bắt đầu nháp Ch.3
- [ ] Mốc 29/11: đặc tả duyệt, cả nhóm chạy được model

**Tuần nhẹ (30/11–6/12): không có hạn chót** – tùy chọn: viết tiếp nháp Ch.1–3; Ninh thêm TOPSIS + độ nhạy.

**Đợt 2 (7–11/12): hoàn thiện**
- [ ] Ninh: TOPSIS + phân tích độ nhạy; review Ch.1–4
- [ ] TV2: xong Ch.1, Ch.5 · TV3: xong Ch.2, PR `examples/` · TV4: bảng, biểu đồ, xong Ch.3, Ch.4
- [ ] TV2 + TV3: review chéo Ch.3–4, bắt đầu slide
- [ ] Mốc 11/12: đủ nháp 5 chương, demo có khuyến nghị

**Đợt 3 (12–15/12): đóng gói**
- [ ] TV2: ghép báo cáo + slide · TV3: README + video 2–3 phút
- [ ] Ninh: buổi giải thích code lần 2, hỏi thử mỗi người 3 câu
- [ ] Cả nhóm: tập thuyết trình 2 lần có bấm giờ
- [ ] Mốc 15/12: nộp

---

## 10. Báo cáo: dàn ý và định dạng

### Dàn ý

0. Bìa (logo UEH, môn, đề tài, GV, thành viên + MSSV) · **Bảng phân công và mức độ đóng góp** · Mục lục, danh mục hình/bảng/từ viết tắt
1. **Chương 1 – Giới thiệu:** ABM và vị trí trong Model-driven IDSS · Mesa (lịch sử, đặc điểm, cài đặt) · So sánh NetLogo, AnyLogic
2. **Chương 2 – Thành phần và kiến trúc Mesa:** sơ đồ kiến trúc · từng module + code ngắn · vòng đời mô phỏng · trực quan hóa SolaraViz · ánh xạ 4 thành phần DSS
3. **Chương 3 – Mô tả ví dụ (ODD + khung 4 bước slide 10 Ch.3):** bài toán quyết định · agent, môi trường, luật, tham số, KPI · agent thể hiện 4 đặc tính Wooldridge ra sao
4. **Chương 4 – Demo và kết quả:** ảnh giao diện, hướng dẫn chạy · bảng so sánh kịch bản, biểu đồ · TOPSIS/Maximin · khuyến nghị + giải thích
5. **Chương 5 – Kết luận, hạn chế, hướng phát triển** (dữ liệu thật/thiết bị đeo → digital twin, quyền riêng tư)
6. Tài liệu tham khảo (APA) · Phụ lục: link GitHub, hướng dẫn cài đặt

### Định dạng (đề không quy định → hỏi thầy; nếu không có mẫu dùng chuẩn phổ biến)

- A4; lề trên 2, dưới 2, trái 3, phải 2 cm; Times New Roman 13; giãn dòng 1.5; căn đều; có mục lục
- Tên bảng, nội dung bảng, tên hình cỡ 12; chú thích cuối trang cỡ 11

---

## 11. Tài liệu đọc (theo thứ tự)

### Mesa
- [ ] Giới thiệu Mesa (2025): https://www.youtube.com/watch?v=BFPzuG_XXFo
- [ ] Creating Your First Model: https://mesa.readthedocs.io/stable/tutorials/0_first_model.html
- [ ] Agent Activation (`shuffle_do`, `do`): https://mesa.readthedocs.io/stable/tutorials/2_agent_activation.html
- [ ] Adding Space (`OrthogonalMooreGrid`): https://mesa.readthedocs.io/stable/tutorials/4_adding_space.html
- [ ] Collecting Data (`DataCollector`): https://mesa.readthedocs.io/stable/tutorials/5_collecting_data.html
- [ ] Basic Visualization: https://mesa.readthedocs.io/stable/tutorials/6_visualization_basic.html
- [ ] SpaceRenderer: https://mesa.readthedocs.io/stable/tutorials/8_visualization_rendering_with_space_renderer.html
- [ ] Parameter Sweeps (`batch_run`): https://mesa.readthedocs.io/stable/tutorials/11_batch_run.html
- [ ] Comparing Scenarios: https://mesa.readthedocs.io/stable/tutorials/12_comparing_scenarios.html
- [ ] Overview (kiến trúc, cho Ch.2): https://mesa.readthedocs.io/stable/overview.html
- [ ] Core Examples (Virus on a Network…): https://mesa.readthedocs.io/stable/examples.html
- [ ] Ví dụ dịch bệnh bằng Mesa – HSMA (API cũ, xem ý tưởng): https://www.youtube.com/watch?v=0qQsvLfPias
- [ ] Playlist Complexity Explorer (API cũ): https://www.youtube.com/playlist?list=PLF0b3ThojznRpQOd7iFukqXybbMV_vwZn
- [ ] Mesa 2.0 – Tom Pike, Google Colab (API cũ): https://www.youtube.com/watch?v=8P5P7NpCx5o

### Mô hình SEIRS (Hethcote 2000)
- [ ] Hethcote (2000), *The mathematics of infectious diseases*, tr. 601 (định nghĩa các lớp S, E, I, R): https://eventos.fct.unl.pt/5imw/files/2000siamrev.pdf
- [ ] 3Blue1Brown – Simulating an epidemic: https://www.youtube.com/watch?v=gxAaO2rsdIs

### Lý thuyết agent
- [ ] Slide Ch.3, slide 3–8, 10, 14, 27
- [ ] Sách Sánchez-Marrè, mục 5.2 (tr.118–128), đặc biệt 5.2.2.1 (tr.126–127)

### Ra quyết định
- [ ] Slide Ch.1, slide 12–24 (Simon, A-S-O, Maximin, TOPSIS)
- [ ] TOPSIS Explained Step-by-Step: https://www.youtube.com/watch?v=BAuZb-Vob8Y

### Khái niệm DSS (cho TV2, Ch.1)
- [ ] What is a Decision Support System? (9 phút): https://www.youtube.com/watch?v=3ZVCg3wQJFI
- [ ] Decision Support Systems in Business: https://www.youtube.com/watch?v=ziMEAa9-nKY
- [ ] Demo một công cụ DSS thực tế (CERTH/HIT): https://www.youtube.com/watch?v=YzGTyHfl0QI

> Code theo **tutorial chính thức** (đúng Mesa 3.5.3). Video cũ chỉ xem ý tưởng.

---

## 12. Tài liệu tham khảo và bài mẫu

Không tìm thấy bài cuối kỳ UEH công khai cho đề này → hỏi anh chị khóa trước học thầy Phan Hiền. Tài liệu gần nhất:

| Tài liệu | Dùng để |
|---|---|
| Viện Pasteur TP.HCM, *Bệnh cúm*: http://www.pasteurhcm.gov.vn/news/benh-cum-86.html | Tỷ lệ tấn công (mục Đặc điểm dịch tễ học), ủ bệnh và thời gian lây (mục Nguồn truyền nhiễm), cảm nhiễm (mục 6), vaccine (mục 7.1.2) |
| Jefferson et al. (2023), Cochrane, *Physical interventions to interrupt or reduce the spread of respiratory viruses*: https://www.cebm.ox.ac.uk/publication/1327316 | Hiệu quả khẩu trang (RR 0,95) |
| CDC (2014), *Do your part to slow the spread of flu*: https://stacks.cdc.gov/view/cdc/44595 | Giọt bắn bay xa tới 6 feet → 1 ô = 1,8 m |
| Hethcote (2000), *The mathematics of infectious diseases*, SIAM Review 42(4): https://eventos.fct.unl.pt/5imw/files/2000siamrev.pdf | Tên các lớp S, E, I, R; E = đã nhiễm nhưng chưa lây (tr. 601) |
| Mẫu bìa tiểu luận UEH: https://docs.google.com/document/d/1QmRVHGRZPyJD0RZGCeaLXWM1jZj4F7fz/export?format=pdf | Trang bìa |
| Sulis & Terna (2021), *An Agent-based Decision Support for a Vaccination Campaign*: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8477974/ | **Gần đề tài nhất** – mẫu Ch.3–4 |
| *Agent Based Virus Model using NetLogo*: https://arxiv.org/pdf/2102.00844 | Cách mô tả luật, tham số |
| Siebers & Aickelin, *Introduction to Multi-Agent Simulation*: https://arxiv.org/pdf/0803.3905 | Ch.1 – "mô phỏng là công cụ hỗ trợ ra quyết định" |
| Luận văn hệ trợ giúp ra quyết định (ĐH Hải Phòng): https://lib.hpu.edu.vn/jspui/bitstream/123456789/29464/1/Nguyen-Dang-Hiep-CHCNTTK2.pdf | Mẫu tiếng Việt phần lý thuyết DSS |
| Mesa GitHub: https://github.com/mesa/mesa · PyPI: https://pypi.org/project/Mesa/ | Thông tin nền tảng |
| Ghi chú phát hành Mesa 3.4.0: https://zenodo.org/records/18047821 | Python 3.12+, batch_run `rng` |
| Solara deploy: https://solara.dev/docs/deploying/cloud-hosted | Deploy |
| Quy định trình bày (tham khảo): https://ctc.ctu.edu.vn/images/upload/VLVH/thoikhoabieu/2024_2025_1/263_QD-Trinh-Bay-CD-TL-LV-DA_CSE_2024.pdf | Định dạng |

Tài liệu môn (trong Project DSS): slide Ch.1 *Management Support Systems*, Ch.2 *Decision Support System*, Ch.3 *Model-driven IDSS*, Ch.4 *Fuzzy inference*; Sánchez-Marrè (2022), *Intelligent Decision Support Systems*, Springer; Turban et al. (2007), *Decision Support Systems and Intelligent Systems*, 7th ed.; Wooldridge (2002).

---

## 13. Câu hỏi tự kiểm tra trước khi bảo vệ

1. Mesa là gì, khác NetLogo và AnyLogic ở điểm nào?
2. Kể các thành phần của Mesa và ánh xạ sang 4 thành phần DSS.
3. Đề tài nằm ở đâu trong phân loại DSS / IDSS? Vì sao là Model-driven, không phải Data-driven?
4. Agent `SinhVien` có những thuộc tính gì? Thể hiện đặc tính autonomous, reactive ra sao?
5. Vì sao `BanQuanLy` là tác tử phản ứng (reactive)? Coordination giữa 2 loại agent diễn ra thế nào?
   - *Gợi ý:* BanQuanLy không lập kế hoạch, chỉ phản ứng theo luật ngưỡng: I > T → học online; I < T/2 hoặc hết dịch → học lại. Coordination: khi học online, mọi SinhVien rời lưới nên không lây cho nhau.
6. Luật lây nhiễm chạy thế nào? Công thức p_eff?
   - *Gợi ý (spec.md mục 5):* k = số người ở I trong ô mình và 8 ô kề; mỗi người là 1 lần thử với p_eff = p × (1 − 0,05·m) × (1 − E_vac·v) × (1 − 0,9999·h). Ví dụ p = 0,10, đeo khẩu trang, đã tiêm (E_vac = 0,8), đang ở S → 0,10 × 0,95 × 0,2 = 0,019.
7. Vì sao cần `step()` và `advance()` tách riêng?
8. Vì sao chạy mỗi kịch bản 20 lần với seed khác nhau? Seed giúp gì?
9. Ma trận A, S, O trong đề tài là gì? Chọn chính sách bằng TOPSIS / Maximin thế nào?
   - *Gợi ý:* A = 11 phương án; S = S1–S3 theo p (0,10 / 0,14 / 0,20); O = các KPI. Loại phương án có đỉnh dịch S3 > C = 10 → TOPSIS ở S3 → Maximin trên tổng ca nhiễm xấu nhất qua S1–S3 → phân tích độ nhạy.
10. Các tham số lấy từ đâu? Hạn chế lớn nhất của mô hình là gì?
   - *Gợi ý:* Tham số có nguồn ở spec.md mục 7.2 (Viện Pasteur TP.HCM, Cochrane, CDC; phần còn lại ghi rõ là giả định của nhóm). Hạn chế ở spec.md mục 15, ví dụ: E chưa lây nên có thể đánh giá thấp tốc độ lây; khi học online coi như không ai lây cho ai.
11. Mô phỏng này khác một hệ thống giám sát dịch bệnh ở điểm nào?
12. Nếu áp dụng thực tế thì cần thêm gì?

---

## 14. Việc còn mở / cần hỏi thầy

- [ ] Hạn nộp và ngày bảo vệ (lịch đang giả định 15/12)
- [ ] Hình thức nộp: Word hay PDF, có cần slide và code không, giới hạn số trang?
- [ ] Thời lượng thuyết trình và demo?
- [ ] Thầy có mẫu báo cáo không?
- [ ] Thầy chấm nặng phần demo hay phần trình bày, giải thích?
- [ ] TV4: cập nhật Chương 3–4 theo số liệu mới (spec.md mục 14)
- [ ] Ninh: review Chương 1–4; buổi giải thích code lần 2
- [ ] Ninh: khóa nhánh `main` trên GitHub (Require PR + 1 approval)
- [ ] Comment ghi nguồn trong `agents.py` chưa theo cách ghi tên mục của spec.md (cần sửa code)
- [x] Đã xong 10/12: đặc tả v2.0 (`docs/spec.md`), TOPSIS + Maximin + độ nhạy (`quyet_dinh.py`), khung KPI trên giao diện
