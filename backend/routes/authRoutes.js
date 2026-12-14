import { Router } from 'express';
import { auth } from '../middleware/authMiddleware.js';
import {
    register,
    login,
    updateProfile,
    getMe
} from '../controllers/authController.js';

const router = Router();

router.post('/register', register);
router.post('/login', login);
router.put('/profile', auth, updateProfile);
router.get('/me', auth, getMe);

export default router;