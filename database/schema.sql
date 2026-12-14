-- database/schema.sql
-- ระบบประเมินบุคลากร (Personnel Evaluation System)
-- 7 ตาราง: ผู้ใช้, รอบ, หัวข้อ, ตัวชี้วัด, การมอบหมาย, แบบประเมิน, คะแนน

CREATE DATABASE IF NOT EXISTS testx
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE testx;

SET NAMES utf8mb4;

DROP TABLE IF EXISTS assessment_scores;
DROP TABLE IF EXISTS assessments;
DROP TABLE IF EXISTS evaluator_assignments;
DROP TABLE IF EXISTS evaluation_indicators;
DROP TABLE IF EXISTS evaluation_topics;
DROP TABLE IF EXISTS evaluation_rounds;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    department VARCHAR(150) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'assessee'
);

CREATE TABLE evaluation_rounds (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    is_open TINYINT(1) NOT NULL DEFAULT 0
);

CREATE TABLE evaluation_topics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    round_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    FOREIGN KEY (round_id) REFERENCES evaluation_rounds(id) ON DELETE CASCADE
);

CREATE TABLE evaluation_indicators (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    max_score DECIMAL(5,2) NOT NULL,
    weight DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    scale_type VARCHAR(20) NOT NULL DEFAULT 'scale4',
    level1_desc VARCHAR(255),
    level2_desc VARCHAR(255),
    level3_desc VARCHAR(255),
    level4_desc VARCHAR(255),
    required_evidence TEXT,
    FOREIGN KEY (topic_id) REFERENCES evaluation_topics(id) ON DELETE CASCADE
);

CREATE TABLE evaluator_assignments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    round_id INT NOT NULL,
    assessee_id INT NOT NULL,
    evaluator_id INT NOT NULL,
    committee_role VARCHAR(20) NOT NULL DEFAULT 'member',
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    FOREIGN KEY (round_id) REFERENCES evaluation_rounds(id) ON DELETE CASCADE,
    FOREIGN KEY (assessee_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (evaluator_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_assignment (round_id, assessee_id, evaluator_id)
);

CREATE TABLE assessments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    round_id INT NOT NULL,
    assessee_id INT NOT NULL,
    evaluator_id INT NULL,
    assignment_id INT NULL UNIQUE,
    status VARCHAR(20) NOT NULL DEFAULT 'draft',
    total_score DECIMAL(6,2),
    submitted_at DATETIME,
    FOREIGN KEY (round_id) REFERENCES evaluation_rounds(id) ON DELETE CASCADE,
    FOREIGN KEY (assessee_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (evaluator_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (assignment_id) REFERENCES evaluator_assignments(id) ON DELETE CASCADE
);

CREATE TABLE assessment_scores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    assessment_id INT NOT NULL,
    indicator_id INT NOT NULL,
    score DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    comment TEXT,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
    FOREIGN KEY (indicator_id) REFERENCES evaluation_indicators(id) ON DELETE CASCADE,
    UNIQUE KEY unique_score (assessment_id, indicator_id)
);
