import time

import numpy as np
import pandas as pd

import mesa.visualization.solara_viz as solara_viz
import solara
from matplotlib.figure import Figure
from mesa.visualization import Slider, SolaraViz, SpaceRenderer
from mesa.visualization.components import AgentPortrayalStyle
from mesa.visualization.utils import force_update, update_counter

from agents import State
from model import MAX_DAYS, N, N_INFECTED, P_TRANG_THAI, DichCumModel, kpi_trung_binh, tom_tat_kpi
from quyet_dinh import S3, SUC_CHUA_C, TRONG_SO, loc_suc_chua, ma_tran_quyet_dinh, maximin, topsis

CAO_KHUNG = 19  # số hàng lưới bố cục (30 px/hàng); Mesa mặc định 10 làm cắt biểu đồ
solara_viz.make_initial_grid_layout = lambda so_khung: (
    [{"i": 0, "w": 12, "h": 60, "moved": False, "x": 0, "y": 0}]  # trang chỉ có 1 khung (Đánh giá): rộng hết, đủ cao
    if so_khung == 1
    else [
        {"i": i, "w": 6, "h": CAO_KHUNG, "moved": False, "x": 6 * (i % 2), "y": CAO_KHUNG * (i // 2)}
        for i in range(so_khung)
    ]
)

TEN_TAB = {"Page 0": "Mô phỏng", "Page 1": "Đánh giá phương án"}
_tab_goc = getattr(solara.v.Tab, "goc", solara.v.Tab)  # solara nạp lại app.py khi sửa file → không bọc 2 lần


def _tab_co_ten(children=(), **kw):  # Mesa đặt cứng nhãn tab "Page {index}"
    return _tab_goc(children=[TEN_TAB.get(c, c) for c in children], **kw)


_tab_co_ten.goc = _tab_goc
solara.v.Tab = _tab_co_ten


class LuoiTruong(SpaceRenderer):
    # Mesa thôi vẽ agent vĩnh viễn sau một lần lưới trống (model rỗng lúc mở app, ngày học online) → luôn vẽ lại
    @property
    def agent_mesh(self):
        return getattr(self, "agent_portrayal", None) is not None

    @agent_mesh.setter
    def agent_mesh(self, gia_tri):
        pass


MAU = {
    State.SUSCEPTIBLE: "tab:blue",
    State.EXPOSED: "gold",
    State.INFECTED: "tab:red",
    State.RECOVERED: "tab:gray",
}


def agent_portrayal(agent):
    return AgentPortrayalStyle(color=MAU[agent.state], size=25)


def o_nhap(nhan):
    return {"type": "InputText", "value": 0, "label": nhan}


def so_nguyen(x):
    try:
        return max(0, int(float(x)))
    except (TypeError, ValueError):
        return 0


class MoHinhGiaoDien(DichCumModel):
    def __init__(self, n=0, n_infected=0, max_days=0, threshold=0, p=0.07, vaccine_rate=0.0, mask_rate=0.0, rng=0):
        self.tham_so = dict(n=n, n_infected=n_infected, max_days=max_days, threshold=threshold,
                            p=p, vaccine_rate=vaccine_rate, mask_rate=mask_rate, rng=rng)
        super().__init__(
            n=so_nguyen(n),
            n_infected=so_nguyen(n_infected),
            max_days=so_nguyen(max_days),
            threshold=so_nguyen(threshold),
            p=p,
            vaccine_rate=vaccine_rate,
            mask_rate=mask_rate,
            rng=so_nguyen(rng),
        )


@solara.component
def DieuKhien(model, *, renderer=None, model_parameters=None, play_interval=100, render_interval=1, use_threads=False):
    update_counter.get()
    dang_chay = solara.use_reactive(False)
    chua_dung = solara.use_reactive(model.value.running)
    loi = solara.use_reactive(None)
    model_parameters = solara.use_reactive(model_parameters if model_parameters is not None else {})
    play_interval = solara.use_reactive(play_interval)
    render_interval = solara.use_reactive(render_interval)

    def dat_model(moi):
        model.value = moi
        chua_dung.value = moi.running
        if renderer is not None:
            renderer.value = solara_viz.copy_renderer(renderer.value, moi)
        force_update()

    def chay_lien_tuc():
        try:
            while dang_chay.value and chua_dung.value:
                time.sleep(play_interval.value / 1000)
                for _ in range(render_interval.value):
                    model.value.step()
                    chua_dung.value = model.value.running
                    if not (dang_chay.value and chua_dung.value):
                        break
                force_update()
            if not chua_dung.value:
                dang_chay.value = False
        except Exception as e:
            loi.value = f"Lỗi khi chạy: {e}"

    solara.lab.use_task(chay_lien_tuc, dependencies=[dang_chay.value, chua_dung.value], prefer_threaded=True)

    def reset():
        dang_chay.value = False
        loi.value = None
        dat_model(type(model.value)(**model_parameters.value))

    def next_():
        model.value.step()
        chua_dung.value = model.value.running
        force_update()

    def back():
        cu = model.value
        moi = type(cu)(**cu.tham_so)
        for _ in range(cu.steps - 1):
            moi.step()
        dat_model(moi)

    with solara.Row(justify="space-between"):
        solara.Button("Reset", color="primary", on_click=reset)
        solara.Button("❚❚ Pause" if dang_chay.value else "▶ Play", color="primary",
                      on_click=lambda: dang_chay.set(not dang_chay.value), disabled=not chua_dung.value)
    with solara.Row(justify="space-between"):
        solara.Button("◀ Back", color="primary", on_click=back, disabled=dang_chay.value or model.value.steps == 0)
        solara.Button("Next ▶", color="primary", on_click=next_, disabled=dang_chay.value or not chua_dung.value)
    if loi.value:
        solara.Error(loi.value)


solara_viz.ModelController = DieuKhien  # Mesa không cho đổi tên nút Step hay thêm nút Back


model_params = {
    "rng": {"type": "InputText", "value": 42, "label": "Seed"},
    "n": o_nhap("Số sinh viên"),
    "n_infected": o_nhap("Số ca ban đầu"),
    "max_days": o_nhap("Số ngày tối đa"),
    "threshold": o_nhap("Ngưỡng học online (0 = tắt)"),
    "p": Slider("Xác suất lây (p)", 0.07, 0.01, 0.20, 0.01),
    "vaccine_rate": Slider("% tiêm vaccine", 0.0, 0.0, 1.0, 0.1),
    "mask_rate": Slider("% đeo khẩu trang", 0.0, 0.0, 1.0, 0.1),
}


DUONG = {"Khoe": "Khỏe (S)", "UBenh": "Ủ bệnh (E)", "Nhiem": "Nhiễm (I)", "Khoi": "Đã khỏi (R)"}
MAU_DUONG = {"Khoe": "tab:blue", "UBenh": "gold", "Nhiem": "tab:red", "Khoi": "tab:gray"}


def ve_luoi(ax):
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect("equal")
    ax.set_title("Khuôn viên trường (lưới 30×30)")


def ve_bieu_do(df):
    fig = Figure(figsize=(7, 5.5))
    tren, duoi = fig.subplots(2, 1, sharex=True, height_ratios=[3, 2])
    for ax, cac_cot, tieu_de in [
        (tren, ["UBenh", "Nhiem"], "Ca đang ủ bệnh và đang nhiễm"),
        (duoi, ["Khoe", "Khoi"], "Khỏe và đã khỏi"),
    ]:
        for cot in cac_cot:
            ax.plot(df.index, df[cot], color=MAU_DUONG[cot], label=DUONG[cot], linewidth=2)
        if df["Online"].any():
            ax.fill_between(df.index, 0, 1, where=df["Online"] > 0, step="mid",
                            transform=ax.get_xaxis_transform(), color="tab:purple", alpha=0.15, label="Học online")
        ax.set_title(tieu_de, fontsize=10)
        ax.set_ylabel("Số sinh viên")
        ax.set_ylim(bottom=0)
        ax.grid(alpha=0.3)
        ax.legend(loc="upper right", fontsize=8)
    duoi.set_xlabel("Ngày")
    fig.tight_layout()
    return fig


DS_PA = solara.reactive({})  # tên -> {vaccine_rate, mask_rate, threshold}; dùng chung 2 tab, ban đầu trống
SO_DA_THEM = solara.reactive(0)  # đánh số PA tăng dần, xóa không làm đổi tên PA khác


def ma_vmt(cs):
    return round(float(cs["vaccine_rate"]), 2), round(float(cs["mask_rate"]), 2), so_nguyen(cs["threshold"])


def them_phuong_an(tham_so):
    v, m, t = ma_vmt(tham_so)
    for ten, cs in DS_PA.value.items():
        if ma_vmt(cs) == (v, m, t):
            return False, f"Không thêm: trùng V/M/T với “{ten}”."
    SO_DA_THEM.value += 1
    ten = f"PA{SO_DA_THEM.value}: V={v:.0%} M={m:.0%} T={t or 'tắt'}"
    DS_PA.value = {**DS_PA.value, ten: dict(vaccine_rate=v, mask_rate=m, threshold=t)}
    return True, f"Đã thêm {ten}, xem ở tab Đánh giá phương án."


def xoa_phuong_an(ten):
    DS_PA.value = {k: v for k, v in DS_PA.value.items() if k != ten}


@solara.component
def BangTheoDoi(model):
    update_counter.get()
    thong_bao = solara.use_reactive(None)
    df = model.datacollector.get_model_vars_dataframe()
    kpi = tom_tat_kpi(df)
    ts = model.tham_so
    khac_mac_dinh = (so_nguyen(ts["n"]), so_nguyen(ts["n_infected"]), so_nguyen(ts["max_days"])) != (N, N_INFECTED, MAX_DAYS)
    with solara.Column(style={"padding": "8px"}):
        if not model.sinh_vien():
            solara.Info("Chưa có sinh viên. Nhập Số sinh viên, Số ca ban đầu, Số ngày tối đa (nhấn Enter sau mỗi ô) → bấm RESET → bấm ▶ Play để chạy liên tục, hoặc Next ▶ / ◀ Back để xem từng ngày.")
        elif model.online:
            solara.Warning(f"Ngày {model.steps}: đang học online, sinh viên ở nhà nên lưới trống.")
        elif not model.running:
            solara.Success(f"Đã dừng ở ngày {model.steps}.")
        else:
            solara.Text(f"Ngày {model.steps}: học trực tiếp.")
        with solara.Row(gap="8px"):
            for nhan, gia_tri in [
                ("Ngày đã chạy / tối đa", f"{model.steps} / {model.max_days}"),
                ("Đỉnh dịch (ca I)", kpi["dinh_dich"]),
                ("Ngày đạt đỉnh", kpi["ngay_dinh"]),
                ("Tổng ca nhiễm", kpi["tong_ca_nhiem"]),
                ("Số ngày online", kpi["so_ngay_online"]),
            ]:
                solara.Card(title=str(gia_tri), subtitle=nhan, margin=0, style={"min-width": "130px"})
        with solara.Row(gap="8px", style={"align-items": "center", "flex-wrap": "wrap"}):
            solara.Button("Đưa vào đánh giá", color="primary", outlined=True, disabled=not model.sinh_vien(),
                          on_click=lambda: thong_bao.set(them_phuong_an(ts)))
            v, m, t = ma_vmt(ts)
            solara.Text(f"V={v:.0%} M={m:.0%} T={t or 'tắt'}", style={"font-weight": "bold"})
            ghi_chu = (f"Đánh giá dùng {N} SV, {N_INFECTED} ca ban đầu, {MAX_DAYS} ngày và p của S1-S3 "
                       f"({'; '.join(str(p).replace('.', ',') for p in P_TRANG_THAI.values())}), chỉ lấy V/M/T từ lượt này")
            if model.sinh_vien() and khac_mac_dinh:
                ghi_chu += f", không dùng {so_nguyen(ts['n'])} SV / {so_nguyen(ts['n_infected'])} ca / {so_nguyen(ts['max_days'])} ngày bạn đã nhập"
            solara.Text(ghi_chu + ".", style={"font-size": "0.85em", "opacity": "0.75"})
        if thong_bao.value:
            (solara.Success if thong_bao.value[0] else solara.Warning)(thong_bao.value[1])
        if len(df) > 1:
            solara.FigureMatplotlib(ve_bieu_do(df), format="png", bbox_inches="tight")


TEN_TIEU_CHI = {
    "dinh_dich": "Đỉnh dịch",
    "tong_ca_nhiem": "Tổng ca nhiễm",
    "so_ngay_online": "Số ngày online",
    "vaccine_rate": "Tỷ lệ vaccine",
    "mask_rate": "Tỷ lệ khẩu trang",
}
MAU_TRANG_THAI = ["#4E79A7", "#F28E2B", "#E15759"]
KET_QUA_PA = {}  # (V, M, T, số seed) -> {trạng thái: KPI}; giữ đến khi tắt app, phương án mới chỉ chạy phần thiếu


def khoa(cs, so_lan):
    return (*ma_vmt(cs), so_lan)


def chay_thieu(ds, so_lan, bao_tien_do):
    """Chạy kpi_trung_binh cho các phương án chưa có trong KET_QUA_PA, báo tiến độ từng ô."""
    thieu = [cs for cs in ds.values() if khoa(cs, so_lan) not in KET_QUA_PA]
    tong, xong = len(thieu) * len(P_TRANG_THAI), 0
    for cs in thieu:
        kq = {}
        for s, p in P_TRANG_THAI.items():
            kq[s] = kpi_trung_binh({"n": N, "n_infected": N_INFECTED, "max_days": MAX_DAYS, "p": p, **cs}, so_lan)
            xong += 1
            bao_tien_do(xong / tong)
        KET_QUA_PA[khoa(cs, so_lan)] = kq


def ghep_kpi(ds, so_lan):
    """{trạng thái: bảng KPI} cho các phương án trong ds đã có kết quả."""
    co = {ten: KET_QUA_PA[khoa(cs, so_lan)] for ten, cs in ds.items() if khoa(cs, so_lan) in KET_QUA_PA}
    return {s: pd.DataFrame({ten: kq[s] for ten, kq in co.items()}).T for s in P_TRANG_THAI} if co else None


def phan_tich(kpi, ds, C, w):
    """Bước 1 lọc C → Bước 2 TOPSIS ở S3 → Bước 3 Maximin. Còn 1 phương án thì chọn luôn (c_sao = None)."""
    k3 = kpi[S3]
    con_lai = loc_suc_chua(k3, C)
    c_sao = None
    if len(con_lai) > 1:
        # ma_tran_quyet_dinh tra V/M theo tên trong KICH_BAN → tên "PA1: ..." ra NaN, điền từ ds
        chinh_sach = pd.DataFrame(ds).T[["vaccine_rate", "mask_rate"]].astype(float)
        c_sao = topsis(ma_tran_quyet_dinh(k3.loc[con_lai]).fillna(chinh_sach), w)
    xau_nhat, chon_maximin = maximin(kpi, con_lai)
    return con_lai, c_sao, (c_sao.idxmax() if c_sao is not None else con_lai[0]), xau_nhat, chon_maximin


def so(x, le=1):
    return f"{x:.{le}f}".replace(".", ",")


def ve_dinh_dich(kpi, C):
    ten = list(kpi[S3].index)
    fig = Figure(figsize=(max(12, 0.9 * len(ten)), 4))
    ax = fig.subplots()
    x, rong = np.arange(len(ten)), 0.27
    for i, (s, k) in enumerate(kpi.items()):
        ax.bar(x + (i - 1) * rong, k.loc[ten, "dinh_dich"], rong, label=s, color=MAU_TRANG_THAI[i])
    ax.axhline(C, color="#B00020", linestyle="--", linewidth=1.5, label=f"Sức chứa C = {C} ca")
    ax.set_xticks(x, ten, rotation=25, ha="right", fontsize=8)
    ax.set_ylabel("Đỉnh dịch trung bình (ca I)")
    ax.set_title(f"Bước 1 - Đỉnh dịch của {len(ten)} phương án ở 3 trạng thái: cột S3 vượt đường đỏ thì bị loại", fontsize=11)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    return fig


def ve_thanh_ngang(gia_tri, chon, tieu_de, nhan_x, dinh_dang, nho_la_tot=False):
    gia_tri = gia_tri.sort_values(ascending=not nho_la_tot)  # phương án tốt nhất nằm trên cùng
    fig = Figure(figsize=(6, 0.55 * len(gia_tri) + 1.4))
    ax = fig.subplots()
    mau = ["#2B5C8F" if ten == chon else "#8CD17D" for ten in gia_tri.index]
    ax.barh(gia_tri.index, gia_tri.values, color=mau, height=0.6)
    for y, v in enumerate(gia_tri.values):
        ax.annotate(dinh_dang(v), (v, y), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
    ax.set_xlim(0, gia_tri.max() * 1.2 if gia_tri.max() > 0 else 1)
    ax.set_title(tieu_de, fontsize=10)
    ax.set_xlabel(nhan_x, fontsize=9)
    ax.tick_params(axis="y", labelsize=8)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return fig


O_TD = {"padding": "4px 8px", "border-bottom": "1px solid rgba(128,128,128,0.3)", "white-space": "nowrap"}


def o(noi_dung, the="td", **kieu):
    solara.v.Html(tag=the, children=[str(noi_dung)], style_=";".join(f"{k}:{v}" for k, v in {**O_TD, **kieu}.items()))


def doc_so_lan(chu):
    """Số lần lặp hợp lệ (số nguyên 1–100) hoặc None."""
    try:
        n = int(str(chu).strip())
    except ValueError:
        return None
    return n if 1 <= n <= 100 else None


@solara.component
def DanhGiaPhuongAn(model):
    so_lan = solara.use_reactive(20)
    loi_n = solara.use_reactive(None)
    C = solara.use_reactive(SUC_CHUA_C)
    trong_so = solara.use_reactive(dict(TRONG_SO))
    tien_do = solara.use_reactive(0.0)
    ds = DS_PA.value

    def chay():
        tien_do.value = 0.0
        chay_thieu(DS_PA.value, so_lan.value, tien_do.set)

    # thêm/xóa phương án hoặc đổi số seed → chỉ chạy phương án chưa có trong cache
    tac_vu = solara.lab.use_task(chay, dependencies=[so_lan.value, tuple(ds)], raise_error=False)

    def dat_so_lan(chu):
        n = doc_so_lan(chu)
        loi_n.set(None if n else f"“{chu}” không hợp lệ: cần số nguyên từ 1 đến 100. Vẫn dùng n = {so_lan.value}.")
        if n:
            so_lan.set(n)

    with solara.Column(style={"padding": "12px"}):
        solara.Markdown(f"### Đánh giá {len(ds)} phương án × 3 trạng thái S1-S3")
        solara.Markdown("Mỗi ô là KPI trung bình nhiều lượt chạy (batch_run), tự chạy khi thêm phương án. "
                        "Đổi sức chứa C hoặc trọng số TOPSIS thì kết quả cập nhật ngay, không cần chạy lại.")
        with solara.Row(style={"align-items": "center"}):
            solara.InputText("Số lần lặp mỗi phương án (seed 0, 1, 2, ...)", value=str(so_lan.value),
                             on_value=dat_so_lan, continuous_update=False, style={"max-width": "320px"})
            solara.Text(f"Mỗi phương án = {len(P_TRANG_THAI)} trạng thái × {so_lan.value} = "
                        f"{len(P_TRANG_THAI) * so_lan.value} lượt")
        if loi_n.value:
            solara.Text(loi_n.value, style={"color": "#B00020", "font-size": "0.85em"})
        solara.Text("Khác ô Seed ở tab Mô phỏng: ô đó chỉ cố định 1 lượt chạy; ở đây mỗi phương án chạy nhiều lần "
                    "với seed khác nhau rồi lấy trung bình. Báo cáo dùng 20 lần.",
                    style={"font-size": "0.85em", "opacity": "0.75"})
        if so_lan.value < 10:
            solara.Warning("Ít lần lặp, kết quả có thể dao động giữa các lần chạy.")
        thieu = sum(khoa(cs, so_lan.value) not in KET_QUA_PA for cs in ds.values())
        if tac_vu.pending and thieu:
            solara.ProgressLinear(tien_do.value * 100)
            solara.Text(f"Đang chạy {thieu} phương án ({thieu * len(P_TRANG_THAI) * so_lan.value} lượt)... {tien_do.value:.0%}")
        if tac_vu.error:
            solara.Error(f"Lỗi khi chạy: {tac_vu.exception}")
            solara.Button("Thử lại", color="primary", on_click=tac_vu)
        if not ds:
            solara.Info("Chưa có phương án nào. Vào tab Mô phỏng, chỉnh V/M/T (% vaccine, % khẩu trang, ngưỡng online), "
                        "bấm Reset rồi bấm Đưa vào đánh giá.")
            return

        kpi = ghep_kpi(ds, so_lan.value)
        if kpi is not None:
            solara.SliderInt("Sức chứa phòng y tế C (ca)", value=C, min=3, max=20)
            solara.Markdown("**Trọng số TOPSIS** (tự chuẩn hóa về tổng = 1; cả 5 tiêu chí càng nhỏ càng tốt)")
            with solara.Row(gap="16px", style={"flex-wrap": "wrap"}):
                for k, v in trong_so.value.items():
                    solara.SliderFloat(TEN_TIEU_CHI[k], value=v, min=0.0, max=0.6, step=0.01,
                                       on_value=lambda moi, k=k: trong_so.set({**trong_so.value, k: moi}))
            tong_w = sum(trong_so.value.values())
            w = {k: v / tong_w for k, v in trong_so.value.items()} if tong_w > 0 else TRONG_SO
            if not (kpi[S3]["dinh_dich"] <= C.value).any():
                solara.Warning(f"Không phương án nào giữ đỉnh dịch S3 ≤ {C.value}: xét cả {len(kpi[S3])} phương án.")
            con_lai, c_sao, chon_topsis, xau_nhat, chon_maximin = phan_tich(kpi, ds, C.value, w)
            hang = c_sao.rank(ascending=False, method="min").astype(int) if c_sao is not None else None

        cot = ["Tên", "V", "M", "T", "Đỉnh S1", "Đỉnh S2", "Đỉnh S3",
               "Tổng ca S1", "Tổng ca S2", "Tổng ca S3", "Ngày online S3", "Kết quả", ""]
        with solara.Div(style={"overflow-x": "auto"}):
            with solara.v.Html(tag="table", style_="border-collapse:collapse;font-size:13px"):
                with solara.v.Html(tag="thead"):
                    with solara.v.Html(tag="tr"):
                        for c in cot:
                            o(c, "th", **{"text-align": "left"})
                with solara.v.Html(tag="tbody"):
                    for ten, cs in ds.items():
                        kieu = {}
                        if kpi is None or ten not in kpi[S3].index:
                            so_lieu, ket_qua = ["…"] * 7, "Đang chạy…"
                        else:
                            so_lieu = [*(so(kpi[s].loc[ten, "dinh_dich"]) for s in P_TRANG_THAI),
                                       *(so(kpi[s].loc[ten, "tong_ca_nhiem"]) for s in P_TRANG_THAI),
                                       so(kpi[S3].loc[ten, "so_ngay_online"])]
                            if ten not in con_lai:
                                ket_qua = f"Loại ở Bước 1 (đỉnh S3 = {so(kpi[S3].loc[ten, 'dinh_dich'])} > C = {C.value})"
                                kieu = {"color": "#9e9e9e"}
                            else:
                                ket_qua = (f"TOPSIS hạng {hang[ten]} (C* = {so(c_sao[ten], 3)})" if c_sao is not None
                                           else "Còn 1 phương án sau Bước 1 → chọn luôn (TOPSIS cần ít nhất 2 phương án)")
                                danh_dau = [nhan for nhan, chon in [("TOPSIS chọn", chon_topsis), ("Maximin chọn", chon_maximin)] if chon == ten]
                                ket_qua += "".join(f" - ★ {d}" for d in danh_dau)
                                if danh_dau:
                                    kieu = {"background": "rgba(255,193,7,0.25)", "font-weight": "bold"}
                        with solara.v.Html(tag="tr", style_=";".join(f"{k}:{v}" for k, v in kieu.items())):
                            for gia_tri in [ten, f"{cs['vaccine_rate']:.0%}", f"{cs['mask_rate']:.0%}",
                                            cs["threshold"] or "tắt", *so_lieu, ket_qua]:
                                o(gia_tri)
                            with solara.v.Html(tag="td", style_=";".join(f"{k}:{v}" for k, v in O_TD.items())):
                                solara.Button("Xóa", small=True, text=True, color="error", on_click=lambda ten=ten: xoa_phuong_an(ten))

        if kpi is None:
            return
        with solara.Row(gap="8px", style={"flex-wrap": "wrap"}):
            for nhan, gia_tri in [
                ("Bước 1 - phương án còn lại", f"{len(con_lai)}/{len(ds)}"),
                (f"Bước 2 - TOPSIS chọn (C* = {c_sao.max():.3f})" if c_sao is not None
                 else "Bước 2 - còn 1 phương án, chọn luôn (TOPSIS cần ít nhất 2 phương án)", chon_topsis),
                (f"Bước 3 - Maximin chọn (xấu nhất {xau_nhat.min():.1f} ca)", chon_maximin),
            ]:
                solara.Card(title=str(gia_tri), subtitle=nhan, margin=0, style={"min-width": "260px"})
        solara.FigureMatplotlib(ve_dinh_dich(kpi, C.value), format="png", bbox_inches="tight")
        with solara.Row(gap="16px"):
            if c_sao is not None:
                with solara.Column(gap="4px"):
                    solara.FigureMatplotlib(
                        ve_thanh_ngang(c_sao, chon_topsis, "Bước 2 - TOPSIS ở S3: C* càng cao càng tốt", "Hệ số C*", lambda v: f"{v:.3f}"),
                        format="png", bbox_inches="tight")
                    # khớp quyet_dinh.topsis: chuẩn hóa vector, mọi tiêu chí càng nhỏ càng tốt
                    solara.Markdown(
                        "- Chuẩn hóa: r = x / √(Σx²) theo từng cột\n"
                        "- Nhân trọng số: v = w × r (tổng w = 1)\n"
                        "- 5 tiêu chí đều càng nhỏ càng tốt: A+ = min mỗi cột, A- = max mỗi cột\n"
                        "- Khoảng cách: S+ = √Σ(v - A+)², S- = √Σ(v - A-)²\n"
                        "- C\\* = S- / (S+ + S-), chọn C\\* lớn nhất",
                        style={"font-size": "12px", "border": "1px solid #ccc", "padding": "4px 8px"})
            solara.FigureMatplotlib(
                ve_thanh_ngang(xau_nhat, chon_maximin, "Bước 3 - Maximin: tổng ca nhiễm ở trạng thái xấu nhất",
                               "Tổng ca nhiễm xấu nhất (càng ít càng tốt)", lambda v: f"{v:.1f} ca", nho_la_tot=True),
                format="png", bbox_inches="tight")
        solara.Markdown(f"_Kết quả từ {so_lan.value} lần lặp mỗi ô ({len(kpi[S3]) * len(P_TRANG_THAI) * so_lan.value} lượt). "
                        "Đổi trọng số hoặc C để xem phương án được chọn có giữ nguyên không (phân tích độ nhạy)._")


def _tu_kiem_tra():
    cu = DS_PA.value, SO_DA_THEM.value
    try:
        DS_PA.value, SO_DA_THEM.value = {}, 0
        for v, m, t in [(0, 0, 0), (0.6, 0, 0), (0.30000000000000004, 0.5, "5")]:
            assert them_phuong_an(dict(vaccine_rate=v, mask_rate=m, threshold=t))[0]
        ds = DS_PA.value
        assert list(ds) == ["PA1: V=0% M=0% T=tắt", "PA2: V=60% M=0% T=tắt", "PA3: V=30% M=50% T=5"], list(ds)
        assert not them_phuong_an(dict(vaccine_rate=0.3, mask_rate=0.5, threshold=5))[0]  # trùng PA3

        chay_thieu(ds, 20, lambda _: None)
        kpi = ghep_kpi(ds, 20)
        con_lai, c_sao, chon_t, xau, chon_m = phan_tich(kpi, ds, SUC_CHUA_C, TRONG_SO)
        pa1, pa2, pa3 = ds
        assert list(con_lai) == [pa2, pa3] and kpi[S3].loc[pa1, "dinh_dich"] == 16.4, kpi[S3]
        assert chon_t == pa2 and round(c_sao[pa2], 3) == 0.762, c_sao
        assert chon_m == pa3 and xau[pa3] == 17.1, xau

        # chỉ 1 phương án ≤ C → chọn luôn, không TOPSIS
        mot = {pa1: ds[pa1], pa2: ds[pa2]}
        con1, c1, t1, _, m1 = phan_tich(ghep_kpi(mot, 20), mot, SUC_CHUA_C, TRONG_SO)
        assert list(con1) == [pa2] and c1 is None and t1 == m1 == pa2

        # xóa giữ tên PA khác; PA mới đánh số tiếp
        xoa_phuong_an(pa2)
        assert them_phuong_an(dict(vaccine_rate=0.4, mask_rate=0.7, threshold=8))[0]
        assert list(DS_PA.value) == [pa1, pa3, "PA4: V=40% M=70% T=8"], list(DS_PA.value)
        assert ghep_kpi({}, 20) is None
        assert [doc_so_lan(x) for x in ["20", " 7 ", "1", "100", "0", "101", "-3", "2.5", "abc", ""]] == \
            [20, 7, 1, 100, None, None, None, None, None, None]
    finally:
        DS_PA.value, SO_DA_THEM.value = cu
    print("_tu_kiem_tra: OK", dict(con_lai=f"{len(con_lai)}/3", TOPSIS=chon_t, C_sao=c_sao[chon_t], Maximin=chon_m, xau_nhat=xau[chon_m]))


model = MoHinhGiaoDien(n=0, n_infected=0, max_days=0, rng=42)

renderer = LuoiTruong(model, backend="matplotlib")
if hasattr(renderer, "setup_agents"):
    renderer.setup_agents(agent_portrayal).render()
else:
    renderer.render(agent_portrayal=agent_portrayal)
renderer.post_process = ve_luoi

page = SolaraViz(
    model,
    renderer,
    components=[(BangTheoDoi, 0), (DanhGiaPhuongAn, 1)],
    model_params=model_params,
    name="Mô phỏng dịch cúm trong trường",
)
page
