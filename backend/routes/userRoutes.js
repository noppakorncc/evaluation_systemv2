import { Router } from 'express';
import { auth } from '../middleware/authMiddleware.js';
import { authorize } from '../middleware/roleMiddleware.js';
import {
    getUsers,
    createUser,
    updateUser,
    deleteUser
} from '../controllers/userController.js';

const router = Router();

router.get('/', auth, authorize('admin', 'hr'), getUsers);
router.post('/', auth, authorize('admin', 'hr'), createUser);
router.put('/:id', auth, authorize('admin', 'hr'), updateUser);
router.delete('/:id', auth, authorize('admin', 'hr'), deleteUser);

export default router;