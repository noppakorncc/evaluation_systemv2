# -*- coding: utf-8 -*-
"""Generate 5 UI wireframe templates: .drawio + .png (offline, no external assets)."""
from pathlib import Path

from diagramlib import Diagram

OUT = Path(__file__).resolve().parent.parent / "docs" / "design"
OUT.mkdir(parents=True, exist_ok=True)

PRIMARY = "#2f6fed"
DARK = "#1f2d3d"
BG = "#f5f7fa"
BORDER = "#dfe3e8"
MUTED = "#6b7a90"
TEXT = "#1a1a1a"
WHITE = "#ffffff"
GREEN = "#1f9d61"
GREEN_BG = "#e6f4ec"
AMBER = "#b7791f"
AMBER_BG = "#fdf3e1"
RED = "#c0392b"
RED_BG = "#fdecea"


def L(d, id, x, y, w, h, text, fs=10.0, bold=False, color=TEXT, align="left"):
    d.node(id, x, y, w, h, text, "label", fs=fs, bold=bold, color=color, align=align)


def C(d, id, x, y, w, h, fill=WHITE, stroke=BORDER):
    d.node(id, x, y, w, h, "", "card", fill=fill, stroke=stroke)


def R(d, id, x, y, w, h, fill=WHITE, stroke=BORDER):
    d.node(id, x, y, w, h, "", "rect", fill=fill, stroke=stroke)


def field(d, id, x, y, w, h, value, fs=9.5, color=MUTED, fill="#fbfcfe"):
    R(d, id + "_box", x, y, w, h, fill=fill, stroke="#d5dbe4")
    L(d, id + "_txt", x + 12, y, w - 24, h, value, fs=fs, color=color)


def button(d, id, x, y, w, h, text, primary=True, fs=10.5):
    fill = PRIMARY if primary else WHITE
    stroke = PRIMARY if primary else "#c6d0dc"
    R(d, id + "_bg", x, y, w, h, fill=fill, stroke=stroke)
    L(d, id + "_txt", x, y, w, h, text, fs=fs, bold=True,
      color=WHITE if primary else "#33465c", align="center")


def chip(d, id, x, y, w, h, text, fg, bg):
    R(d, id + "_bg", x, y, w, h, fill=bg, stroke=bg)
    L(d, id + "_txt", x, y, w, h, text, fs=8.5, bold=True, color=fg, align="center")


def progress(d, id, x, y, w, h, ratio, color=PRIMARY, bg="#e9edf2"):
    R(d, id + "_bg", x, y, w, h, fill=bg, stroke=bg)
    R(d, id + "_fill", x, y, max(2, w * ratio), h, fill=color, stroke=color)


def table(d, id, x, y, w, cols, widths, rows, row_h=40, header_h=34):
    h = header_h + row_h * len(rows)
    R(d, id + "_bg", x, y, w, h, fill=WHITE, stroke=BORDER)
    R(d, id + "_hdr", x, y, w, header_h, fill="#eef2f7", stroke=BORDER)
    cx = x
    for i, c in enumerate(cols):
        L(d, f"{id}_h{i}", cx + 12, y, widths[i] - 16, header_h, c, fs=8.8, bold=True,
          color="#42546b")
        cx += widths[i]
    for r, row in enumerate(rows):
        yy = y + header_h + r * row_h
        if r:
            R(d, f"{id}_line{r}", x, yy, w, 1, fill="#e9edf2", stroke="#e9edf2")
        cx = x
        for i, cell in enumerate(row):
            if isinstance(cell, tuple):
                text, fg, bg = cell
                cw = min(84, widths[i] - 20)
                chip(d, f"{id}_c{r}{i}", cx + 10, yy + (row_h - 22) / 2, cw, 22,
                     text, fg, bg)
            else:
                L(d, f"{id}_c{r}{i}", cx + 12, yy, widths[i] - 16, row_h, cell, fs=8.8)
            cx += widths[i]


def frame(name, title, active):
    d = Diagram(name, 1200, 820, page=(1200, 820))
    R(d, "bg", 0, 0, 1200, 820, fill=BG, stroke=BG)
    R(d, "sidebar", 0, 0, 232, 820, fill=DARK, stroke=DARK)
    L(d, "logo", 20, 24, 192, 30, "EvalSystem", fs=15, bold=True, color=WHITE)
    L(d, "role", 20, 56, 192, 22, "ระบบประเมินบุคลากร", fs=8.5, color="#9fb3c8")
    items = [
        ("ภาพรวม", "dash"),
        ("รอบประเมิน", "round"),
        ("หัวข้อ / ตัวชี้วัด", "topic"),
        ("ผู้ใช้งาน", "user"),
        ("การมอบหมาย", "assign"),
        ("รายงาน", "report"),
    ]
    y = 112
    for i, (label, key) in enumerate(items):
        if key == active:
            R(d, f"menu_act{i}", 12, y - 8, 208, 36, fill="#32455c", stroke="#32455c")
        L(d, f"menu{i}", 28, y - 8, 180, 24, label, fs=10,
          color=WHITE if key == active else "#c3cfdd")
        y += 44
    R(d, "topbar", 232, 0, 968, 64, fill=WHITE, stroke="#e5e9ef")
    L(d, "page_title", 264, 18, 560, 30, title, fs=16, bold=True)
    L(d, "user", 820, 20, 238, 24, "ผู้ดูแลระบบ · ฝ่ายบุคลากร", fs=9.5,
      color="#5b6b7f", align="right")
    R(d, "avatar", 1078, 16, 32, 32, fill="#dae8fc", stroke="#b9d3f2")
    L(d, "avatar_t", 1078, 16, 32, 32, "A", fs=11, bold=True, color=PRIMARY, align="center")
    return d


def save(d, name):
    d.render_png(OUT / f"ui-{name}.png")
    d.render_drawio(OUT / f"ui-{name}.drawio")
    print("wrote ui-" + name)


# ------------------------------------------------------------------ Login
d = Diagram("UI Login", 1200, 820, page=(1200, 820))
R(d, "bg", 0, 0, 1200, 820, fill="#eef2f7", stroke="#eef2f7")
R(d, "brand", 0, 0, 520, 820, fill="#1f3a5f", stroke="#1f3a5f")
L(d, "logo", 60, 56, 300, 34, "EvalSystem", fs=20, bold=True, color=WHITE)
L(d, "tagline", 60, 96, 380, 22, "ระบบประเมินบุคลากรออนไลน์", fs=10, color="#9fb8d4")
L(d, "head", 60, 220, 400, 100, "ประเมินผลงาน\nอย่างเป็นระบบ โปร่งใส", fs=25, bold=True,
  color=WHITE)
L(d, "sub", 60, 330, 380, 44, "รองรับ 3 บทบาท: บุคลากร ผู้รับการประเมิน\nและกรรมการผู้ประเมิน",
  fs=11, color="#c9d8e8")
for i, t in enumerate(["สร้างรอบประเมินและกำหนดน้ำหนักได้เอง",
                       "แนบหลักฐานและให้คะแนนออนไลน์",
                       "สรุปผลและ Export รายงาน PDF"]):
    R(d, f"dot{i}", 62, 402 + i * 34, 10, 10, fill="#5b9bd5", stroke="#5b9bd5")
    L(d, f"bullet{i}", 84, 392 + i * 34, 380, 30, t, fs=10.5, color="#dbe7f3")
L(d, "copyright", 60, 748, 380, 24, "© 2569 · เวอร์ชัน 2.0", fs=9, color="#8fa9c4")

C(d, "card", 640, 148, 440, 470)
L(d, "card_title", 680, 182, 360, 32, "เข้าสู่ระบบ", fs=20, bold=True)
L(d, "card_sub", 680, 220, 360, 24, "กรอกอีเมลและรหัสผ่านเพื่อเข้าใช้งาน", fs=9.5,
  color=MUTED)
L(d, "email_label", 680, 268, 340, 20, "อีเมล", fs=9.5, bold=True, color="#42546b")
field(d, "email", 680, 292, 360, 44, "name@example.com", fs=9.5)
L(d, "pass_label", 680, 352, 340, 20, "รหัสผ่าน", fs=9.5, bold=True, color="#42546b")
field(d, "pass", 680, 376, 360, 44, "••••••••", fs=11)
R(d, "err", 680, 436, 360, 38, fill=RED_BG, stroke="#f2c4be")
L(d, "err_t", 692, 436, 336, 38, "อีเมลหรือรหัสผ่านไม่ถูกต้อง (เหลือ 4/5 ครั้ง)",
  fs=9, color=RED)
button(d, "login", 680, 490, 360, 46, "เข้าสู่ระบบ", fs=11)
L(d, "forgot", 680, 548, 360, 22, "ลืมรหัสผ่าน?", fs=9, color=PRIMARY, align="right")
L(d, "signup", 680, 596, 360, 22, "ยังไม่มีบัญชี? ติดต่อฝ่ายบุคลากรเพื่อเปิดใช้งาน",
  fs=8.5, color=MUTED, align="center")
L(d, "help", 640, 650, 440, 22, "หากไม่สามารถเข้าใช้งานได้ กรุณาติดต่อฝ่ายบุคลากร",
  fs=9, color=MUTED, align="center")
save(d, "login")

# ------------------------------------------------------------------ Dashboard
d = frame("UI Dashboard", "ภาพรวมระบบ", "dash")
kpis = [
    ("รอบประเมินที่เปิด", "3", "จากทั้งหมด 5 รอบ", PRIMARY),
    ("ผู้รับการประเมิน", "48", "+6 คนในรอบนี้", "#2f9d8f"),
    ("กรรมการผู้ประเมิน", "12", "ครบทุกคน", "#7a6ff0"),
    ("รอตรวจ / รอส่ง", "7", "ต้องติดตาม", AMBER),
]
for i, (title, value, sub, accent) in enumerate(kpis):
    x = 264 + i * 235
    C(d, f"kpi{i}", x, 88, 218, 104)
    R(d, f"kpi{i}_bar", x, 88, 5, 104, fill=accent, stroke=accent)
    L(d, f"kpi{i}_t", x + 20, 100, 180, 22, title, fs=9.5, color=MUTED)
    L(d, f"kpi{i}_v", x + 20, 122, 120, 44, value, fs=24, bold=True, color=TEXT)
    L(d, f"kpi{i}_s", x + 20, 162, 180, 20, sub, fs=8.5, color="#7b8aa0")

C(d, "chart", 264, 212, 560, 310)
L(d, "chart_t", 288, 228, 300, 26, "คะแนนเฉลี่ยรายรอบ", fs=12, bold=True)
L(d, "chart_s", 288, 254, 300, 20, "คะแนนรวมถ่วงน้ำหนัก (เต็ม 100)", fs=8.5, color=MUTED)
L(d, "leg", 700, 230, 100, 20, "ปี 2569", fs=8.5, color=MUTED, align="right")
for gy in (300, 360, 420):
    R(d, f"grid{gy}", 330, gy, 460, 1, fill="#eef2f7", stroke="#eef2f7")
vals = [42, 55, 61, 58, 72, 78]
for i, v in enumerate(vals):
    x = 344 + i * 74
    hh = v * 2.05
    R(d, f"bar{i}", x, 470 - hh, 42, hh, fill=PRIMARY if i < 5 else "#1f4fb8",
      stroke=PRIMARY if i < 5 else "#1f4fb8")
    L(d, f"barv{i}", x, 470 - hh - 20, 42, 18, str(v), fs=8, color="#42546b", align="center")
    L(d, f"barl{i}", x, 478, 42, 18, ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย."][i],
      fs=8, color=MUTED, align="center")
R(d, "axis", 330, 470, 460, 1, fill="#c9d2de", stroke="#c9d2de")

C(d, "status", 848, 212, 338, 310)
L(d, "status_t", 872, 228, 280, 26, "สัดส่วนสถานะการประเมิน", fs=12, bold=True)
legend = [("เสร็จสิ้น", "18", GREEN), ("กำลังประเมิน", "12", PRIMARY),
          ("ยังไม่เริ่ม", "8", "#9aa8ba"), ("รอตรวจ", "7", AMBER)]
for i, (name, count, color) in enumerate(legend):
    y = 272 + i * 34
    R(d, f"lg{i}_d", 872, y + 6, 10, 10, fill=color, stroke=color)
    L(d, f"lg{i}_n", 892, y, 160, 22, name, fs=9.5)
    L(d, f"lg{i}_c", 1080, y, 70, 22, count + " ราย", fs=9.5, bold=True, align="right")
R(d, "stack", 872, 428, 290, 16, fill="#e9edf2", stroke="#e9edf2")
seg = [118, 79, 52, 41]
colors = [GREEN, PRIMARY, "#c3ced9", AMBER]
sx = 872
for i, wdt in enumerate(seg):
    R(d, f"seg{i}", sx, 428, wdt, 16, fill=colors[i], stroke=colors[i])
    sx += wdt
L(d, "stack_note", 872, 456, 290, 20, "รวม 45 รายการในรอบปัจจุบัน", fs=8.5, color=MUTED)
R(d, "alert", 872, 486, 290, 20, fill="#f7f9fc", stroke="#f7f9fc")
L(d, "alert_t", 878, 486, 280, 20, "7 รายการยังไม่ส่งผล — ควรติดตาม", fs=8.5, color=AMBER)

C(d, "recent", 264, 546, 922, 246)
L(d, "recent_t", 288, 562, 320, 26, "รอบประเมินล่าสุด", fs=12, bold=True)
L(d, "recent_link", 1090, 566, 72, 20, "ดูทั้งหมด", fs=8.5, color=PRIMARY, align="right")
table(d, "tbl", 288, 600, 874,
      ["ชื่อรอบประเมิน", "ช่วงเวลา", "ผู้รับการประเมิน", "สถานะ", "ความคืบหน้า"],
      [270, 200, 140, 130, 134],
      [["รอบประเมินประจำปี 2569", "1 ธ.ค. – 31 ธ.ค. 2569", "48 คน",
        ("กำลังประเมิน", AMBER, AMBER_BG), "62%"],
       ["รอบประเมินทดลองระบบ", "1 พ.ย. – 15 พ.ย. 2569", "12 คน",
        ("เสร็จสิ้น", GREEN, GREEN_BG), "100%"],
       ["รอบประเมินภาคเรียนที่ 2", "1 ม.ค. – 28 ก.พ. 2570", "48 คน",
        ("ยังไม่เริ่ม", "#5b6b7f", "#eef2f7"), "0%"]],
      row_h=38)
save(d, "dashboard")

# ------------------------------------------------------------------ HR
d = frame("UI บุคลากร", "จัดการรอบประเมิน", "round")
tabs = [("รอบประเมิน", True), ("หัวข้อ / ตัวชี้วัด", False),
        ("การมอบหมาย", False), ("ติดตามสถานะ", False)]
tx = 264
for i, (label, on) in enumerate(tabs):
    L(d, f"tab{i}", tx, 78, 150, 26, label, fs=10,
      bold=on, color=PRIMARY if on else "#6b7a90")
    if on:
        R(d, "tab_line", tx, 104, 78, 3, fill=PRIMARY, stroke=PRIMARY)
    tx += 125

C(d, "form", 264, 126, 390, 520)
L(d, "form_t", 288, 144, 330, 26, "สร้างรอบประเมินใหม่", fs=12.5, bold=True)
L(d, "f1", 288, 186, 320, 20, "ชื่อรอบประเมิน *", fs=9, bold=True, color="#42546b")
field(d, "f1i", 288, 208, 342, 38, "เช่น รอบประเมินประจำปี 2569")
L(d, "f2", 288, 260, 150, 20, "วันที่เริ่ม *", fs=9, bold=True, color="#42546b")
L(d, "f3", 470, 260, 150, 20, "วันที่สิ้นสุด *", fs=9, bold=True, color="#42546b")
field(d, "f2i", 288, 282, 160, 38, "01/12/2569")
field(d, "f3i", 470, 282, 160, 38, "31/12/2569")
L(d, "f4", 288, 336, 320, 20, "สถานะการใช้งาน", fs=9, bold=True, color="#42546b")
R(d, "toggle", 288, 362, 44, 24, fill=PRIMARY, stroke=PRIMARY)
R(d, "toggle_knob", 314, 365, 18, 18, fill=WHITE, stroke=WHITE)
L(d, "toggle_t", 342, 360, 200, 26, "เปิดใช้งานทันที", fs=9.5)
L(d, "f5", 288, 402, 320, 20, "คำอธิบาย / หมายเหตุ", fs=9, bold=True, color="#42546b")
field(d, "f5i", 288, 424, 342, 86,
      "ระบุวัตถุประสงค์ของรอบประเมิน\nและผู้ที่เกี่ยวข้อง...", fs=9)
button(d, "save", 288, 536, 150, 40, "บันทึกข้อมูล")
button(d, "cancel", 450, 536, 120, 40, "ยกเลิก", primary=False)
L(d, "hint", 288, 592, 342, 40,
  "หลังสร้างรอบแล้ว ไปที่แท็บ “หัวข้อ / ตัวชี้วัด”\nเพื่อกำหนดหัวข้อและน้ำหนักคะแนน",
  fs=8.5, color=MUTED)

C(d, "list", 678, 126, 508, 520)
L(d, "list_t", 702, 144, 220, 26, "รอบประเมินทั้งหมด", fs=12.5, bold=True)
field(d, "search", 916, 142, 246, 32, "ค้นหารอบประเมิน...", fs=8.5)
table(d, "rtbl", 702, 192, 460, ["ชื่อรอบ", "ช่วงเวลา", "สถานะ", ""],
      [190, 110, 82, 78],
      [["ประจำปี 2569", "ธ.ค. 69", ("เปิด", GREEN, GREEN_BG), "แก้ไข"],
       ["ทดลองระบบ", "พ.ย. 69", ("ปิด", "#5b6b7f", "#eef2f7"), "แก้ไข"],
       ["ภาคเรียนที่ 2", "ม.ค. 70", ("ปิด", "#5b6b7f", "#eef2f7"), "แก้ไข"],
       ["ภาคเรียนที่ 1", "มิ.ย. 69", ("ปิด", "#5b6b7f", "#eef2f7"), "แก้ไข"]],
      row_h=52)
L(d, "page", 702, 584, 250, 22, "แสดง 1–4 จาก 4 รายการ", fs=8.5, color=MUTED)
R(d, "pg1", 1040, 580, 30, 28, fill=PRIMARY, stroke=PRIMARY)
L(d, "pg1t", 1040, 580, 30, 28, "1", fs=9, color=WHITE, align="center")
R(d, "pg2", 1078, 580, 30, 28, fill=WHITE, stroke="#d5dbe4")
L(d, "pg2t", 1078, 580, 30, 28, "2", fs=9, color=MUTED, align="center")
R(d, "pg3", 1116, 580, 30, 28, fill=WHITE, stroke="#d5dbe4")
L(d, "pg3t", 1116, 580, 30, 28, "3", fs=9, color=MUTED, align="center")

C(d, "weight", 264, 670, 922, 96)
L(d, "weight_t", 288, 684, 400, 24, "ความครบถ้วนของน้ำหนักตัวชี้วัด", fs=11, bold=True)
progress(d, "wp", 288, 716, 600, 18, 1.0, color=GREEN)
L(d, "weight_v", 900, 708, 262, 28, "100%  (ผ่านเกณฑ์)", fs=11, bold=True,
  color=GREEN, align="right")
L(d, "weight_s", 288, 740, 600, 18, "น้ำหนักรวมของทุกตัวชี้วัดต้องเท่ากับ 100% ก่อนเปิดรอบ",
  fs=8.5, color=MUTED)
save(d, "hr")

# ------------------------------------------------------------------ Assessee
d = frame("UI ผู้รับการประเมิน", "แบบประเมินของฉัน", "dash")
C(d, "side", 264, 88, 310, 700)
L(d, "side_t", 288, 104, 260, 26, "รายการที่ต้องประเมิน", fs=12.5, bold=True)
items = [
    ("รอบประจำปี 2569", "ส่งภายใน 30 ธ.ค. 2569", "ฉบับร่าง", AMBER, AMBER_BG, 0.6),
    ("รอบทดลองระบบ", "ส่งภายใน 15 พ.ย. 2569", "ส่งแล้ว", GREEN, GREEN_BG, 1.0),
    ("รอบภาคเรียนที่ 2", "ยังไม่เปิดให้ประเมิน", "รอเปิด", "#5b6b7f", "#eef2f7", 0.0),
]
for i, (name, due, status, fg, bg, ratio) in enumerate(items):
    y = 142 + i * 122
    C(d, f"item{i}", 280, y, 278, 106,
      stroke=PRIMARY if i == 0 else BORDER)
    if i == 0:
        R(d, "item_acc", 280, y, 4, 106, fill=PRIMARY, stroke=PRIMARY)
    L(d, f"item{i}_n", 300, y + 14, 240, 22, name, fs=10, bold=True)
    L(d, f"item{i}_d", 300, y + 38, 240, 18, due, fs=8, color=MUTED)
    chip(d, f"item{i}_s", 300, y + 62, 72, 20, status, fg, bg)
    progress(d, f"item{i}_p", 300, y + 90, 238, 6, ratio,
             color=GREEN if ratio == 1 else PRIMARY)
    L(d, f"item{i}_pct", 380, y + 64, 158, 18, f"ความคืบหน้า {int(ratio * 100)}%",
      fs=8, color=MUTED, align="right")

C(d, "main", 594, 88, 592, 700)
L(d, "m_t", 618, 104, 380, 28, "รอบประเมินประจำปี 2569", fs=14, bold=True)
L(d, "m_s", 618, 132, 380, 20, "แบบประเมินตนเอง · ฝ่ายเทคโนโลยีสารสนเทศ", fs=9, color=MUTED)
chip(d, "m_chip", 1084, 106, 78, 24, "ฉบับร่าง", AMBER, AMBER_BG)
L(d, "m_prog", 618, 160, 400, 20, "ให้คะแนนตนเองแล้ว 6 จาก 10 ตัวชี้วัด", fs=9, color="#42546b")
progress(d, "m_progbar", 618, 184, 540, 8, 0.6)
R(d, "m_div", 618, 208, 540, 1, fill="#e9edf2", stroke="#e9edf2")

rows = [
    ("1. ความรู้ความสามารถในงาน", "น้ำหนัก 30%", 1, "แนบแล้ว: portfolio.pdf"),
    ("2. คุณภาพของผลงาน", "น้ำหนัก 25%", 2, "แนบแล้ว: report-q4.pdf"),
    ("3. การทำงานเป็นทีม", "น้ำหนัก 20%", 3, "ยังไม่แนบหลักฐาน"),
]
for i, (name, weight, selected, evidence) in enumerate(rows):
    y = 220 + i * 104
    L(d, f"ind{i}_n", 618, y, 330, 22, name, fs=10, bold=True)
    L(d, f"ind{i}_w", 1010, y, 148, 22, weight, fs=8.5, color=MUTED, align="right")
    L(d, f"ind{i}_l", 618, y + 28, 90, 20, "ให้คะแนน:", fs=8.5, color=MUTED)
    for k in range(4):
        x = 700 + k * 46
        on = k + 1 == selected
        R(d, f"ind{i}_r{k}", x, y + 26, 34, 26,
          fill=PRIMARY if on else WHITE, stroke=PRIMARY if on else "#c6d0dc")
        L(d, f"ind{i}_rt{k}", x, y + 26, 34, 26, str(k + 1), fs=9,
          bold=on, color=WHITE if on else "#42546b", align="center")
    ev_color = GREEN if "แนบแล้ว" in evidence else "#9aa8ba"
    L(d, f"ind{i}_e", 900, y + 28, 258, 22, evidence, fs=8.5, color=ev_color)
    R(d, f"ind{i}_line", 618, y + 82, 540, 1, fill="#eef2f7", stroke="#eef2f7")

R(d, "m_div2", 618, 548, 540, 1, fill="#e9edf2", stroke="#e9edf2")
L(d, "cm_t", 618, 560, 300, 20, "ความคิดเห็นเพิ่มเติม", fs=9, bold=True, color="#42546b")
field(d, "cm", 618, 582, 540, 70, "ระบุผลงานเด่นหรือสิ่งที่ต้องการพัฒนา...", fs=8.5)
button(d, "draft", 618, 672, 160, 42, "บันทึกฉบับร่าง", primary=False)
button(d, "submit", 1000, 672, 158, 42, "ส่งผลการประเมิน")
L(d, "note", 790, 678, 200, 30, "ตรวจสอบครบทุกข้อก่อนส่ง", fs=8, color=MUTED,
  align="center")
save(d, "assessee")

# ------------------------------------------------------------------ Evaluator
d = frame("UI กรรมการผู้ประเมิน", "ประเมินผู้รับการประเมิน", "assign")
C(d, "side", 264, 88, 310, 700)
L(d, "side_t", 288, 104, 260, 26, "ผู้รับการประเมิน (3)", fs=12.5, bold=True)
people = [
    ("นายสมชาย ใจดี", "ฝ่ายไอที · นักวิชาการคอมพิวเตอร์", "กำลังประเมิน", PRIMARY, "#e8effc", True),
    ("นางสาวปิยะพร แสงทอง", "ฝ่ายบุคคล · เจ้าหน้าที่ HR", "ยังไม่เริ่ม", "#5b6b7f", "#eef2f7", False),
    ("นายอนุชา วงศ์ใหญ่", "ฝ่ายการเงิน · นักบัญชี", "เสร็จสิ้น", GREEN, GREEN_BG, False),
]
for i, (name, dept, status, fg, bg, active) in enumerate(people):
    y = 144 + i * 128
    C(d, f"p{i}", 280, y, 278, 112, stroke=PRIMARY if active else BORDER)
    R(d, f"p{i}_av", 296, y + 16, 40, 40, fill="#dae8fc", stroke="#b9d3f2")
    L(d, f"p{i}_avi", 296, y + 16, 40, 40, name[0], fs=12, bold=True, color=PRIMARY,
      align="center")
    L(d, f"p{i}_n", 348, y + 14, 196, 20, name, fs=9.5, bold=True)
    L(d, f"p{i}_d", 348, y + 36, 196, 30, dept, fs=7.5, color=MUTED)
    chip(d, f"p{i}_s", 296, y + 76, 84, 20, status, fg, bg)
    L(d, f"p{i}_pct", 390, y + 76, 150, 20,
      f"ให้คะแนนแล้ว {100 if status == 'เสร็จสิ้น' else (60 if active else 0)}%",
      fs=8, color=MUTED, align="right")

C(d, "main", 594, 88, 592, 700)
L(d, "e_t", 618, 102, 330, 28, "นายสมชาย ใจดี", fs=15, bold=True)
L(d, "e_s", 618, 132, 380, 20, "ฝ่ายเทคโนโลยีสารสนเทศ · นักวิชาการคอมพิวเตอร์",
  fs=8.5, color=MUTED)
chip(d, "e_self", 1010, 102, 152, 24, "ประเมินตนเอง 32/40", PRIMARY, "#e8effc")
R(d, "e_div", 618, 160, 540, 1, fill="#e9edf2", stroke="#e9edf2")
L(d, "e_gt", 618, 170, 300, 20, "ให้คะแนนรายตัวชี้วัด", fs=10, bold=True)
L(d, "e_hw", 1000, 170, 158, 20, "น้ำหนัก / คะแนน (1–4)", fs=7.5, color=MUTED, align="right")

erows = [
    ("1. ความรู้ความสามารถในงาน", "30%", 4),
    ("2. คุณภาพของผลงาน", "25%", 3),
    ("3. การทำงานเป็นทีม", "20%", 4),
]
for i, (name, weight, sel) in enumerate(erows):
    y = 200 + i * 58
    L(d, f"er{i}_n", 618, y, 300, 20, name, fs=9.5, bold=True)
    L(d, f"er{i}_w", 918, y, 70, 20, weight, fs=8.5, color=MUTED, align="right")
    for k in range(4):
        x = 1000 + k * 40
        on = k + 1 == sel
        R(d, f"er{i}_r{k}", x, y - 4, 32, 24,
          fill=PRIMARY if on else WHITE, stroke=PRIMARY if on else "#c6d0dc")
        L(d, f"er{i}_rt{k}", x, y - 4, 32, 24, str(k + 1), fs=8.5, bold=on,
          color=WHITE if on else "#42546b", align="center")
    R(d, f"er{i}_l", 618, y + 46, 540, 1, fill="#eef2f7", stroke="#eef2f7")

R(d, "e_div2", 618, 372, 540, 1, fill="#e9edf2", stroke="#e9edf2")
L(d, "e_ct", 618, 384, 300, 20, "ความคิดเห็นภาพรวม", fs=9, bold=True, color="#42546b")
field(d, "e_c", 618, 406, 540, 78,
      "จุดเด่นของบุคลากรและข้อเสนอแนะเพื่อการพัฒนา...", fs=8.5)
L(d, "e_st", 618, 500, 300, 20, "การลงนามผู้ประเมิน", fs=9, bold=True, color="#42546b")
C(d, "sign", 618, 522, 260, 86)
L(d, "sign_l", 634, 532, 228, 18, "ลงนาม: ______________________", fs=9, color="#42546b")
L(d, "sign_n", 634, 558, 228, 18, "นายวิชัย ตรวจดี", fs=9, bold=True)
L(d, "sign_d", 634, 580, 228, 18, "วันที่ 15/12/2569", fs=8, color=MUTED)
C(d, "date", 896, 522, 262, 86)
L(d, "date_l", 912, 532, 230, 18, "ความเห็นประธานกรรมการ", fs=9, color="#42546b")
L(d, "date_v", 912, 556, 230, 40, "เห็นชอบผลการประเมิน", fs=9, bold=True)

R(d, "total", 618, 624, 540, 52, fill="#f2f6ff", stroke="#d7e2f7")
L(d, "total_t", 634, 624, 260, 52, "คะแนนรวมถ่วงน้ำหนัก", fs=10, bold=True,
  color="#33465c")
L(d, "total_v", 900, 624, 242, 52, "86.50 / 100", fs=19, bold=True, color=PRIMARY,
  align="right")
button(d, "submit", 618, 690, 540, 44, "ยืนยันและส่งผลการประเมิน", fs=11)
L(d, "e_note", 618, 744, 540, 20, "หลังส่งผลแล้วจะไม่สามารถแก้ไขได้ จนกว่าประธานจะส่งคืน",
  fs=8, color=MUTED, align="center")
save(d, "evaluator")
