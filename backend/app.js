import express from 'express';
import cors from 'cors';

import authRoutes from './routes/authRoutes.js';
import userRoutes from './routes/userRoutes.js';
import roundRoutes from './routes/roundRoutes.js';
import topicRoutes from './routes/topicRoutes.js';
import indicatorRoutes from './routes/indicatorRoutes.js';
import assignmentRoutes from './routes/assignmentRoutes.js';
import assessmentRoutes from './routes/assessmentRoutes.js';

const app = express();
app.use(express.json());
app.use(cors());

app.get('/', (req, res) => {
    return res.status(200).json({
        status: 'success',
        message: 'Server is running',
        data: {
            uptime: process.uptime(),
            timestamp: new Date().toISOString()
        }
    });
});

app.use('/api/auth', authRoutes);
app.use('/api/users', userRoutes);
app.use('/api/rounds', roundRoutes);
app.use('/api/topics', topicRoutes);
app.use('/api/indicators', indicatorRoutes);
app.use('/api/assignments', assignmentRoutes);
app.use('/api/assessments', assessmentRoutes);

app.use((req, res) => {
    return res.status(404).json({
        status: 'error',
        message: 'Route Not Found',
        data: null
    });
});

app.use((err, req, res, next) => {
    console.error('Unhandled Error: ', err.message);

    return res.status(500).json({
        status: 'error',
        message: 'Internal Server Error',
        data: null
    });
});

export default app;
