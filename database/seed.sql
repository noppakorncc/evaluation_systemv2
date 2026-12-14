-- database/seed.sql
-- ข้อมูลทดสอบ: รหัสผ่านทุกบัญชีคือ 123456

USE testx;

SET NAMES utf8mb4;

INSERT INTO users (id, email, password_hash, full_name, department, role) VALUES
(1, 'admin@test.com', '$2b$10$1LugvxAxFkUNKJ.AnUY33.w0KyfEYB5cjV1BGq4ja4V28VX.BaZUm', 'ผู้ดูแลระบบ', 'ฝ่ายไอที', 'admin'),
(2, 'hr@test.com', '$2b$10$1LugvxAxFkUNKJ.AnUY33.w0KyfEYB5cjV1BGq4ja4V28VX.BaZUm', 'เจ้าหน้าที่ HR', 'ฝ่ายบุคคล', 'hr'),
(3, 'chair@test.com', '$2b$10$1LugvxAxFkUNKJ.AnUY33.w0KyfEYB5cjV1BGq4ja4V28VX.BaZUm', 'ประธานกรรมการ', 'ฝ่ายบริหาร', 'chair'),
(4, 'evaluator@test.com', '$2b$10$1LugvxAxFkUNKJ.AnUY33.w0KyfEYB5cjV1BGq4ja4V28VX.BaZUm', 'ผู้ประเมิน ทดสอบ', 'ฝ่ายวิชาการ', 'evaluator'),
(5, 'assessee1@test.com', '$2b$10$1LugvxAxFkUNKJ.AnUY33.w0KyfEYB5cjV1BGq4ja4V28VX.BaZUm', 'บุคลากร หนึ่ง', 'ฝ่ายวิชาการ', 'assessee'),
(6, 'assessee2@test.com', '$2b$10$1LugvxAxFkUNKJ.AnUY33.w0KyfEYB5cjV1BGq4ja4V28VX.BaZUm', 'บุคลากร สอง', 'ฝ่ายวิชาการ', 'assessee');

INSERT INTO evaluation_rounds (id, title, start_date, end_date, is_open) VALUES
(1, 'รอบประเมินประจำปี 2569', '2026-01-01', '2026-12-31', 1);

INSERT INTO evaluation_topics (id, round_id, title, description) VALUES
(1, 1, 'ด้านความรู้ความสามารถ', 'ประเมินความรู้และทักษะที่ใช้ในการปฏิบัติงาน'),
(2, 1, 'ด้านผลการปฏิบัติงาน', 'ประเมินผลงานและคุณภาพงาน');

INSERT INTO evaluation_indicators
    (id, topic_id, title, description, max_score, weight, scale_type,
     level1_desc, level2_desc, level3_desc, level4_desc, required_evidence)
VALUES
(1, 1, 'ความรู้ในงานที่รับผิดชอบ', 'มีความรู้ความเข้าใจในงานที่ปฏิบัติ', 4, 30, 'scale4',
 'รู้น้อยมาก', 'รู้บ้าง', 'รู้ดี', 'รู้ลึกและสามารถแนะนำผู้อื่นได้', 'สำเนาวุฒิบัตร'),
(2, 1, 'การพัฒนาตนเอง', 'มีการเรียนรู้และพัฒนาทักษะอย่างต่อเนื่อง', 4, 20, 'scale4',
 'พัฒนาน้อยมาก', 'พัฒนาบ้าง', 'พัฒนาสม่ำเสมอ', 'พัฒนาและนำมาใช้ได้จริง', 'หลักฐานการอบรม'),
(3, 2, 'คุณภาพของงาน', 'ผลงานถูกต้อง ครบถ้วน และมีคุณภาพ', 4, 30, 'scale4',
 'ต้องแก้ไขบ่อย', 'คุณภาพพอใช้', 'คุณภาพดี', 'คุณภาพดีเยี่ยม', 'ตัวอย่างผลงาน'),
(4, 2, 'ความตรงต่อเวลา', 'ส่งงานตรงตามกำหนดเวลา', 4, 20, 'scale4',
 'ส่งช้าบ่อยครั้ง', 'ส่งช้าบ้าง', 'ส่งตรงกำหนดเป็นส่วนใหญ่', 'ส่งตรงกำหนดทุกครั้ง', 'ตารางการส่งงาน');

INSERT INTO evaluator_assignments
    (id, round_id, assessee_id, evaluator_id, committee_role, status)
VALUES
(1, 1, 5, 4, 'member', 'pending'),
(2, 1, 6, 4, 'member', 'pending');

INSERT INTO assessments
    (id, round_id, assessee_id, evaluator_id, assignment_id, status)
VALUES
(1, 1, 5, 4, 1, 'draft'),
(2, 1, 6, 4, 2, 'draft');
