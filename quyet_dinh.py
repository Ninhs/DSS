import pandas as pd

from model import KICH_BAN, P_TRANG_THAI, so_sanh_kich_ban

SUC_CHUA_C = 10  # giả định: số ca I cùng lúc phòng y tế tiếp nhận được
S3 = "S3 chủng mới"

TRONG_SO = {
    "dinh_dich": 0.35,
    "tong_ca_nhiem": 0.30,
    "so_ngay_online": 0.15,
    "vaccine_rate": 0.12,
    "mask_rate": 0.08,
}

NGUONG_THU = (5, 10, 15)
SUC_CHUA_THU = (5, 10, 15)


def ma_tran_quyet_dinh(kpi):
    chinh_sach = pd.DataFrame(KICH_BAN).T[["vaccine_rate", "mask_rate"]]
    return kpi.join(chinh_sach)[list(TRONG_SO)].astype(float)


def topsis(X, trong_so):
    chuan = (X**2).sum() ** 0.5
    V = X / chuan.replace(0, 1) * pd.Series(trong_so)
    d_tot = ((V - V.min()) ** 2).sum(axis=1) ** 0.5
    d_xau = ((V - V.max()) ** 2).sum(axis=1) ** 0.5
    return (d_xau / (d_tot + d_xau)).fillna(1).round(4)  # 1 phương án: 0/0 → 1


def doi_trong_so(tieu_chi, w):
    con_lai = 1 - TRONG_SO[tieu_chi]
    return {k: w if k == tieu_chi else v * (1 - w) / con_lai for k, v in TRONG_SO.items()}


def do_nhay_trong_so(X, buoc=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6)):
    return pd.DataFrame(
        {w: {tc: topsis(X, doi_trong_so(tc, w)).idxmax() for tc in TRONG_SO} for w in buoc}
    )


def loc_suc_chua(kpi_s3, C):
    con_lai = kpi_s3.index[kpi_s3["dinh_dich"] <= C]
    if len(con_lai) == 0:
        print(f"CẢNH BÁO: không phương án nào giữ đỉnh dịch S3 <= {C} → xét tất cả")
        return kpi_s3.index
    return con_lai


def maximin(kpi, con_lai):
    xau_nhat = pd.DataFrame({s: k.loc[con_lai, "tong_ca_nhiem"] for s, k in kpi.items()}).max(axis=1)
    return xau_nhat, xau_nhat.idxmin()


def chon(kpi, C, tap):
    con_lai = loc_suc_chua(kpi[S3].loc[tap], C)
    diem = topsis(ma_tran_quyet_dinh(kpi[S3].loc[con_lai]), TRONG_SO)
    return {"con_lai": len(con_lai), "TOPSIS": diem.idxmax(), "Maximin": maximin(kpi, con_lai)[1]}


def kiem_tra_topsis():
    X = pd.DataFrame(
        [[57.8, 223.2, 0, 0, 0], [18.6, 72.8, 0, 0, 0.8], [36.6, 138, 0, 0.3, 0],
         [17.5, 63.4, 0, 0.6, 0], [43.9, 145.8, 20.1, 0, 0], [21.8, 70.8, 1.8, 0.3, 0.5]],
        index=["K0", "K1", "K2", "K3", "K4", "K5"],
        columns=list(TRONG_SO),
    )
    c = topsis(X, TRONG_SO)
    assert abs(c["K1"] - 0.8006) < 1e-3 and abs(c["K4"] - 0.4306) < 1e-3, c
    assert list(c.sort_values(ascending=False).index) == ["K1", "K5", "K3", "K2", "K0", "K4"]
    assert abs(sum(doi_trong_so("dinh_dich", 0.5).values()) - 1) < 1e-9


if __name__ == "__main__":
    kiem_tra_topsis()
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 20)

    kpi = {s: so_sanh_kich_ban(so_lan=20, p=p) for s, p in P_TRANG_THAI.items()}

    print("\n=== Ma trận đầu ra O: đỉnh dịch (ca) theo phương án × trạng thái ===")
    print(pd.DataFrame({s: k["dinh_dich"] for s, k in kpi.items()}))

    print("\n=== KPI đầy đủ theo từng trạng thái ===")
    for s, k in kpi.items():
        print(f"\n{s} (p = {P_TRANG_THAI[s]})\n{k}")

    print(f"\n=== Bước 1: loại phương án có đỉnh dịch ở S3 > C = {SUC_CHUA_C} ===")
    con_lai = loc_suc_chua(kpi[S3], SUC_CHUA_C)
    print(kpi[S3].loc[kpi[S3].index.difference(con_lai), ["dinh_dich"]])
    print("Còn lại:", list(con_lai))

    print("\n=== Bước 2: TOPSIS ở S3 (C* càng cao càng tốt) ===")
    print(topsis(ma_tran_quyet_dinh(kpi[S3].loc[con_lai]), TRONG_SO).sort_values(ascending=False))

    print("\n=== Bước 3: Maximin — tổng ca nhiễm xấu nhất qua S1–S3 ===")
    xau_nhat, chon_mm = maximin(kpi, con_lai)
    print(xau_nhat.sort_values())
    print("-> Chọn:", chon_mm)

    print("\n=== Bước 4a: độ nhạy trọng số (S3), ô = phương án hạng 1 TOPSIS ===")
    print(do_nhay_trong_so(ma_tran_quyet_dinh(kpi[S3].loc[con_lai])))

    print("\n=== Bước 4b: độ nhạy ngưỡng T (chỉ giữ phương án không có ngưỡng hoặc ngưỡng = T) ===")
    print(pd.DataFrame({t: chon(kpi, SUC_CHUA_C, [k for k, cs in KICH_BAN.items() if cs["threshold"] in (0, t)])
                        for t in NGUONG_THU}).T.rename_axis("T"))

    print("\n=== Bước 4c: độ nhạy sức chứa C ===")
    print(pd.DataFrame({c: chon(kpi, c, list(KICH_BAN)) for c in SUC_CHUA_THU}).T.rename_axis("C"))
