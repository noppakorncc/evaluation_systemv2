// backend/controllers/assessmentController.js

import db from '../config/db.js';

// ตัวช่วยภายใน: ดึงตัวชี้วัดทั้งรอบ พร้อมชื่อหัวข้อ (JOIN topics) + คำอธิบายสเกล
async function getRoundIndicators(roundId) {
    const [rows] = await db.execute(
        `
        SELECT i.id, i.title, i.description, i.max_score, i.weight,
               i.scale_type, i.level1_desc, i.level2_desc, i.level3_desc, i.level4_desc,
               i.required_evidence, t.title AS topic_title
        FROM evaluation_indicators i
        JOIN evaluation_topics t ON i.topic_id = t.id
        WHERE t.round_id = ?
        ORDER BY t.id, i.id
        `,
        [roundId]
    );

    return rows;
}

// [GET /api/assessments/assigned] งานที่ฉันต้องประเมิน (WHERE evaluator_id = ฉัน)
export async function getAssignedAssessments(req, res) {
    try {
        const [rows] = await db.execute(
            `
            SELECT a.id, a.round_id, a.assessee_id, a.status, a.total_score, a.submitted_at,
                   r.title AS round_title, r.is_open,
                   u.full_name AS assessee_name,
                   u.department AS assessee_department
            FROM assessments a
            JOIN evaluation_rounds r ON a.round_id = r.id
            JOIN users u ON a.assessee_id = u.id
            WHERE a.evaluator_id = ?
            ORDER BY a.id DESC
            `,
            [req.user.id]
        );

        return res.status(200).json({
            status: 'success',
            message: 'ดึงข้อมูลงานที่ต้องประเมินสำเร็จ',
            data: {
                assessments: rows
            }
        });
    } catch (err) {
        console.error('getAssignedAssessments Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};

// [GET /api/assessments/:id] ดูแบบประเมิน + ตัวชี้วัด + คะแนน
// สิทธิ์: ผู้ประเมินเจ้าของแบบประเมิน, ผู้รับการประเมินเจ้าของ, หรือ staff (admin/hr/chair)
export async function getAssessment(req, res) {
    const { id } = req.params;

    try {
        const [rows] = await db.execute(
            `
            SELECT a.id, a.round_id, a.assessee_id, a.evaluator_id, a.assignment_id,
                   a.status, a.total_score, a.submitted_at,
                   r.title AS round_title, r.is_open,
                   u.full_name AS assessee_name,
                   u.department AS assessee_department
            FROM assessments a
            JOIN evaluation_rounds r ON a.round_id = r.id
            JOIN users u ON a.assessee_id = u.id
            WHERE a.id = ?
            `,
            [id]
        );

        if (rows.length === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบแบบประเมิน',
                data: null
            });
        }

        const assessment = rows[0];

        // ตรวจสิทธิ์: เจ้าของแบบประเมิน (ผู้ประเมิน/ผู้รับการประเมิน) หรือ staff
        const isEvaluator = Number(assessment.evaluator_id) === Number(req.user.id);
        const isAssessee = Number(assessment.assessee_id) === Number(req.user.id);
        const isStaff = ['admin', 'hr', 'chair'].includes(req.user.role);

        if (!isEvaluator && !isAssessee && !isStaff) {
            return res.status(403).json({
                status: 'error',
                message: 'ไม่มีสิทธิ์เข้าถึงแบบประเมินนี้',
                data: null
            });
        }

        // ดึงตัวชี้วัดทั้งรอบและคะแนนที่บันทึกไว้ของแบบประเมินนี้
        const indicators = await getRoundIndicators(assessment.round_id);

        const [scores] = await db.execute(
            'SELECT indicator_id, score, comment FROM assessment_scores WHERE assessment_id = ?',
            [id]
        );

        return res.status(200).json({
            status: 'success',
            message: 'ดึงข้อมูลแบบประเมินสำเร็จ',
            data: {
                assessment: assessment,
                indicators: indicators,
                scores: scores
            }
        });
    } catch (err) {
        console.error('getAssessment Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};

// [POST/PUT /api/assessments/:id/score] ให้/แก้คะแนน 1 ตัวชี้วัด — score ต้องไม่เกิน max_score
export async function saveScore(req, res) {
    const { id } = req.params;
    const { indicator_id, score, comment } = req.body;

    // ตรวจข้อมูลพื้นฐานก่อนแตะฐานข้อมูล
    if (indicator_id === undefined || score === undefined) {
        return res.status(400).json({
            status: 'error',
            message: 'กรุณาป้อน indicator_id และ score',
            data: null
        });
    }

    if (isNaN(Number(score))) {
        return res.status(400).json({
            status: 'error',
            message: 'คะแนนต้องเป็นตัวเลข',
            data: null
        });
    }

    try {
        // ดึงแบบประเมินพร้อมสถานะรอบ (is_open) เพื่อตรวจสิทธิ์และเงื่อนไขการให้คะแนน
        const [rows] = await db.execute(
            `
            SELECT a.id, a.round_id, a.evaluator_id, a.status, r.is_open
            FROM assessments a
            JOIN evaluation_rounds r ON a.round_id = r.id
            WHERE a.id = ?
            `,
            [id]
        );

        if (rows.length === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบแบบประเมิน',
                data: null
            });
        }

        const assessment = rows[0];

        // ต้องเป็นผู้ประเมินเจ้าของแบบประเมินเท่านั้น
        if (Number(assessment.evaluator_id) !== Number(req.user.id)) {
            return res.status(403).json({
                status: 'error',
                message: 'คุณไม่ใช่ผู้ประเมินในแบบประเมินนี้',
                data: null
            });
        }

        // แก้คะแนนได้เฉพาะแบบประเมินที่ยังไม่ส่งผล
        if (assessment.status !== 'draft') {
            return res.status(400).json({
                status: 'error',
                message: 'ไม่สามารถแก้ไขแบบประเมินที่ส่งแล้ว',
                data: null
            });
        }

        // บังคับให้รอบประเมินเปิดอยู่ก่อนบันทึกคะแนน
        if (!assessment.is_open) {
            return res.status(400).json({
                status: 'error',
                message: 'รอบประเมินปิดอยู่',
                data: null
            });
        }

        // ตัวชี้วัดต้องอยู่ใต้หัวข้อของรอบเดียวกับแบบประเมิน
        const [indicators] = await db.execute(
            `
            SELECT i.id, i.max_score
            FROM evaluation_indicators i
            JOIN evaluation_topics t ON i.topic_id = t.id
            WHERE i.id = ? AND t.round_id = ?
            `,
            [indicator_id, assessment.round_id]
        );

        if (indicators.length === 0) {
            return res.status(400).json({
                status: 'error',
                message: 'ไม่พบตัวชี้วัดในรอบประเมินนี้',
                data: null
            });
        }

        // คะแนนต้องอยู่ระหว่าง 0 ถึงคะแนนเต็มของตัวชี้วัด
        if (Number(score) < 0 || Number(score) > Number(indicators[0].max_score)) {
            return res.status(400).json({
                status: 'error',
                message: 'คะแนนต้องอยู่ระหว่าง 0 ถึงคะแนนเต็ม',
                data: null
            });
        }

        // upsert: ถ้ายังไม่มีคะแนนให้ INSERT ถ้ามีแล้วให้ UPDATE
        await db.execute(
            `
            INSERT INTO assessment_scores (assessment_id, indicator_id, score, comment)
            VALUES (?, ?, ?, ?)
            ON DUPLICATE KEY UPDATE score = VALUES(score), comment = VALUES(comment)
            `,
            [id, indicator_id, score, comment || null]
        );

        return res.status(200).json({
            status: 'success',
            message: 'บันทึกคะแนนสำเร็จ',
            data: {
                score: {
                    assessment_id: Number(id),
                    indicator_id: Number(indicator_id),
                    score: Number(score),
                    comment: comment || null
                }
            }
        });
    } catch (err) {
        console.error('saveScore Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};

// [POST /api/assessments/:id/submit] ส่งแบบประเมิน
// ต้องให้คะแนนครบทุกตัวชี้วัด → น้ำหนักรวม 100 → คำนวณ total_score → เปลี่ยนสถานะเป็น submitted
export async function submitAssessment(req, res) {
    const { id } = req.params;

    try {
        // ดึงแบบประเมินพร้อมสถานะรอบ (is_open)
        const [rows] = await db.execute(
            `
            SELECT a.id, a.round_id, a.assessee_id, a.evaluator_id, a.assignment_id,
                   a.status, r.is_open
            FROM assessments a
            JOIN evaluation_rounds r ON a.round_id = r.id
            WHERE a.id = ?
            `,
            [id]
        );

        if (rows.length === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบแบบประเมิน',
                data: null
            });
        }

        const assessment = rows[0];

        // ต้องเป็นผู้ประเมินเจ้าของแบบประเมินเท่านั้น
        if (Number(assessment.evaluator_id) !== Number(req.user.id)) {
            return res.status(403).json({
                status: 'error',
                message: 'ไม่มีสิทธิ์ส่งแบบประเมินนี้',
                data: null
            });
        }

        // กันการส่งแบบประเมินซ้ำ
        if (assessment.status !== 'draft') {
            return res.status(400).json({
                status: 'error',
                message: 'ไม่สามารถส่งแบบประเมินซ้ำได้',
                data: null
            });
        }

        // บังคับให้รอบประเมินเปิดอยู่ก่อนส่งผล
        if (!assessment.is_open) {
            return res.status(400).json({
                status: 'error',
                message: 'รอบประเมินปิดอยู่',
                data: null
            });
        }

        // นับจำนวนตัวชี้วัดทั้งหมดของรอบ
        const [indicatorCount] = await db.execute(
            `
            SELECT COUNT(*) AS total
            FROM evaluation_indicators i
            JOIN evaluation_topics t ON i.topic_id = t.id
            WHERE t.round_id = ?
            `,
            [assessment.round_id]
        );

        // นับจำนวนคะแนนที่บันทึกไว้ของแบบประเมินนี้
        const [scoreCount] = await db.execute(
            'SELECT COUNT(*) AS total FROM assessment_scores WHERE assessment_id = ?',
            [id]
        );

        // ต้องมีคะแนนครบทุกตัวชี้วัดก่อนส่ง
        if (Number(scoreCount[0].total) < Number(indicatorCount[0].total)) {
            return res.status(400).json({
                status: 'error',
                message: 'กรุณาให้คะแนนให้ครบทุกตัวชี้วัด',
                data: null
            });
        }

        // น้ำหนักรวมทั้งรอบต้องเป็น 100 เพื่อให้ total_score อยู่ในช่วง 0-100
        const [summary] = await db.execute(
            `
            SELECT COALESCE(SUM(i.weight), 0) AS weight_sum
            FROM evaluation_indicators i
            JOIN evaluation_topics t ON i.topic_id = t.id
            WHERE t.round_id = ?
            `,
            [assessment.round_id]
        );

        if (Number(summary[0].weight_sum) !== 100) {
            return res.status(400).json({
                status: 'error',
                message: 'น้ำหนักตัวชี้วัดรวมกันต้องเท่ากับ 100',
                data: null
            });
        }

        // ดึงคะแนนพร้อม max_score และ weight เพื่อคำนวณคะแนนรวม
        const [scores] = await db.execute(
            `
            SELECT s.score, i.max_score, i.weight
            FROM assessment_scores s
            JOIN evaluation_indicators i ON s.indicator_id = i.id
            WHERE s.assessment_id = ?
            `,
            [id]
        );

        let total = 0;

        // สูตรคะแนน: weighted = (score / max_score) * weight แล้วรวมทุกตัวชี้วัด
        for (const item of scores) {
            total += (Number(item.score) / Number(item.max_score)) * Number(item.weight);
        }

        // ปัดทศนิยม 2 ตำแหน่ง
        total = Number(total.toFixed(2));

        // เปลี่ยนสถานะเป็น submitted พร้อมบันทึกคะแนนรวมและเวลาที่ส่ง
        await db.execute(
            "UPDATE assessments SET status = 'submitted', total_score = ?, submitted_at = NOW() WHERE id = ?",
            [total, id]
        );

        // อัปเดตสถานะงานที่มอบหมายตามไปด้วย (ใช้ติดตามความคืบหน้าของผู้ประเมินแต่ละคน)
        if (assessment.assignment_id) {
            await db.execute(
                "UPDATE evaluator_assignments SET status = 'submitted' WHERE id = ?",
                [assessment.assignment_id]
            );
        }

        return res.status(200).json({
            status: 'success',
            message: 'ส่งผลการประเมินสำเร็จ',
            data: {
                assessment: {
                    id: Number(id),
                    status: 'submitted',
                    total_score: total
                }
            }
        });
    } catch (err) {
        console.error('submitAssessment Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};
