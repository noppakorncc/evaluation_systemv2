import db from '../config/db.js';

export async function getTopics(req, res) {
    const { round_id } = req.query;

    try {
        const [rows] = round_id
            ? await db.execute(
                'SELECT id, round_id, title, description FROM evaluation_topics WHERE round_id = ? ORDER BY id',
                [round_id]
            )
            : await db.execute(
                'SELECT id, round_id, title, description FROM evaluation_topics ORDER BY id'
            );

        return res.status(200).json({
            status: 'success',
            message: 'ดึงข้อมูลหัวข้อสำเร็จ',
            data: {
                topics: rows
            }
        });
    } catch (err) {
        console.error('getTopics Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};

export async function createTopic(req, res) {
    const { round_id, title, description } = req.body;

    if (!round_id || !title) {
        return res.status(400).json({
            status: 'error',
            message: 'กรอก round_id, title',
            data: null
        });
    }

    try {
        const [round] = await db.execute(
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

        const [result] = await db.execute(
            'INSERT INTO evaluation_topics (round_id, title, description) VALUES (?, ?, ?)',
            [round_id, title, description || null]
        );

        return res.status(201).json({
            status: 'success',
            message: 'สร้างหัวข้อประเมินสำเร็จ',
            data: {
                topic: {
                    id: result.insertId,
                    round_id: Number(round_id),
                    title: title,
                    description: description || null
                }
            }
        });
    } catch (err) {
        console.error('createTopic Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};

export async function updateTopic(req, res) {
    const { title, description } = req.body;

    if (!title) {
        return res.status(400).json({
            status: 'error',
            message: 'ป้อน title',
            data: null
        });
    }

    try {
        const [result] = await db.execute(
            'UPDATE evaluation_topics SET title = ?, description = ? WHERE id = ?',
            [title, description || null, req.params.id]
        );

        if (result.affectedRows === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบหัวข้อการประเมิน',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: 'แก้ไขหัวข้อการประเมินสำเร็จ',
            data: {
                topic: {
                    id: Number(req.params.id),
                    title: title,
                    description: description || null
                }
            }
        });
    } catch (err) {
        console.error('updateTopic Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};

export async function deleteTopic(req, res) {
    const { id } = req.params;

    try {
        const [result] = await db.execute(
            'DELETE FROM evaluation_topics WHERE id = ?',
            [id]
        );

        if (result.affectedRows === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบหัวข้อการประเมิน',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: 'ลบหัวข้อการประเมินสำเร็จ',
            data: null
        });
    } catch (err) {
        console.error('deleteTopic Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};
