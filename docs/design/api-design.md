# เอกสารออกแบบ RESTful API

**ระบบประเมินบุคลากรด้วยเทคโนโลยีสารสนเทศสมัยใหม่ (EvalSystem v2)**
รายการที่ 57 · เอกสารประกอบข้อ 3.2.4 · ปรับปรุง 15 ธันวาคม 2569

---

## 1. ภาพรวม

| หัวข้อ | ค่า |
|---|---|
| Base URL (พัฒนา) | `http://localhost:3000/api` |
| Base URL (Docker) | `http://localhost:3000/api` |
| รูปแบบข้อมูล | JSON (UTF-8) เท่านั้น |
| การยืนยันตัวตน | JWT ใน header `Authorization: Bearer <token>` |
| อายุ token | 24 ชั่วโมง |
| เวอร์ชัน API | v1 (ยังไม่ใส่ prefix version) |
| ผู้พัฒนา | ทีมผู้เข้าแข่งขันรายการที่ 57 |

### 1.1 บทบาทผู้ใช้ (RBAC)

| Role | คำอธิบาย | สิทธิ์หลัก |
|---|---|---|
| `admin` | ผู้ดูแลระบบ | จัดการผู้ใช้ รอบ หัวข้อ ตัวชี้วัด การมอบหมาย |
| `hr` | ฝ่ายบุคลากร | เหมือน admin (ยกเว้นลบตัวเองไม่ได้) |
| `chair` | ประธานกรรมการ | ดูการมอบหมายและแบบประเมินทุกฉบับ |
| `evaluator` | กรรมการผู้ประเมิน | ให้คะแนน/ส่งผลเฉพาะแบบที่ได้รับมอบหมาย |
| `assessee` | ผู้รับการประเมิน | ดูแบบประเมินของตนเอง (อ่านอย่างเดียวในเวอร์ชันปัจจุบัน) |

---

## 2. หลักการออกแบบ

1. **Resource-oriented** — ใช้คำนามพหูพจน์สื่อความหมาย: `/rounds`, `/topics`, `/indicators`, `/assignments`, `/assessments`
2. **HTTP Method ตรงกับหน้าที่** — `GET` อ่าน, `POST` สร้าง, `PUT` แทนที่ทั้งก้อน, `PATCH` แก้บางฟิลด์, `DELETE` ลบ
3. **Nested action เฉพาะกรณีที่มีความหมายทางธุรกิจ** — `/assessments/:id/score`, `/assessments/:id/submit`, `/rounds/:id/open`
4. **Response envelope คงที่** — ทุก response มี `status`, `message`, `data` โครงสร้างเดียวกัน
5. **HTTP Status Code จริง** — ไม่คืน 200 เมื่อเกิดข้อผิดพลาด
6. **ข้อความ error ภาษาไทยที่ผู้ใช้เข้าใจ** — พร้อม `data: null`
7. **ไม่เปิดเผยรหัสผ่าน** — ทุก query เลือกเฉพาะคอลัมน์ที่ปลอดภัย ไม่ส่ง `password_hash`

---

## 3. สรุป Endpoint ทั้งหมด (30 รายการ)

### 3.1 Authentication — `/api/auth`

| # | Method | Endpoint | หน้าที่ | Auth | สำเร็จ |
|---:|---|---|---|---|---|
| 1 | POST | `/api/auth/register` | สมัครสมาชิก (role assessee) | ไม่ต้อง | 201 |
| 2 | POST | `/api/auth/login` | เข้าสู่ระบบ รับ JWT | ไม่ต้อง | 200 |
| 3 | GET | `/api/auth/me` | ข้อมูลผู้ใช้ปัจจุบัน | ทุก role | 200 |
| 4 | PUT | `/api/auth/profile` | แก้ชื่อ/แผนกของตนเอง | ทุก role | 200 |

### 3.2 Users — `/api/users`

| # | Method | Endpoint | หน้าที่ | Auth | สำเร็จ |
|---:|---|---|---|---|---|
| 5 | GET | `/api/users` | รายชื่อผู้ใช้ทั้งหมด | admin, hr | 200 |
| 6 | POST | `/api/users` | สร้างผู้ใช้/กำหนด role | admin, hr | 201 |
| 7 | PUT | `/api/users/:id` | แก้แผนกและ role | admin, hr | 200 |
| 8 | DELETE | `/api/users/:id` | ลบผู้ใช้ | admin, hr | 200 |

### 3.3 Evaluation Rounds — `/api/rounds`

| # | Method | Endpoint | หน้าที่ | Auth | สำเร็จ |
|---:|---|---|---|---|---|
| 9 | GET | `/api/rounds` | รายการรอบประเมิน | ทุก role | 200 |
| 10 | POST | `/api/rounds` | สร้างรอบ (is_open = 0) | admin, hr | 201 |
| 11 | PUT | `/api/rounds/:id` | แก้ชื่อ/ช่วงเวลา | admin, hr | 200 |
| 12 | PATCH | `/api/rounds/:id/open` | เปิด/ปิดรอบ | admin, hr | 200 |
| 13 | DELETE | `/api/rounds/:id` | ลบรอบ (cascade) | admin, hr | 200 |

### 3.4 Topics — `/api/topics`

| # | Method | Endpoint | หน้าที่ | Auth | สำเร็จ |
|---:|---|---|---|---|---|
| 14 | GET | `/api/topics?round_id=` | หัวข้อในรอบ (กรองได้) | ทุก role | 200 |
| 15 | POST | `/api/topics` | สร้างหัวข้อ | admin, hr | 201 |
| 16 | PUT | `/api/topics/:id` | แก้หัวข้อ | admin, hr | 200 |
| 17 | DELETE | `/api/topics/:id` | ลบหัวข้อ | admin, hr | 200 |

### 3.5 Indicators — `/api/indicators`

| # | Method | Endpoint | หน้าที่ | Auth | สำเร็จ |
|---:|---|---|---|---|---|
| 18 | GET | `/api/indicators?topic_id=` | ตัวชี้วัด (กรองตามหัวข้อ) | ทุก role | 200 |
| 19 | POST | `/api/indicators` | สร้างตัวชี้วัด + น้ำหนัก | admin, hr | 201 |
| 20 | PUT | `/api/indicators/:id` | แก้ตัวชี้วัด | admin, hr | 200 |
| 21 | DELETE | `/api/indicators/:id` | ลบตัวชี้วัด | admin, hr | 200 |

### 3.6 Assignments — `/api/assignments`

| # | Method | Endpoint | หน้าที่ | Auth | สำเร็จ |
|---:|---|---|---|---|---|
| 22 | GET | `/api/assignments` | การมอบหมายทั้งหมด | admin, hr, chair | 200 |
| 23 | GET | `/api/assignments/my` | งานของฉัน (กรรมการ) | evaluator | 200 |
| 24 | POST | `/api/assignments` | มอบหมาย + สร้างแบบประเมิน draft | admin, hr | 201 |
| 25 | DELETE | `/api/assignments/:id` | ยกเลิกการมอบหมาย | admin, hr | 200 |

### 3.7 Assessments — `/api/assessments`

| # | Method | Endpoint | หน้าที่ | Auth | สำเร็จ |
|---:|---|---|---|---|---|
| 26 | GET | `/api/assessments/assigned` | แบบประเมินที่ฉันต้องทำ | evaluator | 200 |
| 27 | GET | `/api/assessments/:id` | รายละเอียด + ตัวชี้วัด + คะแนน | เจ้าของ/staff | 200 |
| 28 | POST | `/api/assessments/:id/score` | บันทึกคะแนน 1 ตัวชี้วัด | evaluator เจ้าของ | 200 |
| 29 | PUT | `/api/assessments/:id/score` | แก้ไขคะแนน (upsert) | evaluator เจ้าของ | 200 |
| 30 | POST | `/api/assessments/:id/submit` | ตรวจครบ + คำนวณ + ส่งผล | evaluator เจ้าของ | 200 |

> หมายเหตุ: `/score` รองรับทั้ง POST และ PUT โดยทำงานแบบ upsert เหมือนกัน (POST สำหรับบันทึกครั้งแรก, PUT สำหรับแก้ไข)

---

## 4. รูปแบบ Response มาตรฐาน

### 4.1 สำเร็จ — วัตถุเดียว

```json
{
  "status": "success",
  "message": "สร้างรอบประเมินสำเร็จ",
  "data": {
    "round": {
      "id": 4,
      "title": "รอบประเมินประจำปี 2569",
      "start_date": "2026-12-01",
      "end_date": "2026-12-31",
      "is_open": 0
    }
  }
}
```

### 4.2 สำเร็จ — รายการ

```json
{
  "status": "success",
  "message": "ดึงข้อมูลรอบประเมินสำเร็จ",
  "data": {
    "rounds": [
      {
        "id": 4,
        "title": "รอบประเมินประจำปี 2569",
        "start_date": "2026-12-01",
        "end_date": "2026-12-31",
        "is_open": 1
      },
      {
        "id": 3,
        "title": "รอบทดลองระบบ",
        "start_date": "2026-11-01",
        "end_date": "2026-11-15",
        "is_open": 0
      }
    ]
  }
}
```

### 4.3 สำเร็จ — ไม่มีข้อมูลส่งกลับ

```json
{
  "status": "success",
  "message": "ลบรอบประเมินสำเร็จ",
  "data": null
}
```

### 4.4 ผิดพลาด — โครงสร้างเดียวกันทุกกรณี

```json
{
  "status": "error",
  "message": "ไม่พบแบบประเมิน",
  "data": null
}
```

---

## 5. ตาราง HTTP Status Code ที่ใช้

| Code | ความหมาย | กรณีที่เกิดในระบบ | ตัวอย่าง message |
|---:|---|---|---|
| 200 | OK | อ่าน/แก้ไข/ลบสำเร็จ, บันทึกคะแนน, ส่งผล | `บันทึกคะแนนสำเร็จ` |
| 201 | Created | สร้าง user, round, topic, indicator, assignment | `สร้างตัวชี้วัดสำเร็จ` |
| 400 | Bad Request | ฟิลด์บังคับขาด, คะแนนเกิน max, รอบปิด, น้ำหนักไม่ครบ 100 | `กรุณาให้คะแนนให้ครบทุกตัวชี้วัด` |
| 401 | Unauthorized | ไม่มี header, token ผิด/หมดอายุ, รหัสผ่านผิด | `Invalid or token expired` |
| 403 | Forbidden | role ไม่พอ, ไม่ใช่เจ้าของแบบประเมิน | `ไม่มีสิทธิ์เข้าถึงแบบประเมินนี้` |
| 404 | Not Found | id ไม่มีจริง, route ไม่มี | `ไม่พบรอบประเมิน` |
| 409 | Conflict | อีเมล/ผู้ใช้ซ้ำ (UNIQUE) | `ผู้ใช้มีอยู่แล้ว` |
| 500 | Internal Server Error | exception จาก DB หรือโค้ด | `Internal Server Error` |

### 5.1 ตัวอย่าง Error แต่ละรหัส

**400 — ฟิลด์บังคับขาด**

```json
{
  "status": "error",
  "message": "ป้อนข้อมูลให้ครบ",
  "data": null
}
```

**401 — ไม่แนบ token**

```json
{
  "status": "error",
  "message": "Login required",
  "data": null
}
```

**401 — token ผิดหรือหมดอายุ**

```json
{
  "status": "error",
  "message": "Invalid or token expired",
  "data": null
}
```

**403 — role ไม่มีสิทธิ์**

```json
{
  "status": "error",
  "message": "Forbidden: You do not have permission",
  "data": null
}
```

**403 — ไม่ใช่เจ้าของแบบประเมิน**

```json
{
  "status": "error",
  "message": "ไม่มีสิทธิ์เข้าถึงแบบประเมินนี้",
  "data": null
}
```

**404 — ไม่พบข้อมูล**

```json
{
  "status": "error",
  "message": "ไม่พบตัวชี้วัด",
  "data": null
}
```

**409 — ข้อมูลซ้ำ**

```json
{
  "status": "error",
  "message": "ผู้ใช้มีอยู่แล้ว",
  "data": null
}
```

**500 — ข้อผิดพลาดภายใน**

```json
{
  "status": "error",
  "message": "Internal Server Error",
  "data": null
}
```

---

## 6. รายละเอียดแต่ละโมดูล

### 6.1 Authentication

#### 6.1.1 POST `/api/auth/register`

**Request Body**

```json
{
  "email": "somchai@example.com",
  "password": "P@ssw0rd123",
  "full_name": "นายสมชาย ใจดี",
  "department": "เทคโนโลยีสารสนเทศ"
}
```

**Response 201 Created**

```json
{
  "status": "success",
  "message": "สร้างบัญชีสำเร็จ",
  "data": {
    "user": {
      "id": 7,
      "email": "somchai@example.com",
      "full_name": "นายสมชาย ใจดี",
      "department": "เทคโนโลยีสารสนเทศ",
      "role": "assessee"
    }
  }
}
```

**Errors:** 400 ฟิลด์ขาด · 409 อีเมลซ้ำ · 500

---

#### 6.1.2 POST `/api/auth/login`

**Request Body**

```json
{
  "email": "hr@example.com",
  "password": "P@ssw0rd123"
}
```

**Response 200 OK**

```json
{
  "status": "success",
  "message": "เข้าสู่ระบบสำเร็จ",
  "data": {
    "user": {
      "id": 2,
      "email": "hr@example.com",
      "full_name": "นางสาวปิยะพร แสงทอง",
      "department": "ฝ่ายบุคลากร",
      "role": "hr"
    },
    "jwt_token": {
      "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MiwiZW1haWwiOiJocl9leGFtcGxlLmNvbSIsInJvbGUiOiJociIsImlhdCI6MTc2NTgwMDAwMCwiZXhwIjoxNzY1ODg2NDAwfQ.signature"
    }
  }
}
```

**Errors:** 400 ฟิลด์ขาด · 401 อีเมลหรือรหัสผ่านไม่ถูกต้อง · 500

---

#### 6.1.3 GET `/api/auth/me`

**Header:** `Authorization: Bearer <token>`

**Response 200 OK**

```json
{
  "status": "success",
  "message": "ดึงข้อมูลสำเร็จ",
  "data": {
    "user": {
      "id": 2,
      "email": "hr@example.com",
      "full_name": "นางสาวปิยะพร แสงทอง",
      "department": "ฝ่ายบุคลากร",
      "role": "hr"
    }
  }
}
```

**Errors:** 401 · 404 · 500

---

#### 6.1.4 PUT `/api/auth/profile`

**Request Body**

```json
{
  "full_name": "นางสาวปิยะพร แสงทอง",
  "department": "ฝ่ายทรัพยากรบุคคล"
}
```

**Response 200 OK**

```json
{
  "status": "success",
  "message": "แก้ไขข้อมูลสำเร็จ",
  "data": {
    "user": {
      "id": 2,
      "full_name": "นางสาวปิยะพร แสงทอง",
      "department": "ฝ่ายทรัพยากรบุคคล"
    }
  }
}
```

**Errors:** 400 · 401 · 404 · 500

---

### 6.2 Users

#### GET `/api/users` — Response 200

```json
{
  "status": "success",
  "message": "ดึงข้อมูลสำเร็จ",
  "data": {
    "users": [
      {
        "id": 1,
        "email": "admin@example.com",
        "full_name": "ผู้ดูแลระบบ",
        "department": "ฝ่ายไอที",
        "role": "admin"
      },
      {
        "id": 5,
        "email": "evaluator1@example.com",
        "full_name": "นายวิชัย ตรวจดี",
        "department": "ฝ่ายวิชาการ",
        "role": "evaluator"
      }
    ]
  }
}
```

#### POST `/api/users` — Request 201

```json
{
  "email": "evaluator2@example.com",
  "password": "P@ssw0rd123",
  "full_name": "นางสาวกanya วงศ์ไทย",
  "department": "ฝ่ายวิชาการ",
  "role": "evaluator"
}
```

**Response 201 Created**

```json
{
  "status": "success",
  "message": "สร้างบุคลากรสำเร็จ",
  "data": {
    "user": {
      "id": 12,
      "email": "evaluator2@example.com",
      "full_name": "นางสาวกanya วงศ์ไทย",
      "department": "ฝ่ายวิชาการ",
      "role": "evaluator"
    }
  }
}
```

#### PUT `/api/users/:id`

```json
{
  "department": "ฝ่ายวิชาการ",
  "role": "chair"
}
```

**Response 200**

```json
{
  "status": "success",
  "message": "แก้ไขข้อมูลบุคลากรสำเร็จ",
  "data": {
    "user": {
      "id": 12,
      "department": "ฝ่ายวิชาการ",
      "role": "chair"
    }
  }
}
```

#### DELETE `/api/users/:id` — Response 200

```json
{
  "status": "success",
  "message": "ลบบุคลากรสำเร็จ",
  "data": null
}
```

**Errors:** 400 ลบตัวเอง · 401 · 403 · 404 · 500

---

### 6.3 Evaluation Rounds

#### POST `/api/rounds`

```json
{
  "title": "รอบประเมินประจำปี 2569",
  "start_date": "2026-12-01",
  "end_date": "2026-12-31"
}
```

**Response 201**

```json
{
  "status": "success",
  "message": "สร้างรอบประเมินสำเร็จ",
  "data": {
    "round": {
      "id": 4,
      "title": "รอบประเมินประจำปี 2569",
      "start_date": "2026-12-01",
      "end_date": "2026-12-31",
      "is_open": 0
    }
  }
}
```

#### PATCH `/api/rounds/:id/open`

```json
{ "is_open": 1 }
```

**Response 200**

```json
{
  "status": "success",
  "message": "เปิดรอบประเมินสำเร็จ",
  "data": {
    "round": {
      "id": 4,
      "is_open": 1
    }
  }
}
```

**Errors:** 400 วันที่เริ่มมากกว่าสิ้นสุด / is_open ไม่ใช่ 0|1 · 401 · 403 · 404 · 500

---

### 6.4 Topics

#### POST `/api/topics`

```json
{
  "round_id": 4,
  "title": "สมรรถนะหลัก",
  "description": "หัวข้อประเมินด้านความรู้และทักษะการปฏิบัติงาน"
}
```

**Response 201**

```json
{
  "status": "success",
  "message": "สร้างหัวข้อประเมินสำเร็จ",
  "data": {
    "topic": {
      "id": 9,
      "round_id": 4,
      "title": "สมรรถนะหลัก",
      "description": "หัวข้อประเมินด้านความรู้และทักษะการปฏิบัติงาน"
    }
  }
}
```

#### GET `/api/topics?round_id=4` — Response 200

```json
{
  "status": "success",
  "message": "ดึงข้อมูลหัวข้อสำเร็จ",
  "data": {
    "topics": [
      {
        "id": 9,
        "round_id": 4,
        "title": "สมรรถนะหลัก",
        "description": "หัวข้อประเมินด้านความรู้และทักษะการปฏิบัติงาน"
      }
    ]
  }
}
```

**Errors:** 400 · 401 · 403 · 404 (ไม่พบรอบ) · 500

---

### 6.5 Indicators

#### POST `/api/indicators`

```json
{
  "topic_id": 9,
  "title": "ความรู้ความสามารถในงาน",
  "description": "ความรู้เชิงวิชาชีพและทักษะที่ใช้ในงาน",
  "weight": 30,
  "scale_type": "scale4",
  "level1_desc": "ปรับปรุง",
  "level2_desc": "พอใช้",
  "level3_desc": "ดี",
  "level4_desc": "ดีมาก",
  "required_evidence": "portfolio.pdf"
}
```

**Response 201**

```json
{
  "status": "success",
  "message": "สร้างตัวชี้วัดสำเร็จ",
  "data": {
    "indicator": {
      "id": 21,
      "topic_id": 9,
      "title": "ความรู้ความสามารถในงาน",
      "description": "ความรู้เชิงวิชาชีพและทักษะที่ใช้ในงาน",
      "max_score": 4,
      "weight": 30,
      "scale_type": "scale4",
      "level1_desc": "ปรับปรุง",
      "level2_desc": "พอใช้",
      "level3_desc": "ดี",
      "level4_desc": "ดีมาก",
      "required_evidence": "portfolio.pdf"
    }
  }
}
```

> `max_score` ถูกกำหนดจาก `scale_type` อัตโนมัติ: `scale4` = 4, `yes_no` = 1

**Errors:** 400 (weight นอก 0–100, scale_type ไม่ถูกต้อง, ฟิลด์ขาด) · 401 · 403 · 404 (ไม่พบหัวข้อ) · 500

---

### 6.6 Assignments

#### POST `/api/assignments`

```json
{
  "round_id": 4,
  "assessee_id": 7,
  "evaluator_id": 5,
  "committee_role": "chair"
}
```

**Response 201 Created**

```json
{
  "status": "success",
  "message": "มอบหมายผู้ประเมินสำเร็จ",
  "data": {
    "assignment": {
      "id": 31,
      "round_id": 4,
      "assessee_id": 7,
      "evaluator_id": 5,
      "committee_role": "chair",
      "status": "pending"
    }
  }
}
```

> ระบบสร้าง `assessments` สถานะ `draft` ให้อัตโนมัติใน transaction เดียวกัน

#### GET `/api/assignments/my` — Response 200

```json
{
  "status": "success",
  "message": "ดึงข้อมูลงานที่ได้รับมอบหมายสำเร็จ",
  "data": {
    "assignments": [
      {
        "id": 31,
        "round_id": 4,
        "assessee_id": 7,
        "evaluator_id": 5,
        "committee_role": "chair",
        "status": "pending",
        "round_title": "รอบประเมินประจำปี 2569",
        "assessee_name": "นายสมชาย ใจดี",
        "assessee_department": "เทคโนโลยีสารสนเทศ"
      }
    ]
  }
}
```

**Errors:** 400 (มอบหมายตัวเอง/ซ้ำ, role ผิด) · 401 · 403 · 404 · 500

---

### 6.7 Assessments

#### GET `/api/assessments/assigned` — Response 200

```json
{
  "status": "success",
  "message": "ดึงข้อมูลงานที่ต้องประเมินสำเร็จ",
  "data": {
    "assessments": [
      {
        "id": 31,
        "round_id": 4,
        "assessee_id": 7,
        "status": "draft",
        "total_score": null,
        "submitted_at": null,
        "round_title": "รอบประเมินประจำปี 2569",
        "is_open": 1,
        "assessee_name": "นายสมชาย ใจดี",
        "assessee_department": "เทคโนโลยีสารสนเทศ"
      }
    ]
  }
}
```

#### GET `/api/assessments/:id` — Response 200

```json
{
  "status": "success",
  "message": "ดึงข้อมูลแบบประเมินสำเร็จ",
  "data": {
    "assessment": {
      "id": 31,
      "round_id": 4,
      "assessee_id": 7,
      "evaluator_id": 5,
      "assignment_id": 31,
      "status": "draft",
      "total_score": null,
      "submitted_at": null,
      "round_title": "รอบประเมินประจำปี 2569",
      "is_open": 1,
      "assessee_name": "นายสมชาย ใจดี",
      "assessee_department": "เทคโนโลยีสารสนเทศ"
    },
    "indicators": [
      {
        "id": 21,
        "title": "ความรู้ความสามารถในงาน",
        "description": "ความรู้เชิงวิชาชีพและทักษะที่ใช้ในงาน",
        "max_score": 4,
        "weight": 30,
        "scale_type": "scale4",
        "level1_desc": "ปรับปรุง",
        "level2_desc": "พอใช้",
        "level3_desc": "ดี",
        "level4_desc": "ดีมาก",
        "required_evidence": "portfolio.pdf",
        "topic_title": "สมรรถนะหลัก"
      }
    ],
    "scores": [
      {
        "indicator_id": 21,
        "score": 3,
        "comment": "ผลงานครบถ้วน"
      }
    ]
  }
}
```

**Errors:** 401 · 403 (ไม่ใช่เจ้าของ/staff) · 404 · 500

---

#### POST/PUT `/api/assessments/:id/score`

**Request Body**

```json
{
  "indicator_id": 21,
  "score": 3,
  "comment": "ผลงานครบถ้วน คุณภาพดี"
}
```

**Response 200 OK**

```json
{
  "status": "success",
  "message": "บันทึกคะแนนสำเร็จ",
  "data": {
    "score": {
      "assessment_id": 31,
      "indicator_id": 21,
      "score": 3,
      "comment": "ผลงานครบถ้วน คุณภาพดี"
    }
  }
}
```

**Errors ที่สำคัญ**

| กรณี | Status | message |
|---|---:|---|
| ไม่มี indicator_id / score | 400 | `กรุณาป้อน indicator_id และ score` |
| score ไม่ใช่ตัวเลข | 400 | `คะแนนต้องเป็นตัวเลข` |
| score ติดลบหรือเกิน max_score | 400 | `คะแนนต้องอยู่ระหว่าง 0 ถึงคะแนนเต็ม` |
| ตัวชี้วัดไม่ได้อยู่ในรอบนี้ | 400 | `ไม่พบตัวชี้วัดในรอบประเมินนี้` |
| แบบประเมินถูกส่งแล้ว | 400 | `ไม่สามารถแก้ไขแบบประเมินที่ส่งแล้ว` |
| รอบปิดอยู่ | 400 | `รอบประเมินปิดอยู่` |
| ไม่ใช่ผู้ประเมินเจ้าของ | 403 | `คุณไม่ใช่ผู้ประเมินในแบบประเมินนี้` |
| ไม่พบแบบประเมิน | 404 | `ไม่พบแบบประเมิน` |

---

#### POST `/api/assessments/:id/submit`

**Request Body:** ไม่ต้องส่ง (ใช้ id จาก path)

**Response 200 OK**

```json
{
  "status": "success",
  "message": "ส่งผลการประเมินสำเร็จ",
  "data": {
    "assessment": {
      "id": 31,
      "status": "submitted",
      "total_score": 86.5
    }
  }
}
```

**สูตรคำนวณคะแนนรวม**

```
total_score = Σ (score_i / max_score_i) × weight_i
```

ตัวอย่าง: ได้ 3/4 น้ำหนัก 30 และ 4/5 น้ำหนัก 20
`(3/4)×30 + (4/5)×20 = 22.5 + 16 = 38.5` จาก 50 คะแนนของสองข้อนี้

**Errors ที่สำคัญ**

| กรณี | Status | message |
|---|---:|---|
| ให้คะแนนไม่ครบทุกตัวชี้วัด | 400 | `กรุณาให้คะแนนให้ครบทุกตัวชี้วัด` |
| น้ำหนักรวมไม่เท่ากับ 100 | 400 | `น้ำหนักตัวชี้วัดรวมกันต้องเท่ากับ 100` |
| ส่งซ้ำ | 400 | `ไม่สามารถส่งแบบประเมินซ้ำได้` |
| รอบปิดอยู่ | 400 | `รอบประเมินปิดอยู่` |
| ไม่ใช่ผู้ประเมินเจ้าของ | 403 | `ไม่มีสิทธิ์ส่งแบบประเมินนี้` |
| ไม่พบแบบประเมิน | 404 | `ไม่พบแบบประเมิน` |

---

## 7. กติกาการตรวจสอบข้อมูล (Business Rules)

| # | กติกา | ตำแหน่งที่บังคับใช้ | Status เมื่อผิด |
|---:|---|---|---:|
| 1 | ฟิลด์บังคับต้องไม่ว่าง | ทุก controller | 400 |
| 2 | `start_date` ต้องไม่มากกว่า `end_date` | rounds | 400 |
| 3 | `is_open` ต้องเป็น 0 หรือ 1 | rounds/open | 400 |
| 4 | `weight` อยู่ระหว่าง 0–100 | indicators | 400 |
| 5 | `scale_type` เป็น `scale4` หรือ `yes_no` | indicators | 400 |
| 6 | `committee_role` เป็น `chair` หรือ `member` | assignments | 400 |
| 7 | ห้ามมอบหมายให้ประเมินตนเอง | assignments | 400 |
| 8 | ห้ามมอบหมายซ้ำ (รอบ+ผู้รับ+ผู้ประเมิน) | assignments | 400 |
| 9 | คะแนนอยู่ระหว่าง 0 ถึง `max_score` | score | 400 |
| 10 | ต้องให้คะแนนครบก่อนส่ง | submit | 400 |
| 11 | น้ำหนักรวมทั้งรอบต้องเท่ากับ 100 | submit | 400 |
| 12 | ต้องเป็นเจ้าของแบบประเมินหรือ staff | assessments | 403 |
| 13 | ห้ามลบผู้ใช้ตนเอง | users | 400 |
| 14 | อีเมลต้องไม่ซ้ำ (UNIQUE) | register/users | 409 |
| 15 | ต้องแนบ JWT ทุก endpoint ที่มี `auth` | middleware | 401 |

---

## 8. ความปลอดภัย

1. **รหัสผ่าน** — hash ด้วย `bcrypt` (salt rounds 10) ไม่เก็บ plaintext และไม่ส่งกลับใน response
2. **JWT** — เซ็นด้วย `JWT_SECRET` จาก environment, อายุ 24 ชั่วโมง, payload เก็บ `id`, `email`, `role`
3. **Authorization 2 ชั้น** — `auth` ตรวจ token → `authorize(...)` ตรวจ role
4. **Ownership check** — assessment ตรวจว่า `evaluator_id`/`assessee_id` ตรงกับผู้ใช้ หรือเป็น staff
5. **SQL Injection** — ใช้ prepared statement (`db.execute(sql, params)`) ทุก query
6. **Secrets** — `.env` ถูก gitignore; repo มีเพียง `.env.example`
7. **CORS** — เปิดด้วย `cors()` สำหรับการพัฒนา (ก่อน deploy ควรจำกัด origin)
8. **ข้อควรเพิ่มก่อน production** — rate limit login, lockout หลังผิด 5 ครั้ง, helmet, HTTPS, audit log

---

## 9. Endpoint ที่วางแผนเพิ่ม (P1 — ยังไม่ implement)

| Method | Endpoint (เสนอ) | หน้าที่ | หมายเหตุ |
|---|---|---|---|
| POST | `/api/assessments/:id/evidence` | อัปโหลดหลักฐาน (multer) | จำกัด PDF/รูป ≤ 5 MB |
| GET | `/api/assessments/:id/evidence` | รายการไฟล์หลักฐาน | คืน URL/ชื่อไฟล์ |
| GET | `/api/self-assessments/my` | แบบประเมินตนเอง | ตารางใหม่ self_assessments |
| POST | `/api/self-assessments/:id/score` | บันทึกคะแนนตนเอง | แยกจากคะแนนกรรมการ |
| POST | `/api/self-assessments/:id/submit` | ส่งผลประเมินตนเอง | |
| GET | `/api/reports/rounds/:id` | สรุปรายรอบ | คะแนนเฉลี่ย/สถานะ |
| GET | `/api/reports/assessments/:id/pdf` | Export PDF รายบุคคล | Puppeteer/PDFKit |
| GET | `/api/reports/rounds/:id/export` | Export ตารางผลเป็น PDF/Excel | |
| POST | `/api/admin/backup` | สำรองฐานข้อมูล | `mysqldump` + ไฟล์ดาวน์โหลด |
| GET | `/api/audit-logs` | ประวัติการแก้ไข | เก็บ who/what/when |

> เมื่อ implement แล้วจะอัปเดตเอกสารนี้และเพิ่มตัวอย่าง Response/Status Code ให้ครบ

---

## 10. ภาคผนวก — ตัวอย่างการเรียกด้วย cURL

```bash
# 1) Login
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"hr@example.com\",\"password\":\"P@ssw0rd123\"}"

# 2) ใช้ token
curl http://localhost:3000/api/rounds \
  -H "Authorization: Bearer <token>"

# 3) สร้างรอบ
curl -X POST http://localhost:3000/api/rounds \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"รอบทดสอบ\",\"start_date\":\"2026-12-20\",\"end_date\":\"2026-12-31\"}"

# 4) เปิดรอบ
curl -X PATCH http://localhost:3000/api/rounds/4/open \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d "{\"is_open\":1}"

# 5) บันทึกคะแนน
curl -X POST http://localhost:3000/api/assessments/31/score \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d "{\"indicator_id\":21,\"score\":3,\"comment\":\"ผลงานดี\"}"

# 6) ส่งผล
curl -X POST http://localhost:3000/api/assessments/31/submit \
  -H "Authorization: Bearer <token>"
```

---

*เอกสารนี้จัดทำจากโค้ดจริงใน `backend/routes/*.js` และ `backend/controllers/*.js` เมื่อ 15 ธันวาคม 2569*
