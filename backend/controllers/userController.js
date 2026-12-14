import db from '../config/db.js';
import bcrypt from 'bcryptjs';

const ROLES = ['admin', 'hr', 'assessee', 'evaluator', 'chair'];

export async function getUsers(req, res) {
    try {
        const [rows] = await db.execute(
            'SELECT id, email, full_name, department, role FROM users ORDER BY id'
        );

        return res.status(200).json({
            status: 'success',
            message: 'ดึงข้อมูลสำเร็จ',
            data: {
                users: rows
            }
        });
    } catch (err) {
        console.error('getUsers Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};


export async function createUser(req, res) {
    const { email, password, full_name, department, role } = req.body;

    if (!email || !password || !full_name || !department || !role) {
        return res.status(400).json({
            status: 'error',
            message: 'กรอกข้อมูลให้ครบ',
            data: null
        });
    }

    if (!ROLES.includes(role)) {
        return res.status(400).json({
            status: 'error',
            message: 'role ไม่ถูกต้อง',
            data: null
        });
    }

    try {
        const passwordHash = await bcrypt.hash(password, 10);
        const [result] = await db.execute(
            'INSERT INTO users (email, password_hash, full_name, department, role) VALUES (?, ?, ?, ?, ?)',
            [email, passwordHash, full_name, department, role]
        );

        return res.status(201).json({
            status: 'success',
            message: 'สร้างบุคลากรสำเร็จ',
            data: {
                user: {
                    id: result.insertId,
                    email: email,
                    full_name: full_name,
                    department: department,
                    role: role
                }
            }
        });
    } catch (err) {
        console.error('createUser Error: ', err.code || err.message);

        if (err.code === 'ER_DUP_ENTRY') {
            return res.status(409).json({
                status: 'error',
                message: 'บุคลากรมีอยู่แล้ว',
                data: null
            });
        }

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};


export async function updateUser(req, res) {
    const { department, role } = req.body;

    if (!department || !role) {
        return res.status(400).json({
            status: 'error',
            message: 'กรอกข้อมูลให้ครบ',
            data: null
        });
    }

    if (!ROLES.includes(role)) {
        return res.status(400).json({
            status: 'error',
            message: 'role ไม่ถูกต้อง',
            data: null
        });
    }

    try {
        const [result] = await db.execute(
            'UPDATE users SET department = ?, role = ? WHERE id = ?',
            [department, role, req.params.id]
        );

        if (result.affectedRows === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบบุคลากร',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: 'แก้ไขข้อมูลบุคลากรสำเร็จ',
            data: {
                user: {
                    id: Number(req.params.id),
                    department: department,
                    role: role
                }
            }
        });
    } catch (err) {
        console.error('updateUser Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};


export async function deleteUser(req, res) {
    if (Number(req.params.id) === Number(req.user.id)) {
        return res.status(400).json({
            status: 'error',
            message: 'ไม่สามารถลบตัวเองได้',
            data: null
        });
    }

    try {
        const [result] = await db.execute(
            'DELETE FROM users WHERE id = ?',
            [req.params.id]
        );

        if (result.affectedRows === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบบุคลากร',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: 'ลบบุคลากรสำเร็จ',
            data: null
        });
    } catch (err) {
        console.error('deleteUser Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
}
