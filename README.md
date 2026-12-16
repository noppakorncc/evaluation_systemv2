# ระบบประเมินบุคลากร (Backend)

REST API ด้วย Node.js + Express + MySQL (mysql2) + JWT

## วิธีรัน

```bash
docker compose up -d --build
```

- API: http://localhost:3000
- phpMyAdmin: http://localhost:8081 (user `root`, password `rootpass`)

ฐานข้อมูลจะถูกสร้างจาก `database/schema.sql` และใส่ข้อมูลทดสอบจาก `database/seed.sql` อัตโนมัติเมื่อเริ่มครั้งแรก

## บัญชีทดสอบ

รหัสผ่านทุกบัญชีคือ `123456`

| บทบาท | อีเมล |
|---|---|
| admin | admin@test.com |
| hr | hr@test.com |
| chair | chair@test.com |
| evaluator | evaluator@test.com |
| assessee | assessee1@test.com |
| assessee | assessee2@test.com |

## Flow การประเมิน

1. ล็อกอิน admin/hr
2. สร้างรอบ `POST /api/rounds` แล้วเปิดรอบ `PATCH /api/rounds/:id/open` (`is_open = 1`)
3. สร้างหัวข้อ `POST /api/topics`
4. สร้างตัวชี้วัด `POST /api/indicators` (น้ำหนักรวมทุกตัวต้องเท่ากับ 100)
5. มอบหมายผู้ประเมิน `POST /api/assignments` ระบบจะสร้างแบบประเมินสถานะ `draft` ให้อัตโนมัติ
6. ล็อกอิน evaluator แล้วดูงานที่ได้รับมอบหมาย `GET /api/assessments/assigned`
7. ให้คะแนน `POST /api/assessments/:id/score` หรือ `PUT /api/assessments/:id/score`
8. ส่งผล `POST /api/assessments/:id/submit`

## API

| Method | Endpoint | สิทธิ์ |
|---|---|---|
| POST | `/api/auth/register` | ทุกคน (สมัครเป็น assessee) |
| POST | `/api/auth/login` | ทุกคน |
| GET | `/api/auth/me` | ล็อกอินแล้ว |
| PUT | `/api/auth/profile` | ล็อกอินแล้ว |
| GET | `/api/users` | admin, hr |
| POST | `/api/users` | admin, hr |
| PUT | `/api/users/:id` | admin, hr |
| DELETE | `/api/users/:id` | admin, hr |
| GET | `/api/rounds` | ล็อกอินแล้ว |
| POST | `/api/rounds` | admin, hr |
| PUT | `/api/rounds/:id` | admin, hr |
| PATCH | `/api/rounds/:id/open` | admin, hr |
| DELETE | `/api/rounds/:id` | admin, hr |
| GET | `/api/topics?round_id=` | ล็อกอินแล้ว |
| POST | `/api/topics` | admin, hr |
| PUT | `/api/topics/:id` | admin, hr |
| DELETE | `/api/topics/:id` | admin, hr |
| GET | `/api/indicators?topic_id=` | ล็อกอินแล้ว |
| POST | `/api/indicators` | admin, hr |
| PUT | `/api/indicators/:id` | admin, hr |
| DELETE | `/api/indicators/:id` | admin, hr |
| GET | `/api/assignments` | admin, hr, chair |
| GET | `/api/assignments/my` | evaluator |
| POST | `/api/assignments` | admin, hr |
| DELETE | `/api/assignments/:id` | admin, hr |
| GET | `/api/assessments/assigned` | evaluator |
| GET | `/api/assessments/:id` | เจ้าของแบบประเมิน, assessee เจ้าของ, admin, hr, chair |
| POST | `/api/assessments/:id/score` | evaluator เจ้าของ |
| PUT | `/api/assessments/:id/score` | evaluator เจ้าของ |
| POST | `/api/assessments/:id/submit` | evaluator เจ้าของ |

## เอกสารออกแบบ

- ผังงาน 5 ผัง, ERD และ UI Template 5 หน้าจอ: [`docs/design/`](docs/design/)
- ไฟล์รวมทุกผังสำหรับ Draw.io: [`docs/design/designs-all.drawio`](docs/design/designs-all.drawio)
- API Design 30 endpoints พร้อมตัวอย่าง request/response: [`docs/design/api-design.md`](docs/design/api-design.md)
- รายงานสถานะและแผนเก็บคะแนน: [`รายงานสถานะโปรเจกต์_รายการ57.md`](รายงานสถานะโปรเจกต์_รายการ57.md)

## กติกาการให้คะแนน

- ให้คะแนนได้เฉพาะแบบประเมินสถานะ `draft` และรอบต้องเปิดอยู่
- คะแนนต้องอยู่ระหว่าง `0` ถึง `max_score` ของตัวชี้วัด
- ส่งผลได้เมื่อให้คะแนนครบทุกตัวชี้วัดในรอบ และน้ำหนักรวมเท่ากับ 100
- คะแนนรวม: `total_score = Σ((score / max_score) * weight)`

## Reset ข้อมูล

```bash
docker compose down -v
docker compose up -d
```
