import time

import mesa.visualization.solara_viz as solara_viz
import solara
from matplotlib.figure import Figure
from mesa.visualization import Slider, SolaraViz, SpaceRenderer
from mesa.visualization.components import AgentPortrayalStyle
from mesa.visualization.utils import force_update, update_counter

from agents import State
from model import DichCumModel, tom_tat_kpi

CAO_KHUNG = 19  # số hàng lưới bố cục (30 px/hàng); Mesa mặc định 10 làm cắt biểu đồ
solara_viz.make_initial_grid_layout = lambda so_khung: [
    {"i": i, "w": 6, "h": CAO_KHUNG, "moved": False, "x": 6 * (i % 2), "y": CAO_KHUNG * (i // 2)}
    for i in range(so_khung)
]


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


@solara.component
def BangTheoDoi(model):
    update_counter.get()
    df = model.datacollector.get_model_vars_dataframe()
    kpi = tom_tat_kpi(df)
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
        if len(df) > 1:
            solara.FigureMatplotlib(ve_bieu_do(df), format="png", bbox_inches="tight")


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
    components=[BangTheoDoi],
    model_params=model_params,
    name="Mô phỏng dịch cúm trong trường",
)
page
