import { Router } from "express";
import { auth } from "../middleware/authMiddleware.js";
import { authorize } from "../middleware/roleMiddleware.js";
import {
    getTopics,
    createTopic,
    updateTopic,
    deleteTopic
} from '../controllers/topicController.js';

const router = Router();

router.get('/', auth, getTopics);

router.post('/', auth, authorize('admin', 'hr'), createTopic);
router.put('/:id', auth, authorize('admin', 'hr'), updateTopic);
router.delete('/:id', auth, authorize('admin', 'hr'), deleteTopic);

export default router;