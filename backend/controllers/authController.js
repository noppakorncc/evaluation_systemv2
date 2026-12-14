import db from '../config/db.js';
import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';

export async function register(req, res) {
    const { email, password, full_name, department } = req.body;

    if (!email || !password || !full_name || !department) {
        return res.status(400).json({
            status: 'error',
            message: 'ป้อนข้อมูลให้ครบ',
            data: null
        });
    }

    try {
        const passwordHash = await bcrypt.hash(password, 10);
        const [result] = await db.execute(
            'INSERT INTO users (email, password_hash, full_name, department, role) VALUES (?, ?, ?, ?, ?)',
            [email, passwordHash, full_name, department, 'assessee']
        );

        return res.status(201).json({
            status: 'success',
            message: 'สร้างบัญชีสำเร็จ',
            data: {
                user: {
                    id: result.insertId,
                    email: email,
                    full_name: full_name,
                    department: department,
                    role: 'assessee'
                }
            }
        });

    } catch (err) {
        console.error('register Error: ', err.code || err.message);

        if (err.code === 'ER_DUP_ENTRY') {
            return res.status(409).json({
                status: 'error',
                message: 'ผู้ใช้มีอยู่แล้ว',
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


export async function login(req, res) {
    const { email, password } = req.body;

    if (!email || !password) {
        return res.status(400).json({
            status: 'error',
            message: 'กรอกข้อมูลให้ครบ',
            data: null
        });
    }

    try {
        const [rows] = await db.execute(
            'SELECT id, email, password_hash, full_name, department, role FROM users WHERE email = ?',
            [email]
        );

        if (rows.length === 0) {
            return res.status(401).json({
                status: 'error',
                message: 'อีเมลหรือรหัสผ่านไม่ถูกต้อง',
                data: null
            });
        }

        const user = rows[0];
        const isValid = await bcrypt.compare(password, user.password_hash);

        if (!isValid) {
            return res.status(401).json({
                status: 'error',
                message: 'อีเมลหรือรหัสผ่านไม่ถูกต้อง',
                data: null
            });
        }

        const token = jwt.sign(
            {
                id: user.id,
                email: user.email,
                role: user.role
            },
            process.env.JWT_SECRET,
            { expiresIn: '24h' }
        );

        return res.status(200).json({
            status: 'success',
            message: 'เข้าสู่ระบบสำเร็จ',
            data: {
                user: {
                    id: user.id,
                    email: user.email,
                    full_name: user.full_name,
                    department: user.department,
                    role: user.role
                },
                jwt_token: {
                    token: token
                }
            }
        });

    } catch (err) {
        console.error('Login Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};


export async function updateProfile(req, res) {
    const { full_name, department } = req.body;

    if (!full_name || !department) {
        return res.status(400).json({
            status: 'error',
            message: 'ป้อนข้อมูลให้ครบ',
            data: null
        });
    }

    try {
        const [result] = await db.execute(
            'UPDATE users SET full_name = ?, department = ? WHERE id = ?',
            [full_name, department, req.user.id]
        );

        if (result.affectedRows === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบผู้ใช้',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: 'แก้ไขข้อมูลสำเร็จ',
            data: {
                user: {
                    id: Number(req.user.id),
                    full_name: full_name,
                    department: department
                }
            }
        });
    } catch (err) {
        console.error('updateProfile Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
};


export async function getMe(req, res) {
    try {
        const [rows] = await db.execute(
            'SELECT id, email, full_name, department, role FROM users WHERE id = ?',
            [req.user.id]
        );

        if (rows.length === 0) {
            return res.status(404).json({
                status: 'error',
                message: 'ไม่พบผู้ใช้',
                data: null
            });
        }

        return res.status(200).json({
            status: 'success',
            message: 'ดึงข้อมูลสำเร็จ',
            data: {
                user: rows[0]
            }
        });
    } catch (err) {
        console.error('getMe Error: ', err.code || err.message);

        return res.status(500).json({
            status: 'error',
            message: 'Internal Server Error',
            data: null
        });
    }
}
