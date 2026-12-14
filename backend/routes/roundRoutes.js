import { Router } from "express";
import { auth } from "../middleware/authMiddleware.js";
import { authorize } from "../middleware/roleMiddleware.js";
import {
    getRounds,
    createRound,
    updateRound,
    openRound,
    deleteRound
} from '../controllers/roundController.js';

const router = Router();

router.get('/', auth, getRounds);
router.post('/', auth, authorize('admin', 'hr'), createRound);
router.put('/:id', auth, authorize('admin', 'hr'), updateRound);
router.patch('/:id/open', auth, authorize('admin', 'hr'), openRound);
router.delete('/:id', auth, authorize('admin', 'hr'), deleteRound);

export default router;