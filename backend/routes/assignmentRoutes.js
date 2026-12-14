import { Router } from 'express';
import { auth } from '../middleware/authMiddleware.js';
import { authorize } from '../middleware/roleMiddleware.js';
import {
    getAssignments,
    getMyAssignments,
    createAssignment,
    deleteAssignment
} from '../controllers/assignmentController.js';

const router = Router();

router.get('/', auth, authorize('admin', 'hr', 'chair'), getAssignments);
router.get('/my', auth, authorize('evaluator'), getMyAssignments);
router.post('/', auth, authorize('admin', 'hr'), createAssignment);
router.delete('/:id', auth, authorize('admin', 'hr'), deleteAssignment);

export default router;
