import inspect

import mesa
import pandas as pd
from mesa.discrete_space import OrthogonalMooreGrid

import agents as ag
from agents import HIEU_QUA_VACCINE, BanQuanLy, SinhVien, State

P_TRANG_THAI = {"S1 cúm mùa": 0.10, "S2 trung gian": 0.14, "S3 chủng mới": 0.20}  # chọn theo bảng hiệu_chinh_p() khi E không lây
N, N_INFECTED, MAX_DAYS = 300, 3, 60  # Giả định của nhóm


class DichCumModel(mesa.Model):
    def __init__(
        self,
        n=N,
        width=30,
        height=30,
        n_infected=N_INFECTED,
        p=0.12,
        vaccine_rate=0.0,
        mask_rate=0.0,
        threshold=0,
        max_days=MAX_DAYS,
        hieu_qua_vaccine=None,
        ty_le_cam_nhiem=0.9,  # Pasteur mục 6: cảm nhiễm với chủng mới tới 90%
        rng=None,
    ):
        super().__init__(rng=rng)
        if hieu_qua_vaccine is None:
            hieu_qua_vaccine = self.random.uniform(*HIEU_QUA_VACCINE)
        self.hieu_qua_vaccine = hieu_qua_vaccine
        self.p = p
        self.vaccine_rate = vaccine_rate
        self.mask_rate = mask_rate
        self.threshold = threshold
        self.max_days = max_days
        self.online = False
        self.n_infected = min(n_infected, n)
        self.so_lan_bi_lay = 0

        # 1 ô = 1,8 m × 1,8 m (CDC 2014: giọt bắn cúm bay tới 6 feet); lưới 30×30 ≈ 54 m × 54 m
        self.grid = OrthogonalMooreGrid((width, height), torus=True, random=self.random)

        if n == 0 or max_days == 0:
            self.n_infected = 0
            self.running = False
        else:
            o_ngau_nhien = self.random.choices(self.grid.all_cells.cells, k=n)
            trang_thai_dau = [State.INFECTED] * self.n_infected + [
                State.SUSCEPTIBLE if self.random.random() < ty_le_cam_nhiem else State.RECOVERED
                for _ in range(n - self.n_infected)
            ]
            SinhVien.create_agents(self, n, o_ngau_nhien, state=trang_thai_dau)
        BanQuanLy(self)

        self.datacollector = mesa.DataCollector(
            model_reporters={
                "Khoe": lambda m: m.dem(State.SUSCEPTIBLE),
                "UBenh": lambda m: m.dem(State.EXPOSED),
                "Nhiem": lambda m: m.dem(State.INFECTED),
                "Khoi": lambda m: m.dem(State.RECOVERED),
                "Online": lambda m: int(m.online),
                "TongCa": lambda m: m.n_infected + m.so_lan_bi_lay,
            }
        )
        self.datacollector.collect(self)

    def sinh_vien(self):
        return self.agents_by_type.get(SinhVien, [])

    def dem(self, trang_thai):
        return sum(1 for sv in self.sinh_vien() if sv.state == trang_thai)

    def chuyen_online(self, online):
        if online == self.online:
            return
        self.online = online
        o = self.grid.all_cells.cells
        for sv in self.sinh_vien():
            sv.cell = None if online else self.random.choice(o)

    def step(self):
        self.agents_by_type[BanQuanLy].do("step")
        sinh_vien = self.sinh_vien()
        if sinh_vien:
            sinh_vien.shuffle_do("step")
            sinh_vien.do("advance")
        het_dich = self.dem(State.EXPOSED) + self.dem(State.INFECTED) == 0
        if het_dich:
            self.chuyen_online(False)  # BanQuanLy xét trước khi SV khỏi → hết dịch thì cho về trường
        self.datacollector.collect(self)

        if self.steps >= self.max_days or het_dich:
            self.running = False


def tom_tat_kpi(df):
    return {
        "dinh_dich": int(df["Nhiem"].max()),
        "ngay_dinh": int(df["Nhiem"].idxmax()),
        "tong_ca_nhiem": int(df["TongCa"].iloc[-1]),
        "so_ngay_online": int(df["Online"].sum()),
    }


def tao_kich_ban(ds_vaccine=(0.3, 0.6), ds_khau_trang=(0.5, 0.8), ds_nguong=(5, 10, 15), ket_hop=(0.3, 0.5)):
    khong = dict(vaccine_rate=0.0, mask_rate=0.0, threshold=0)
    v, m = ket_hop
    return {
        "K0 Khong lam gi": khong,
        **{f"K1 V={x:.0%}": {**khong, "vaccine_rate": x} for x in ds_vaccine},
        **{f"K2 M={x:.0%}": {**khong, "mask_rate": x} for x in ds_khau_trang},
        **{f"K3 T={t}": {**khong, "threshold": t} for t in ds_nguong},
        **{f"K4 V={v:.0%} M={m:.0%} T={t}": dict(vaccine_rate=v, mask_rate=m, threshold=t) for t in ds_nguong},
    }


KICH_BAN = tao_kich_ban()

BATCH_RUN_CO_RNG = "rng" in inspect.signature(mesa.batch_run).parameters


def kpi_trung_binh(tham_so, so_lan):
    seeds = list(range(so_lan))
    if BATCH_RUN_CO_RNG:
        tham_so, cach_lap = tham_so, {"rng": seeds}
    else:
        tham_so, cach_lap = {**tham_so, "rng": seeds}, {"iterations": 1}
    ket_qua = mesa.batch_run(
        DichCumModel,
        parameters=tham_so,
        **cach_lap,
        max_steps=MAX_DAYS,
        data_collection_period=1,
        display_progress=False,
    )
    df = pd.DataFrame(ket_qua)
    kpi_tung_lan = [tom_tat_kpi(run.set_index("Step")) for _, run in df.groupby("RunId")]
    return pd.DataFrame(kpi_tung_lan).mean().round(1)


def so_sanh_kich_ban(so_lan=20, p=0.07, ds_vaccine=(0.3, 0.6), ds_khau_trang=(0.5, 0.8), ds_nguong=(5, 10, 15), ket_hop=(0.3, 0.5)):
    co_dinh = dict(n=N, n_infected=N_INFECTED, max_days=MAX_DAYS, p=p)
    kich_ban = tao_kich_ban(ds_vaccine, ds_khau_trang, ds_nguong, ket_hop)
    dong = [{"kich_ban": ten, **kpi_trung_binh({**co_dinh, **cs}, so_lan)} for ten, cs in kich_ban.items()]
    return pd.DataFrame(dong).set_index("kich_ban")


def hieu_chinh_p(ds_p=(0.07, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.25, 0.30), so_lan=20):
    dong = []
    for p in ds_p:
        kpi = kpi_trung_binh({**KICH_BAN["K0 Khong lam gi"], "n": N, "n_infected": N_INFECTED, "max_days": MAX_DAYS, "p": p}, so_lan)
        dong.append({"p": p, "pct_tung_nhiem": round(100 * kpi["tong_ca_nhiem"] / N, 1), "dinh_dich": kpi["dinh_dich"]})
    return pd.DataFrame(dong).set_index("p")


def chay(model):
    while model.running:
        model.step()
    return model.datacollector.get_model_vars_dataframe()


def kiem_tra():
    for s in range(5):
        df = chay(DichCumModel(p=0.12, threshold=5, rng=s))
        assert (df[["Khoe", "UBenh", "Nhiem", "Khoi"]].sum(axis=1) == N).all()

    assert tom_tat_kpi(chay(DichCumModel(p=0, rng=1)))["tong_ca_nhiem"] == N_INFECTED

    assert chay(DichCumModel(threshold=10, rng=7)).equals(chay(DichCumModel(threshold=10, rng=7)))

    m = DichCumModel(n=1, n_infected=0, p=0, rng=3)
    sv = m.sinh_vien()[0]
    sv.state = sv.next_state = State.EXPOSED
    assert 3 <= sv.so_ngay_benh <= 5
    lich_su = [sv.state]
    for _ in range(2 + sv.so_ngay_benh):
        m.step()
        lich_su.append(sv.state)
    assert lich_su == [State.EXPOSED] * 2 + [State.INFECTED] * sv.so_ngay_benh + [State.RECOVERED], lich_su

    thay_bat = thay_tat = False
    for s in range(20):
        m = DichCumModel(p=0.12, threshold=5, rng=s)
        while m.running:
            truoc, ca_truoc = m.online, m.so_lan_bi_lay
            m.step()
            if m.online:
                thay_bat = True
                assert all(sv.cell is None for sv in m.sinh_vien())
                assert m.so_lan_bi_lay == ca_truoc
            if truoc and not m.online:
                thay_tat = True
                assert all(sv.cell is not None for sv in m.sinh_vien())
        if thay_bat and thay_tat:
            break
    assert thay_bat and thay_tat

    def hai_nguoi(trang_thai_b, trang_thai_a=State.INFECTED):
        m = DichCumModel(n=2, n_infected=1, p=1, ty_le_cam_nhiem=1, rng=0)
        m.chuyen_online(True)
        m.chuyen_online(False)
        a, b = m.sinh_vien()
        a.state = a.next_state = trang_thai_a
        b.state = b.next_state = trang_thai_b
        b.cell = a.cell
        m.step()
        return b.state

    assert hai_nguoi(State.SUSCEPTIBLE) == State.EXPOSED
    assert hai_nguoi(State.SUSCEPTIBLE, State.EXPOSED) == State.SUSCEPTIBLE  # E không lây

    cu = ag.MIEN_DICH_SAU_KHOI
    ag.MIEN_DICH_SAU_KHOI = 0
    try:
        assert hai_nguoi(State.RECOVERED) == State.EXPOSED
    finally:
        ag.MIEN_DICH_SAU_KHOI = cu
    assert ag.MIEN_DICH_SAU_KHOI == 0.9999

    assert all(0.7 <= DichCumModel(rng=s).hieu_qua_vaccine <= 0.9 for s in range(20))
    assert DichCumModel(hieu_qua_vaccine=0.8, rng=0).hieu_qua_vaccine == 0.8

    assert all(DichCumModel(ty_le_cam_nhiem=1, rng=s).dem(State.RECOVERED) == 0 for s in range(5))
    ty_le_r = sum(DichCumModel(rng=s).dem(State.RECOVERED) for s in range(20)) / (20 * N)
    assert 0.07 <= ty_le_r <= 0.13, ty_le_r

    m = DichCumModel(n=0, n_infected=0, max_days=0)
    assert m.running is False and tom_tat_kpi(m.datacollector.get_model_vars_dataframe())["tong_ca_nhiem"] == 0
    m = DichCumModel(n=300, n_infected=3, max_days=0)
    assert m.running is False and tom_tat_kpi(m.datacollector.get_model_vars_dataframe())["tong_ca_nhiem"] == 0
    assert DichCumModel(n=2, n_infected=5, rng=0).n_infected == 2
    print("kiem_tra: OK")


if __name__ == "__main__":
    kiem_tra()
    pd.set_option("display.width", 160)
    print("\n=== Hiệu chỉnh p (K0, n=300, 20 lần) ===")
    print(hieu_chinh_p())
    for ten, p in P_TRANG_THAI.items():
        print(f"\n=== {ten} (p = {p}) ===")
        print(so_sanh_kich_ban(so_lan=20, p=p))
