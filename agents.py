from enum import Enum

from mesa import Agent
from mesa.discrete_space import CellAgent

SO_NGAY_U_BENH = 2  # Viện Pasteur TP.HCM, mục 4: ủ bệnh trung bình 2 ngày
SO_NGAY_LAY_MIN = 3  # Pasteur mục 4: lây 3–5 ngày sau khi có triệu chứng
SO_NGAY_LAY_MAX = 5  # Pasteur mục 4
MIEN_DICH_SAU_KHOI = 0.9999  # Giả định của nhóm; Pasteur mục 6: miễn dịch thường không bền
HIEU_QUA_KHAU_TRANG = 0.05  # Cochrane 2023: RR 0,95 → hiệu quả = 1 − RR
HIEU_QUA_VACCINE = (0.7, 0.9)  # Pasteur mục 7.1.2: tỷ lệ bảo vệ 70–90%
DI_CHUYEN = 1.0  # Giả định: mỗi ngày ai trên lưới cũng sang ô kề


class State(Enum):
    SUSCEPTIBLE = "S"
    EXPOSED = "E"  # ủ bệnh: đã nhiễm nhưng chưa lây (Hethcote 2000, tr. 601)
    INFECTED = "I"  # có triệu chứng
    RECOVERED = "R"  # đã khỏi


DANG_LAY = (State.INFECTED,)


class SinhVien(CellAgent):
    def __init__(self, model, cell, state=State.SUSCEPTIBLE):
        super().__init__(model)
        self.cell = cell
        self.state = state
        self.next_state = state
        self.so_ngay_o_trang_thai = 0
        self.so_ngay_benh = self.random.randint(SO_NGAY_LAY_MIN, SO_NGAY_LAY_MAX)
        self.vaccinated = self.random.random() < model.vaccine_rate
        self.wears_mask = self.random.random() < model.mask_rate

    def xac_suat_bi_lay(self):
        p = self.model.p
        if self.wears_mask:
            p *= 1 - HIEU_QUA_KHAU_TRANG
        if self.vaccinated:
            p *= 1 - self.model.hieu_qua_vaccine
        if self.state == State.RECOVERED:
            p *= 1 - MIEN_DICH_SAU_KHOI
        return p

    def thu_bi_lay(self):
        if self.cell is None:
            return
        nguoi_xung_quanh = list(self.cell.agents) + list(self.cell.neighborhood.agents)
        k = sum(1 for nguoi in nguoi_xung_quanh if nguoi.state in DANG_LAY)
        p = self.xac_suat_bi_lay()
        for _ in range(k):
            if self.random.random() < p:
                self.next_state = State.EXPOSED
                return

    def di_chuyen(self):
        if self.cell is not None and self.random.random() < DI_CHUYEN:
            self.cell = self.cell.neighborhood.select_random_cell()

    def step(self):
        self.so_ngay_o_trang_thai += 1
        if self.state in (State.SUSCEPTIBLE, State.RECOVERED):
            self.thu_bi_lay()
        elif self.state == State.EXPOSED and self.so_ngay_o_trang_thai >= SO_NGAY_U_BENH:
            self.next_state = State.INFECTED
        elif self.state == State.INFECTED and self.so_ngay_o_trang_thai >= self.so_ngay_benh:
            self.next_state = State.RECOVERED

    def advance(self):
        if self.next_state != self.state:
            if self.next_state == State.EXPOSED:
                self.model.so_lan_bi_lay += 1
            self.state = self.next_state
            self.so_ngay_o_trang_thai = 0
        self.di_chuyen()


class BanQuanLy(Agent):
    """Reactive có mục tiêu: đếm ca I, bật/tắt học online để giữ số ca dưới ngưỡng."""

    def step(self):
        if self.model.threshold <= 0:
            return
        so_ca = self.model.dem(State.INFECTED)
        if so_ca > self.model.threshold:
            self.model.chuyen_online(True)
        elif so_ca < self.model.threshold / 2:
            self.model.chuyen_online(False)
