# เอกสารออกแบบระบบ (Design Artifacts)

โฟลเดอร์นี้เก็บผลงานออกแบบตามข้อกำหนดรายการที่ 57 ข้อ 3.2.1–3.2.4
ไฟล์ `.drawio` ทุกไฟล์เปิด/แก้ไขได้ด้วย **Draw.io Desktop แบบ Offline** และมีไฟล์ `.png` สำหรับใส่รายงาน/สไลด์

## 1. รายการไฟล์

| ไฟล์ | เนื้อหา | ข้อกำหนด |
|---|---|---|
| `flow-login.drawio` / `.png` | ผังงานการเข้าสู่ระบบ (Login Flow) | 3.2.1.1 |
| `flow-hr.drawio` / `.png` | ผังงานกระบวนการของฝ่ายบุคลากร | 3.2.1.2 |
| `flow-assessee.drawio` / `.png` | ผังงานกระบวนการของผู้รับการประเมิน | 3.2.1.3 |
| `flow-evaluator.drawio` / `.png` | ผังงานกระบวนการของกรรมการผู้ประเมิน | 3.2.1.4 |
| `flow-overview.drawio` / `.png` | ผังภาพรวมของระบบทั้งหมด | 3.2.1.5 |
| `erd.drawio` / `.png` | ER-Diagram 7 ตาราง + cardinality | 3.2.2 |
| `ui-login.drawio` / `.png` | Template หน้าจอเข้าสู่ระบบ | 3.2.3.1 |
| `ui-dashboard.drawio` / `.png` | Template หน้าจอหลัก / Dashboard | 3.2.3.2 |
| `ui-hr.drawio` / `.png` | Template หน้าจอบุคลากร | 3.2.3.3 |
| `ui-assessee.drawio` / `.png` | Template หน้าจอผู้รับการประเมิน | 3.2.3.4 |
| `ui-evaluator.drawio` / `.png` | Template หน้าจอกรรมการผู้ประเมิน | 3.2.3.5 |
| `designs-all.drawio` | รวมทุกผังเป็นไฟล์เดียว 11 หน้า | 3.2.1–3.2.3 |
| `api-design.md` | เอกสาร RESTful API + ตัวอย่าง Response/Status Code | 3.2.4 |

## 2. วิธีเปิดและแก้ไขด้วย Draw.io Offline

1. เปิดโปรแกรม **draw.io Desktop** (ไม่ต้องต่ออินเทอร์เน็ต)
2. เลือก **File → Open From → Device…** แล้วเลือกไฟล์ `.drawio`
3. แก้ไขได้ตามปกติ (ลากกล่อง เปลี่ยนข้อความ สี และเส้นเชื่อม)
4. บันทึกด้วย **File → Save** (จะทับไฟล์เดิม)
5. Export PNG: **File → Export as → PNG…** ตั้ง Zoom 200% และเลือก Transparent Background = ไม่ติ๊ก

> ห้ามใช้เมนู “New Diagram” แล้ววางรูปทับ เพราะจะทำให้แก้ไขย้อนหลังไม่ได้ — ทุกอย่างในไฟล์เป็น shape/connector ที่แก้ได้

## 3. Design System ที่ใช้

| องค์ประกอบ | ค่า |
|---|---|
| ฟอนต์ | Tahoma (Draw.io) / Noto Sans Thai (เว็บ) |
| สีหลัก | `#2F6FED` (ฟ้า) |
| สีเข้ม sidebar | `#1F2D3D` |
| พื้นหลัง | `#F5F7FA` |
| ขอบการ์ด | `#DFE3E8` |
| สถานะสำเร็จ | `#1F9D61` / พื้น `#E6F4EC` |
| สถานะรอดำเนินการ | `#B7791F` / พื้น `#FDF3E1` |
| สถานะผิดพลาด | `#C0392B` / พื้น `#FDECEA` |
| ระยะห่างฐาน | 8 px (8/16/24/32) |
| ความกว้างเนื้อหา | 928 px ( sidebar 232 px จาก 1200 px) |

## 4. แผนผังหน้าจอ ↔ บทบาท

| หน้าจอ | บทบาทที่เข้าใช้ | ฟีเจอร์หลัก |
|---|---|---|
| Login | ทุกคน | อีเมล/รหัสผ่าน, แจ้ง error, ลืมรหัสผ่าน |
| Dashboard | admin / hr | KPI 4 การ์ด, กราฟคะแนนเฉลี่ย, สัดส่วนสถานะ, ตารางรอบล่าสุด |
| HR | admin / hr | สร้างรอบ, เปิด–ปิด, ค้นหา, น้ำหนักรวม 100% |
| Assessee | assessee | รายการที่ต้องประเมิน, ให้คะแนนตนเอง, แนบหลักฐาน, บันทึก/ส่ง |
| Evaluator | evaluator / chair | รายชื่อผู้รับการประเมิน, ให้คะแนน + ความคิดเห็น, ลงนาม, คะแนนรวม |

## 5. ความสอดคล้องกับฐานข้อมูลและ API

- ERD ตรงกับ `database/schema.sql` ทั้ง 7 ตาราง: `users`, `evaluation_rounds`, `evaluation_topics`, `evaluation_indicators`, `evaluator_assignments`, `assessments`, `assessment_scores`
- ทุกหน้าจอใช้ข้อมูลจาก endpoint จริงใน `backend/routes/*.js` (ดู `api-design.md`)
- ฟิลด์ในฟอร์มตรงกับคอลัมน์ฐานข้อมูล เช่น `title`, `start_date`, `end_date`, `is_open`, `weight`, `scale_type`, `max_score`
- ฟังก์ชันที่ยังไม่มีในโค้ด (แนบไฟล์, ประเมินตนเอง, Export PDF) ถูกออกแบบหน้าจอไว้ล่วงหน้าและระบุใน `api-design.md` หัวข้อ 9

## 6. การนำไปใช้ต่อ

1. ใช้ PNG ในรายงานและสไลด์นำเสนอ
2. ใช้ `.drawio` เป็นสเปกให้ทีม frontend implement ด้วย Vue 3 + Vuetify
3. ก่อนส่งงาน ให้เปิด `designs-all.drawio` ตรวจว่าครบ 11 หน้าและไม่มี shape หลุดขอบ
4. อัปเดต `api-design.md` ทุกครั้งที่เพิ่ม endpoint จริง
