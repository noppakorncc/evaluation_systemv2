import db from '../config/db.js';


export async function getRounds(req, res) {
    try {
        const [rows] = await db.execute(
            'SELECT * FROM evaluation_rounds ORDER BY id DESC'
        );

        return res.status(200).json({
            status: 'success',
            message: 'ดึงข้อมูลรอบประเมินสำเร็จ',
            data: {
                rounds: rows
            }
        });

    } catch (err) {
        console.error('getRounds Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
}

export async function createRound(req, res) {
    const { title, start_date, end_date } = req.body;

    if (!title || !start_date || !end_date) {
        return res.status(400).json({
            status: 'error',
            message: 'ป้อนข้อมูลให้ครบ',
            data: null
        });
    }

    if (start_date > end_date) {
        return res.status(400).json({
            status: 'error',
            message: 'start_date ต้องไม่มากกว่า end_date',
            data: null
        });
    }

    try {
        const [result] = await db.execute(
            'INSERT INTO evaluation_rounds (title, start_date, end_date, is_open) VALUES (?, ?, ?, 0)',
            [title, start_date, end_date]
        );

        return res.status(201).json({
            status: 'success',
            message: 'สร้างรอบประเมินสำเร็จ',
            data: {
                round: {
                    id: result.insertId,
                    title: title,
                    start_date: start_date,
                    end_date: end_date,
                    is_open: 0
                }
            }
        });
    } catch (err) {
        console.error('createRound Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};

export async function updateRound(req, res) {
    const { title, start_date, end_date } = req.body;

    if (!title || !start_date || !end_date) {
        return res.status(400).json({
            status: 'error',
            message: 'กรอกข้อมูลให้ครบ',
            data: null
        });
    }

    if (start_date > end_date) {
        return res.status(400).json({
            status: 'error',
            message: 'start_date ต้องไม่มากกว่า end_date',
            data: null
        });
    }

    try {
        const [result] = await db.execute(
            'UPDATE evaluation_rounds SET title = ?, start_date = ?, end_date = ? WHERE id = ?',
            [title, start_date, end_date, req.params.id]
        );

        if (result.affectedRows === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบรอบประเมิน',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: 'แก้ไขรอบประเมินสำเร็จ',
            data: {
                round: {
                    id: Number(req.params.id),
                    title: title,
                    start_date: start_date,
                    end_date: end_date
                }
            }
        });
    } catch (err) {
        console.error('updateRound Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};


export async function openRound(req, res) {
    const { id } = req.params;
    const isOpen = Number(req.body.is_open);

    if (isOpen !== 0 && isOpen !== 1) {
        return res.status(400).json({
            status: 'error',
            message: 'is_open ต้องเป็น 0 หรือ 1',
            data: null
        });
    }

    try {
        const [result] = await db.execute(
            'UPDATE evaluation_rounds SET is_open = ? WHERE id = ?',
            [isOpen, id]
        );

        if (result.affectedRows === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบรอบประเมิน',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: isOpen === 1 ? 'เปิดรอบประเมินสำเร็จ' : 'ปิดรอบประเมินสำเร็จ',
            data: {
                round: {
                    id: Number(id),
                    is_open: isOpen
                }
            }
        });
    } catch (err) {
        console.error('openRound Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};

export async function deleteRound(req, res) {
    const { id } = req.params;

    try {
        const [result] = await db.execute(
            'DELETE FROM evaluation_rounds WHERE id = ?',
            [id]
        );

        if (result.affectedRows === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบรอบประเมิน',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: 'ลบรอบประเมินสำเร็จ',
            data: null
        });
    } catch (err) {
        console.error('deleteRound Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};
