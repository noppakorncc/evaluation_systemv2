import { Router } from 'express';
import { auth } from '../middleware/authMiddleware.js';
import { authorize } from '../middleware/roleMiddleware.js';
import {
    getAssignedAssessments,
    getAssessment,
    saveScore,
    submitAssessment
} from '../controllers/assessmentController.js';

const router = Router();

router.get('/assigned', auth, authorize('evaluator'), getAssignedAssessments);
router.get('/:id', auth, getAssessment);
router.post('/:id/score', auth, authorize('evaluator'), saveScore);
router.put('/:id/score', auth, authorize('evaluator'), saveScore);
router.post('/:id/submit', auth, authorize('evaluator'), submitAssessment);

export default router;
