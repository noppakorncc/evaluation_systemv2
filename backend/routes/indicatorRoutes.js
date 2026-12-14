import { Router } from "express";
import { auth } from "../middleware/authMiddleware.js";
import { authorize } from "../middleware/roleMiddleware.js";
import {
    getIndicators,
    createIndicator,
    updateIndicator,
    deleteIndicator
} from '../controllers/indicatorController.js';

const router = Router();

router.get('/', auth, getIndicators);
router.post('/', auth, authorize('admin', 'hr'), createIndicator);
router.put('/:id', auth, authorize('admin', 'hr'), updateIndicator);
router.delete('/:id', auth, authorize('admin', 'hr'), deleteIndicator)

export default router;