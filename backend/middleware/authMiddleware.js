import jwt from 'jsonwebtoken';

export function auth(req, res, next) {
    const header = req.headers['authorization'];

    if (!header || !header.startsWith('Bearer ')) {
        return res.status(401).json({
            status: 'error',
            message: 'Login required',
            data: null
        });
    }

    const token = header.slice(7).trim();

    try {
        req.user = jwt.verify(token, process.env.JWT_SECRET);
        next();
    } catch (err) {
        return res.status(401).json({
            status: 'error',
            message: 'Invalid or token expired',
            data: null
        });
    }
}
