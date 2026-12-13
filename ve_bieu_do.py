import matplotlib.pyplot as plt
import numpy as np

# Cấu hình font chữ hiển thị tiếng Việt
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

# Dữ liệu kết quả mô phỏng trung bình 20 lần chạy (batch_run) cho 11 phương án
labels = [
    "K0 (Không can thiệp)",
    "K1 (V=30%)",
    "K1 (V=60%)",
    "K2 (M=50%)",
    "K2 (M=80%)",
    "K3 (T=5)",
    "K3 (T=10)",
    "K3 (T=15)",
    "K4 (V=30%, M=50%, T=5)",
    "K4 (V=30%, M=50%, T=10)",
    "K4 (V=30%, M=50%, T=15)"
]

s1_peak = [4.8, 4.0, 3.6, 4.8, 4.7, 4.7, 4.8, 4.8, 4.0, 4.0, 4.0]
s2_peak = [8.1, 5.8, 3.6, 8.1, 8.2, 6.4, 7.8, 8.1, 5.7, 5.7, 5.7]
s3_peak = [16.4, 7.7, 5.0, 15.4, 15.0, 8.4, 12.6, 15.4, 6.4, 8.0, 8.0]
s3_total = [115.4, 38.6, 18.5, 106.8, 99.4, 18.4, 44.9, 90.0, 17.1, 41.4, 46.2]

# HÌNH 4.2.1: So sánh đỉnh dịch trung bình qua ba trạng thái tự nhiên (S1-S3)
x = np.arange(len(labels))
width = 0.26

fig, ax = plt.subplots(figsize=(11, 5.2), dpi=300)
rects1 = ax.bar(x - width, s1_peak, width, label='S1 - Cúm mùa (p = 0,10)', color='#4E79A7')
rects2 = ax.bar(x, s2_peak, width, label='S2 - Trung gian (p = 0,14)', color='#F28E2B')
rects3 = ax.bar(x + width, s3_peak, width, label='S3 - Chủng mới (p = 0,20)', color='#E15759')

ax.axhline(10, color='#B00020', linestyle='--', linewidth=1.4, label='Ngưỡng sức chứa phòng y tế (C = 10 ca)')
ax.set_ylabel('Đỉnh dịch trung bình (số ca I)', fontsize=10, fontweight='bold')
ax.set_title('So sánh đỉnh dịch trung bình của 11 phương án qua ba trạng thái tự nhiên (S1–S3)', fontsize=11.5, fontweight='bold', pad=12)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=32, ha='right', fontsize=8.5)
ax.set_ylim(0, 19)
ax.grid(axis='y', linestyle=':', alpha=0.6)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.legend(frameon=True, facecolor='white', fontsize=8.5, loc='upper right')

for rect in rects3:
    h = rect.get_height()
    ax.annotate(f'{h:.1f}'.replace('.', ','),
                xy=(rect.get_x() + rect.get_width() / 2, h),
                xytext=(0, 3), textcoords="offset points",
                ha='center', va='bottom', fontsize=7.5, fontweight='bold', color='#8B0000')

plt.tight_layout()
plt.savefig("hinh_4_2_1_dinh_dich.png", dpi=300)
plt.close()

# HÌNH 4.2.2: So sánh tổng số ca nhiễm trung bình ở trạng thái S3
data_s3 = list(zip(labels, s3_total))
data_s3_sorted = sorted(data_s3, key=lambda item: item[1], reverse=True)
labels_sorted = [item[0] for item in data_s3_sorted]
vals_sorted = [item[1] for item in data_s3_sorted]
colors_s3 = ['#E15759' if v > 50 else ('#F28E2B' if v > 25 else '#59A14F') for v in vals_sorted]

fig, ax = plt.subplots(figsize=(10, 5.0), dpi=300)
bars = ax.barh(labels_sorted, vals_sorted, color=colors_s3, height=0.62)
ax.set_xlabel('Tổng số ca nhiễm tích lũy trung bình ở trạng thái S3 (ca)', fontsize=10, fontweight='bold')
ax.set_title('So sánh tổng số ca nhiễm trung bình của 11 phương án ở trạng thái S3 (p = 0,20)', fontsize=11.5, fontweight='bold', pad=12)
ax.set_xlim(0, 130)
ax.grid(axis='x', linestyle=':', alpha=0.6)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.tick_params(axis='y', labelsize=9)

for bar in bars:
    w = bar.get_width()
    ax.annotate(f'{w:.1f} ca'.replace('.', ','),
                xy=(w, bar.get_y() + bar.get_height() / 2),
                xytext=(5, 0), textcoords="offset points",
                ha='left', va='center', fontsize=8.5, fontweight='bold', color='#333333')

plt.tight_layout()
plt.savefig("hinh_4_2_2_tong_ca.png", dpi=300)
plt.close()

# HÌNH 4.3.1: Xếp hạng hệ số gần đúng lý tưởng TOPSIS (C*) tại trạng thái S3
topsis_labels = [
    "a10: K4 (V=30%, M=50%, T=10)",
    "a6: K3 (T=5)",
    "a11: K4 (V=30%, M=50%, T=15)",
    "a2: K1 (V=30%)",
    "a9: K4 (V=30%, M=50%, T=5)",
    "a3: K1 (V=60%) [Hạng 1]"
]
topsis_scores = [0.473, 0.493, 0.498, 0.585, 0.591, 0.687]
topsis_colors = ['#8CD17D' if s < 0.6 else '#2B5C8F' for s in topsis_scores]

fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=300)
bars_t = ax.barh(topsis_labels, topsis_scores, color=topsis_colors, height=0.55)
ax.set_xlabel('Hệ số gần đúng lý tưởng TOPSIS (C*)', fontsize=10, fontweight='bold')
ax.set_title('Xếp hạng hệ số gần đúng lý tưởng TOPSIS của 6 phương án khả thi ở trạng thái s3', fontsize=11.5, fontweight='bold', pad=12)
ax.set_xlim(0, 0.8)
ax.grid(axis='x', linestyle=':', alpha=0.6)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.tick_params(axis='y', labelsize=9.5)

for bar in bars_t:
    w = bar.get_width()
    ax.annotate(f'{w:.3f}'.replace('.', ','),
                xy=(w, bar.get_y() + bar.get_height() / 2),
                xytext=(6, 0), textcoords="offset points",
                ha='left', va='center', fontsize=9, fontweight='bold', color='#1F4E78')

plt.tight_layout()
plt.savefig("hinh_4_3_1_topsis.png", dpi=300)
plt.close()

print("Đã xuất 3 biểu đồ thành công!")
