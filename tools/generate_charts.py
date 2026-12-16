# -*- coding: utf-8 -*-
"""สร้างกราฟคะแนนรายส่วนและเส้นทางไต่คะแนน (อัปเดตหลังงาน P0)"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

BASE = Path(r"C:\Users\PC\Desktop\testv2")
OUT_DIR = BASE / "docs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

thai = FontProperties(fname=r"C:\Windows\Fonts\tahoma.ttf")
thai_bold = FontProperties(fname=r"C:\Windows\Fonts\tahomabd.ttf")

# --- Chart 1: คะแนนรายส่วน ---
labels = [
    "S1 ผังงาน", "S2 ฐานข้อมูล", "S3 หน้าจอ", "S4 ออกแบบ API",
    "S5 พัฒนาโปรแกรม", "S6 Back-end", "S7 ทดสอบ",
    "S8 โจทย์พิเศษ", "S9 นำเสนอ",
]
earned = [5, 5, 5, 5, 16.5, 8, 0, 0, 0]
full = [5, 5, 5, 5, 30, 10, 10, 20, 10]
missing = [f - e for f, e in zip(full, earned)]

fig, ax = plt.subplots(figsize=(9.2, 4.8), dpi=200)
y = list(range(len(labels)))[::-1]
ax.barh(y, earned, color="#1F3864", height=0.62, label="ได้แล้ว")
ax.barh(y, missing, left=earned, color="#D9D9D9", height=0.62, label="ยังขาด")
for yi, e, f in zip(y, earned, full):
    ax.text(f + 0.5, yi, f"{e:g}/{f}", va="center", fontsize=9,
            color="#1F3864", fontproperties=thai_bold)
ax.set_yticks(y)
ax.set_yticklabels(labels, fontproperties=thai, fontsize=10)
ax.set_xlim(0, max(full) + 4)
ax.set_xlabel("คะแนน", fontproperties=thai, fontsize=10)
ax.set_title("คะแนนปัจจุบันรายส่วน (รวม 44.5/100)", fontproperties=thai_bold,
             fontsize=13, color="#1F3864", pad=12)
ax.legend(prop=thai, loc="lower right", frameon=False)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="x", color="#E7E6E6", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT_DIR / "chart_sections.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# --- Chart 2: milestones ---
ms_labels = [
    "ปัจจุบัน\n(หลัง P0)", "Backend\nหลักครบ", "เทสต์\n7.1–7.6",
    "Frontend +\nresponsive", "พรีเซนต์\nS9", "โจทย์พิเศษ\nS8",
]
ms_scores = [44.5, 59.5, 65.5, 67.5, 75.5, 89.5]

fig, ax = plt.subplots(figsize=(9.6, 4.6), dpi=200)
ax.plot(range(len(ms_scores)), ms_scores, color="#C55A11", linewidth=2.8,
        marker="o", markersize=9, markerfacecolor="white", markeredgewidth=2.6,
        zorder=3)
for i, v in enumerate(ms_scores):
    ax.annotate(f"{v:g}", (i, v), textcoords="offset points", xytext=(0, 14),
                ha="center", fontsize=11, color="#C55A11",
                fontproperties=thai_bold, zorder=4)
ax.axhline(80, color="#2E7D32", linewidth=1.2, linestyle="--", alpha=0.8, zorder=1)
ax.text(len(ms_scores) - 0.55, 81, "เกณฑ์เหรียญทอง 80", fontsize=9,
        color="#2E7D32", fontproperties=thai, ha="right")
ax.set_xticks(range(len(ms_labels)))
ax.set_xticklabels(ms_labels, fontproperties=thai, fontsize=9.5)
ax.set_ylim(0, 100)
ax.set_ylabel("คะแนนสะสม", fontproperties=thai, fontsize=10)
ax.set_title("เส้นทางไต่คะแนนตามแผน (44.5 → 89.5/100)", fontproperties=thai_bold,
             fontsize=13.5, color="#1F3864", pad=14)
ax.grid(axis="y", color="#E7E6E6", linewidth=0.8)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()
fig.savefig(OUT_DIR / "chart_milestones.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

print("saved", OUT_DIR / "chart_sections.png")
print("saved", OUT_DIR / "chart_milestones.png")
