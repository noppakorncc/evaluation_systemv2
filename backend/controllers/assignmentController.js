import db from '../config/db.js';

export async function getAssignments(req, res) {
    try {
        const [rows] = await db.execute(
            `
            SELECT a.id, a.round_id, a.assessee_id, a.evaluator_id, a.committee_role, a.status,
                r.title AS round_title,
                u.full_name AS assessee_name,
                u.department AS assessee_department,
                e.full_name AS evaluator_name
            FROM evaluator_assignments a
            JOIN evaluation_rounds r ON a.round_id = r.id
            JOIN users u ON a.assessee_id = u.id
            JOIN users e ON a.evaluator_id = e.id
            ORDER BY a.id DESC
            `
        );

        return res.status(200).json({
            status: 'success',
            message: 'ดึงข้อมูลการมอบหมายสำเร็จ',
            data: {
                assignments: rows
            }
        });
    } catch (err) {
        console.error('getAssignments Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};

export async function getMyAssignments(req, res) {
    try {
        const [rows] = await db.execute(
            `
            SELECT a.id, a.round_id, a.assessee_id, a.evaluator_id, a.committee_role, a.status,
                r.title AS round_title,
                u.full_name AS assessee_name,
                u.department AS assessee_department
            FROM evaluator_assignments a
            JOIN evaluation_rounds r ON a.round_id = r.id
            JOIN users u ON a.assessee_id = u.id
            WHERE a.evaluator_id = ?
            ORDER BY a.id DESC
            `,
            [req.user.id]
        );

        return res.status(200).json({
            status: 'success',
            message: 'ดึงข้อมูลงานที่ได้รับมอบหมายสำเร็จ',
            data: {
                assignments: rows
            }
        });
    } catch (err) {
        console.error('getMyAssignments Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};


export async function createAssignment(req, res) {
    const { round_id, assessee_id, evaluator_id, committee_role } = req.body;

    if (!round_id || !assessee_id || !evaluator_id) {
        return res.status(400).json({
            status: 'error',
            message: 'ป้อน round_id, assessee_id, evaluator_id',
            data: null
        });
    }

    if (Number(assessee_id) === Number(evaluator_id)) {
        return res.status(400).json({
            status: 'error',
            message: 'ไม่สามารถมอบหมายให้ประเมินตนเองได้',
            data: null
        });
    }

    const role = committee_role || 'member';

    if (!['chair', 'member'].includes(role)) {
        return res.status(400).json({
            status: 'error',
            message: 'committee_role ต้องเป็น chair หรือ member',
            data: null
        });
    }

    const conn = await db.getConnection();

    try {
        const [round] = await conn.execute(
            'SELECT id FROM evaluation_rounds WHERE id = ?',
            [round_id]
        );

        if (round.length === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบรอบประเมิน',
                data: null
            });
        }

        const [assessee] = await conn.execute(
            'SELECT id FROM users WHERE id = ?',
            [assessee_id]
        );

        if (assessee.length === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบผู้รับการประเมิน',
                data: null
            });
        }

        const [evaluator] = await conn.execute(
            'SELECT id FROM users WHERE id = ?',
            [evaluator_id]
        );

        if (evaluator.length === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบผู้ประเมิน',
                data: null
            });
        }

        const [rows] = await conn.execute(
            'SELECT id FROM evaluator_assignments WHERE round_id = ? AND assessee_id = ? AND evaluator_id = ?',
            [round_id, assessee_id, evaluator_id]
        );

        if (rows.length > 0) {
            return res.status(400).json({
                status: 'error',
                message: 'มอบหมายซ้ำ',
                data: null
            });
        }

        await conn.beginTransaction();

        const [result] = await conn.execute(
            'INSERT INTO evaluator_assignments (round_id, assessee_id, evaluator_id, committee_role, status) VALUES (?, ?, ?, ?, ?)',
            [round_id, assessee_id, evaluator_id, role, 'pending']
        );

        await conn.execute(
            'INSERT INTO assessments (round_id, assessee_id, evaluator_id, assignment_id, status) VALUES (?, ?, ?, ?, ?)',
            [round_id, assessee_id, evaluator_id, result.insertId, 'draft']
        );

        await conn.commit();

        return res.status(201).json({
            status: 'success',
            message: 'มอบหมายผู้ประเมินสำเร็จ',
            data: {
                assignment: {
                    id: result.insertId,
                    round_id: Number(round_id),
                    assessee_id: Number(assessee_id),
                    evaluator_id: Number(evaluator_id),
                    committee_role: role,
                    status: 'pending'
                }
            }
        });
    } catch (err) {
        await conn.rollback();

        console.error('createAssignment Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    } finally {
        conn.release();
    }
};

export async function deleteAssignment(req, res) {
    const { id } = req.params;

    try {
        const [result] = await db.execute(
            'DELETE FROM evaluator_assignments WHERE id = ?',
            [id]
        );

        if (result.affectedRows === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบการมอบหมาย',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: 'ยกเลิกการมอบหมายสำเร็จ',
            data: null
        });
    } catch (err) {
        console.error('deleteAssignment Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};
