# -*- coding: utf-8 -*-
"""Generate flow diagrams and ERD: .drawio + .png"""
from pathlib import Path

from diagramlib import Diagram

OUT = Path(__file__).resolve().parent.parent / "docs" / "design"
OUT.mkdir(parents=True, exist_ok=True)


def save(d, name):
    d.render_png(OUT / f"{name}.png")
    d.render_drawio(OUT / f"{name}.drawio")
    print("wrote", name)


# ---------------------------------------------------------------- Login flow
d = Diagram("Login Flow", 1100, 860)
d.node("start", 470, 25, 160, 48, "เริ่มต้น", "start")
d.node("open", 460, 110, 180, 52, "เปิดหน้าเข้าสู่ระบบ")
d.node("input", 460, 200, 180, 52, "กรอกอีเมลและรหัสผ่าน")
d.node("verify", 460, 290, 180, 52, "ตรวจสอบข้อมูลกับฐานข้อมูล")
d.node("dec", 475, 380, 150, 90, "ข้อมูลถูกต้อง?", "decision")
d.node("error", 745, 390, 260, 70, "แจ้งข้อผิดพลาด\nพร้อมจำนวนครั้งที่เหลือ")
d.node("attempt", 745, 510, 260, 70, "ครบ 5 ครั้ง?", "decision")
d.node("lock", 745, 625, 260, 58, "ล็อกบัญชีชั่วคราว 15 นาที")
d.node("jwt", 130, 395, 250, 60, "สร้าง JWT อายุ 24 ชั่วโมง\nและอ่านสิทธิ์ (role)")
d.node("route", 130, 500, 250, 60, "เปิดหน้าจอตามบทบาท\nHR / ผู้รับการประเมิน / กรรมการ")
d.node("end", 185, 605, 140, 48, "จบ", "start")

d.edge("start", "open")
d.edge("open", "input")
d.edge("input", "verify")
d.edge("verify", "dec")
d.edge("dec", "jwt", label="ใช่", from_side="left", to_side="right")
d.edge("dec", "error", label="ไม่", from_side="right", to_side="left")
d.edge("error", "attempt", from_side="bottom", to_side="top")
d.edge("attempt", "lock", label="ใช่", from_side="bottom", to_side="top")
d.edge("attempt", "input", label="ไม่", dashed=True, from_side="left", to_side="right",
       waypoints=[(700, 545), (700, 226)])
d.edge("jwt", "route", from_side="bottom", to_side="top")
d.edge("route", "end", from_side="bottom", to_side="top")
save(d, "flow-login")

# ---------------------------------------------------------------- HR flow
d = Diagram("Flow ฝ่ายบุคลากร", 1100, 980)
d.node("start", 135, 20, 200, 48, "เริ่มต้น", "start")
d.node("login", 135, 100, 200, 52, "เข้าสู่ระบบ\n(HR / Admin)")
d.node("dash", 135, 185, 200, 52, "Dashboard บุคลากร")
d.node("round", 135, 270, 200, 52, "สร้างรอบประเมิน")
d.node("dates", 135, 355, 200, 52, "กำหนดช่วงเวลาเปิด–ปิด")
d.node("open", 135, 440, 200, 52, "เปิดรอบประเมิน")
d.node("topic", 135, 525, 200, 52, "สร้างหัวข้อการประเมิน")
d.node("ind", 135, 610, 200, 60, "เพิ่มตัวชี้วัด\n(น้ำหนัก/สเกล/หลักฐาน)")
d.node("wdec", 150, 705, 170, 80, "น้ำหนักรวม = 100?", "decision")
d.node("assessee", 135, 825, 200, 52, "เพิ่มผู้รับการประเมิน")
d.node("evaluator", 640, 825, 260, 52, "เพิ่มรายชื่อกรรมการ")
d.node("assign", 640, 740, 260, 52, "มอบหมายกรรมการ\n(ประธาน/กรรมการ)")
d.node("openeval", 640, 655, 260, 52, "เปิดให้กรรมการประเมิน")
d.node("track", 640, 570, 260, 52, "ติดตามสถานะการประเมิน")
d.node("report", 640, 485, 260, 52, "ดูรายงานสรุป / รายบุคคล")
d.node("close", 640, 400, 260, 52, "ปิดรอบประเมิน")
d.node("export", 640, 315, 260, 52, "Export รายงาน (PDF)")
d.node("end", 695, 225, 150, 48, "จบ", "start")

d.edge("start", "login")
d.edge("login", "dash")
d.edge("dash", "round")
d.edge("round", "dates")
d.edge("dates", "open")
d.edge("open", "topic")
d.edge("topic", "ind")
d.edge("ind", "wdec")
d.edge("wdec", "assessee", label="ใช่", from_side="bottom", to_side="top")
d.edge("wdec", "ind", label="ไม่", dashed=True, from_side="right", to_side="right",
       waypoints=[(370, 745), (370, 640)])
d.edge("assessee", "evaluator", label="เพิ่มกรรมการ", from_side="right", to_side="left")
d.edge("evaluator", "assign", from_side="top", to_side="bottom")
d.edge("assign", "openeval", from_side="top", to_side="bottom")
d.edge("openeval", "track", from_side="top", to_side="bottom")
d.edge("track", "report", from_side="top", to_side="bottom")
d.edge("report", "close", from_side="top", to_side="bottom")
d.edge("close", "export", from_side="top", to_side="bottom")
d.edge("export", "end", from_side="top", to_side="bottom")
save(d, "flow-hr")

# ---------------------------------------------------------------- Assessee flow
d = Diagram("Flow ผู้รับการประเมิน", 1100, 980)
d.node("start", 490, 20, 120, 48, "เริ่มต้น", "start")
d.node("login", 450, 100, 200, 52, "เข้าสู่ระบบ")
d.node("register", 90, 100, 270, 52, "สมัครสมาชิก / กรอกข้อมูลเบื้องต้น")
d.node("list", 450, 185, 200, 52, "ดูรายการที่ต้องประเมิน")
d.node("open", 450, 270, 200, 52, "เปิดแบบประเมิน")
d.node("view", 450, 355, 200, 60, "ดูตัวชี้วัดและหลักฐาน\nที่ต้องใช้")
d.node("fill", 450, 450, 200, 60, "กรอกข้อมูลและ\nแนบหลักฐาน")
d.node("self", 450, 545, 200, 60, "ให้คะแนนประเมินตนเอง")
d.node("save", 450, 640, 200, 52, "บันทึกฉบับร่าง")
d.node("full", 465, 730, 170, 80, "ครบทุกตัวชี้วัด?", "decision")
d.node("submit", 450, 845, 200, 52, "ยืนยันส่งผลการประเมิน")
d.node("result", 90, 845, 270, 60, "ดูผลและความคิดเห็น\n(หลังส่งผลแล้ว)")
d.node("pdf", 740, 845, 250, 60, "Export รายงานเป็น PDF")
d.node("end", 905, 760, 120, 48, "จบ", "start")

d.edge("start", "login")
d.edge("login", "list")
d.edge("login", "register", label="ยังไม่มีบัญชี", dashed=True, from_side="left", to_side="right")
d.edge("register", "login", dashed=True, from_side="top", to_side="top",
       waypoints=[(225, 70), (550, 70)])
d.edge("list", "open")
d.edge("open", "view")
d.edge("view", "fill")
d.edge("fill", "self")
d.edge("self", "save")
d.edge("save", "full")
d.edge("full", "submit", label="ใช่", from_side="bottom", to_side="top")
d.edge("full", "fill", label="ไม่", dashed=True, from_side="right", to_side="right",
       waypoints=[(730, 770), (730, 480)])
d.edge("submit", "result", from_side="left", to_side="right")
d.edge("submit", "pdf", from_side="right", to_side="left")
d.edge("submit", "end", from_side="right", to_side="bottom",
       waypoints=[(680, 871), (680, 784)])
save(d, "flow-assessee")

# ---------------------------------------------------------------- Evaluator flow
d = Diagram("Flow กรรมการผู้ประเมิน", 1100, 950)
d.node("start", 490, 20, 120, 48, "เริ่มต้น", "start")
d.node("login", 450, 100, 200, 52, "เข้าสู่ระบบ")
d.node("assigned", 450, 185, 200, 52, "ดูงานที่ได้รับมอบหมาย")
d.node("select", 450, 270, 200, 52, "เลือกผู้รับการประเมิน")
d.node("view", 450, 355, 200, 62, "ดูข้อมูล หลักฐาน\nและคะแนนประเมินตนเอง")
d.node("score", 450, 450, 200, 62, "ให้คะแนนรายตัวชี้วัด\nพร้อมความคิดเห็น")
d.node("all", 465, 540, 170, 80, "ครบทุกตัวชี้วัด?", "decision")
d.node("overall", 450, 655, 200, 60, "สรุปความคิดเห็นภาพรวม")
d.node("sign", 450, 750, 200, 60, "ลงนาม (ชื่อ/ลายเซ็น/วันที่)")
d.node("submit", 450, 845, 200, 52, "ยืนยันส่งผลการประเมิน")
d.node("end", 700, 845, 150, 48, "จบ", "start")

d.edge("start", "login")
d.edge("login", "assigned")
d.edge("assigned", "select")
d.edge("select", "view")
d.edge("view", "score")
d.edge("score", "all")
d.edge("all", "overall", label="ใช่", from_side="bottom", to_side="top")
d.edge("all", "score", label="ไม่", dashed=True, from_side="right", to_side="right",
       waypoints=[(730, 580), (730, 480)])
d.edge("overall", "sign")
d.edge("sign", "submit")
d.edge("submit", "end", from_side="right", to_side="left")
save(d, "flow-evaluator")

# ---------------------------------------------------------------- System overview
d = Diagram("System Flow Overview", 1100, 800)
d.node("hr", 60, 70, 180, 55, "บุคลากร / Admin")
d.node("as", 60, 165, 180, 55, "ผู้รับการประเมิน")
d.node("ev", 60, 260, 180, 55, "กรรมการ / ประธาน")
d.node("fe", 330, 80, 220, 110, "Frontend (Vue 3)\nLogin / Dashboard\nฟอร์มประเมิน / รายงาน", fs=11)
d.node("api", 640, 80, 220, 90, "REST API (Express)\n/api/*", fs=11)
d.node("auth", 640, 220, 220, 62, "JWT Middleware\nตรวจ token + role", fs=11)
d.node("ctrl", 640, 320, 220, 72, "Controllers\n7 โมดูลธุรกิจ", fs=11)
d.node("db", 640, 450, 220, 80, "MySQL 8\nฐานข้อมูล testx (7 ตาราง)", fs=11)
d.node("files", 330, 450, 220, 80, "File Storage\nหลักฐาน PDF / รูปภาพ", fs=11)
d.node("report", 330, 570, 220, 80, "Report / PDF Service\nสรุปผลการประเมิน", fs=11)
d.node("backup", 330, 690, 220, 70, "Backup / Restore\nmysqldump", fs=11)
d.node("note", 640, 620, 300, 90, "ทุก request ต้องแนบ\nAuthorization: Bearer <JWT>\nและตรวจสิทธิ์ตาม role", "note", fs=10)

d.edge("hr", "fe", from_side="right", to_side="left")
d.edge("as", "fe", from_side="right", to_side="left")
d.edge("ev", "fe", from_side="right", to_side="left")
d.edge("fe", "api", label="HTTPS / JSON", from_side="right", to_side="left")
d.edge("api", "auth", from_side="bottom", to_side="top")
d.edge("auth", "ctrl", from_side="bottom", to_side="top")
d.edge("ctrl", "db", label="SQL", from_side="bottom", to_side="top")
d.edge("ctrl", "files", label="upload", from_side="left", to_side="right",
       waypoints=[(620, 356), (620, 490)])
d.edge("ctrl", "report", label="สร้าง PDF", from_side="left", to_side="right",
       waypoints=[(590, 356), (590, 610), (550, 610)])
d.edge("db", "backup", label="สำรองข้อมูล", from_side="left", to_side="right",
       waypoints=[(605, 490), (605, 725), (550, 725)])
d.edge("note", "auth", dashed=True, from_side="right", to_side="bottom",
       waypoints=[(880, 665), (880, 282)])
save(d, "flow-overview")


# ---------------------------------------------------------------- ERD
def table(d, id, x, y, w, title, fields, header_h=34, row_h=28):
    h = header_h + row_h * len(fields) + 8
    d.node(id + "_box", x, y, w, h, "", kind="rect", fill="#ffffff", stroke="#6c8ebf")
    d.node(id + "_hdr", x, y, w, header_h, title, kind="section", fs=12, bold=True,
           fill="#dae8fc", stroke="#6c8ebf")
    yy = y + header_h + 4
    for idx, f in enumerate(fields):
        d.node(f"{id}_f{idx}", x + 10, yy, w - 20, row_h,
               f, "label", fs=9)
        yy += row_h
    return y + h


d = Diagram("ER Diagram", 1200, 1000)
users_h = table(d, "u", 40, 40, 300, "users", [
    "PK  id  INT",
    "     email  VARCHAR(100) UNIQUE",
    "     password_hash  VARCHAR(255)",
    "     full_name  VARCHAR(150)",
    "     department  VARCHAR(150)",
    "     role  VARCHAR(20)",
])
rounds_h = table(d, "r", 430, 40, 310, "evaluation_rounds", [
    "PK  id  INT",
    "     title  VARCHAR(255)",
    "     start_date  DATE",
    "     end_date  DATE",
    "     is_open  TINYINT(1)",
])
topics_h = table(d, "t", 830, 40, 310, "evaluation_topics", [
    "PK  id  INT",
    "FK  round_id  INT",
    "     title  VARCHAR(255)",
    "     description  TEXT",
])
ind_h = table(d, "i", 830, 340, 310, "evaluation_indicators", [
    "PK  id  INT",
    "FK  topic_id  INT",
    "     title  VARCHAR(255)",
    "     description  TEXT",
    "     max_score  DECIMAL(5,2)",
    "     weight  DECIMAL(5,2)",
    "     scale_type  VARCHAR(20)",
    "     level1–4_desc  VARCHAR(255)",
    "     required_evidence  TEXT",
])
asg_h = table(d, "a", 40, 380, 300, "evaluator_assignments", [
    "PK  id  INT",
    "FK  round_id  INT",
    "FK  assessee_id  INT",
    "FK  evaluator_id  INT",
    "     committee_role  VARCHAR(20)",
    "     status  VARCHAR(20)",
    "UQ  (round_id, assessee_id, evaluator_id)",
])
ass_h = table(d, "s", 430, 380, 310, "assessments", [
    "PK  id  INT",
    "FK  round_id  INT",
    "FK  assessee_id  INT",
    "FK  evaluator_id  INT",
    "FK  assignment_id  INT UNIQUE",
    "     status  VARCHAR(20)",
    "     total_score  DECIMAL(6,2)",
    "     submitted_at  DATETIME",
])
scores_h = table(d, "sc", 430, 720, 310, "assessment_scores", [
    "PK  id  INT",
    "FK  assessment_id  INT",
    "FK  indicator_id  INT",
    "     score  DECIMAL(5,2)",
    "     comment  TEXT",
    "UQ  (assessment_id, indicator_id)",
])

d.edge("u_box", "a_box", label="1 : N (assessee)", from_side="bottom", to_side="top")
d.edge("u_box", "a_box", label="1 : N (evaluator)", dashed=True, from_side="right", to_side="right",
       waypoints=[(370, 145), (370, 499)])
d.edge("u_box", "s_box", label="1 : N", dashed=True, from_side="right", to_side="left",
       waypoints=[(395, 180), (395, 513)])
d.edge("r_box", "t_box", label="1 : N", from_side="right", to_side="left")
d.edge("r_box", "a_box", label="1 : N", from_side="bottom", to_side="top",
       waypoints=[(585, 300), (190, 300)])
d.edge("r_box", "s_box", label="1 : N", from_side="bottom", to_side="top")
d.edge("t_box", "i_box", label="1 : N", from_side="bottom", to_side="top")
d.edge("i_box", "sc_box", label="1 : N", from_side="left", to_side="right",
       waypoints=[(800, 487), (800, 825)])
d.edge("a_box", "s_box", label="1 : 1", from_side="right", to_side="left")
d.edge("s_box", "sc_box", label="1 : N", from_side="bottom", to_side="top")
d.node("note", 830, 740, 310, 110, "FK ทุกเส้นเป็น ON DELETE CASCADE\nยกเว้น assessments.evaluator_id = SET NULL\nUNIQUE กันข้อมูลซ้ำใน assignments/scores", "note", fs=10)
save(d, "erd")
