CREATE DATABASE phoenix_gym_db;
SHOW DATABASES;
USE phoenix_gym_db;
SHOW TABLES;
-- =========================================================
-- PART 2: CREATE 11 APPLICATION TABLES
-- =========================================================

-- 1. USER PROFILE
CREATE TABLE gym_userprofile (
    profile_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    role ENUM('admin', 'trainer', 'member')
        NOT NULL DEFAULT 'member',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_userprofile_authuser
        FOREIGN KEY (user_id) REFERENCES auth_user(id)
);

-- 2. MEMBER PROFILE
CREATE TABLE gym_memberprofile (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    profile_id INT NOT NULL UNIQUE,
    phone VARCHAR(15) NOT NULL UNIQUE,
    date_of_birth DATE NOT NULL,
    fitness_goal VARCHAR(100) NOT NULL,
    wants_to_be_trainer BOOLEAN NOT NULL DEFAULT FALSE,
    joined_on DATE NOT NULL,
    CONSTRAINT fk_memberprofile_userprofile
        FOREIGN KEY (profile_id) REFERENCES gym_userprofile(profile_id)
);

-- 3. TRAINER PROFILE
CREATE TABLE gym_trainerprofile (
    trainer_id INT AUTO_INCREMENT PRIMARY KEY,
    profile_id INT NOT NULL UNIQUE,
    specialization VARCHAR(100) NOT NULL,
    certification VARCHAR(150) NOT NULL,
    experience_years INT NOT NULL DEFAULT 0,
    CONSTRAINT fk_trainerprofile_userprofile
        FOREIGN KEY (profile_id) REFERENCES gym_userprofile(profile_id),
    CONSTRAINT chk_trainer_experience
        CHECK (experience_years >= 0)
);

-- 4. MEMBERSHIP PLAN
CREATE TABLE gym_membershipplan (
    plan_id INT AUTO_INCREMENT PRIMARY KEY,
    plan_name VARCHAR(100) NOT NULL UNIQUE,
    price DECIMAL(10,2) NOT NULL,
    duration_months INT NOT NULL DEFAULT 1,
    description VARCHAR(255),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_plan_price CHECK (price > 0),
    CONSTRAINT chk_plan_duration CHECK (duration_months > 0)
);

-- 5. SUBSCRIPTION
CREATE TABLE gym_subscription (
    subscription_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    plan_id INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status ENUM('active', 'expired', 'cancelled')
        NOT NULL DEFAULT 'active',
    CONSTRAINT fk_subscription_member
        FOREIGN KEY (member_id) REFERENCES gym_memberprofile(member_id),
    CONSTRAINT fk_subscription_plan
        FOREIGN KEY (plan_id) REFERENCES gym_membershipplan(plan_id),
    CONSTRAINT chk_subscription_dates
        CHECK (end_date >= start_date)
);

-- 6. TRAINER APPLICATION
CREATE TABLE gym_trainerapplication (
    application_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    current_stage VARCHAR(100) NOT NULL DEFAULT 'Application Submitted',
    status ENUM('pending', 'in_progress', 'approved', 'rejected')
        NOT NULL DEFAULT 'pending',
    progress_percentage INT NOT NULL DEFAULT 0,
    certification_details VARCHAR(255),
    admin_remarks VARCHAR(255),
    applied_on DATE NOT NULL,
    CONSTRAINT fk_application_member
        FOREIGN KEY (member_id) REFERENCES gym_memberprofile(member_id),
    CONSTRAINT chk_application_progress
        CHECK (progress_percentage BETWEEN 0 AND 100)
);

-- 7. PROGRESS RECORD
CREATE TABLE gym_progressrecord (
    progress_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    record_date DATE NOT NULL,
    weight DECIMAL(5,2) NOT NULL,
    body_fat DECIMAL(5,2),
    remarks VARCHAR(255),
    CONSTRAINT fk_progress_member
        FOREIGN KEY (member_id) REFERENCES gym_memberprofile(member_id),
    CONSTRAINT chk_progress_weight CHECK (weight > 0),
    CONSTRAINT chk_progress_bodyfat
        CHECK (body_fat IS NULL OR body_fat BETWEEN 0 AND 100)
);

-- 8. WORKOUT PLAN
CREATE TABLE gym_workoutplan (
    workout_id INT AUTO_INCREMENT PRIMARY KEY,
    trainer_id INT NOT NULL,
    member_id INT NOT NULL,
    workout_name VARCHAR(100) NOT NULL UNIQUE,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    notes VARCHAR(255),
    CONSTRAINT fk_workout_trainer
        FOREIGN KEY (trainer_id) REFERENCES gym_trainerprofile(trainer_id),
    CONSTRAINT fk_workout_member
        FOREIGN KEY (member_id) REFERENCES gym_memberprofile(member_id),
    CONSTRAINT chk_workout_dates
        CHECK (end_date >= start_date)
);

-- 9. EXERCISE
CREATE TABLE gym_exercise (
    exercise_id INT AUTO_INCREMENT PRIMARY KEY,
    exercise_name VARCHAR(100) NOT NULL UNIQUE,
    muscle_group VARCHAR(100) NOT NULL,
    difficulty ENUM('beginner', 'intermediate', 'advanced') NOT NULL
);

-- 10. WORKOUT EXERCISE: JUNCTION TABLE FOR M:N
CREATE TABLE gym_workoutexercise (
    workout_exercise_id INT AUTO_INCREMENT PRIMARY KEY,
    workout_id INT NOT NULL,
    exercise_id INT NOT NULL,
    sets INT NOT NULL DEFAULT 3,
    repetitions INT NOT NULL DEFAULT 10,
    CONSTRAINT fk_workoutexercise_workout
        FOREIGN KEY (workout_id) REFERENCES gym_workoutplan(workout_id),
    CONSTRAINT fk_workoutexercise_exercise
        FOREIGN KEY (exercise_id) REFERENCES gym_exercise(exercise_id),
    CONSTRAINT uq_workout_exercise UNIQUE (workout_id, exercise_id),
    CONSTRAINT chk_exercise_sets CHECK (sets > 0),
    CONSTRAINT chk_exercise_repetitions CHECK (repetitions > 0)
);

-- 11. ATTENDANCE
CREATE TABLE gym_attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    attendance_date DATE NOT NULL,
    status ENUM('present', 'absent', 'late')
        NOT NULL DEFAULT 'present',
    CONSTRAINT fk_attendance_member
        FOREIGN KEY (member_id) REFERENCES gym_memberprofile(member_id),
    CONSTRAINT uq_member_attendance
        UNIQUE (member_id, attendance_date)
);


-- =========================================================
-- PART 3: INSERT 20 SAMPLE DJANGO USERS
-- 10 MEMBERS + 10 TRAINERS
-- Password is set securely in Django after this SQL runs.
-- =========================================================

INSERT INTO auth_user
(password, last_login, is_superuser, username, first_name,
 last_name, email, is_staff, is_active, date_joined)
VALUES
('!', NULL, 0, 'phoenix_member01', 'Aarav', 'Sharma', 'member01@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_member02', 'Priya', 'Verma', 'member02@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_member03', 'Rahul', 'Das', 'member03@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_member04', 'Ananya', 'Roy', 'member04@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_member05', 'Arjun', 'Patel', 'member05@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_member06', 'Sneha', 'Gupta', 'member06@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_member07', 'Rohan', 'Singh', 'member07@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_member08', 'Meera', 'Nair', 'member08@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_member09', 'Kabir', 'Khan', 'member09@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_member10', 'Ishita', 'Sen', 'member10@example.com', 0, 1, NOW()),

('!', NULL, 0, 'phoenix_trainer01', 'Vikram', 'Rao', 'trainer01@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_trainer02', 'Neha', 'Kapoor', 'trainer02@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_trainer03', 'Karan', 'Mehta', 'trainer03@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_trainer04', 'Pooja', 'Iyer', 'trainer04@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_trainer05', 'Aditya', 'Bose', 'trainer05@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_trainer06', 'Riya', 'Malhotra', 'trainer06@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_trainer07', 'Dev', 'Chatterjee', 'trainer07@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_trainer08', 'Simran', 'Kaur', 'trainer08@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_trainer09', 'Manav', 'Joshi', 'trainer09@example.com', 0, 1, NOW()),
('!', NULL, 0, 'phoenix_trainer10', 'Tara', 'Das', 'trainer10@example.com', 0, 1, NOW());


-- =========================================================
-- PART 4: INSERT USER PROFILES
-- =========================================================

INSERT INTO gym_userprofile (user_id, role)
SELECT id,
       CASE
           WHEN username LIKE 'phoenix_member%' THEN 'member'
           ELSE 'trainer'
       END
FROM auth_user
WHERE username LIKE 'phoenix_member%'
   OR username LIKE 'phoenix_trainer%';


-- =========================================================
-- PART 5: INSERT 10 MEMBER PROFILES
-- =========================================================

INSERT INTO gym_memberprofile
(profile_id, phone, date_of_birth, fitness_goal,
 wants_to_be_trainer, joined_on)
SELECT p.profile_id, v.phone, v.dob, v.goal, v.wants, v.joined
FROM (
    SELECT 'phoenix_member01' AS username, '9876500001' AS phone, '2002-01-15' AS dob, 'Weight Loss' AS goal, 0 AS wants, '2026-01-01' AS joined
    UNION ALL SELECT 'phoenix_member02', '9876500002', '2001-04-20', 'Muscle Building', 1, '2026-01-02'
    UNION ALL SELECT 'phoenix_member03', '9876500003', '2003-06-10', 'Fitness', 0, '2026-01-03'
    UNION ALL SELECT 'phoenix_member04', '9876500004', '2002-08-12', 'Strength Training', 1, '2026-01-04'
    UNION ALL SELECT 'phoenix_member05', '9876500005', '2000-11-25', 'Weight Gain', 0, '2026-01-05'
    UNION ALL SELECT 'phoenix_member06', '9876500006', '2001-02-18', 'Flexibility', 0, '2026-01-06'
    UNION ALL SELECT 'phoenix_member07', '9876500007', '2003-09-09', 'Weight Loss', 1, '2026-01-07'
    UNION ALL SELECT 'phoenix_member08', '9876500008', '2002-12-05', 'Muscle Building', 0, '2026-01-08'
    UNION ALL SELECT 'phoenix_member09', '9876500009', '2001-07-14', 'General Fitness', 0, '2026-01-09'
    UNION ALL SELECT 'phoenix_member10', '9876500010', '2000-03-22', 'Strength Training', 1, '2026-01-10'
) AS v
JOIN auth_user u ON u.username = v.username
JOIN gym_userprofile p ON p.user_id = u.id;


-- =========================================================
-- PART 6: INSERT 10 TRAINER PROFILES
-- =========================================================

INSERT INTO gym_trainerprofile
(profile_id, specialization, certification, experience_years)
SELECT p.profile_id, v.specialization, v.certification, v.experience
FROM (
    SELECT 'phoenix_trainer01' AS username, 'Weight Training' AS specialization, 'ACE Certified' AS certification, 5 AS experience
    UNION ALL SELECT 'phoenix_trainer02', 'Yoga', 'Yoga Alliance', 4
    UNION ALL SELECT 'phoenix_trainer03', 'Cardio', 'NASM Certified', 3
    UNION ALL SELECT 'phoenix_trainer04', 'Zumba', 'ZIN Certified', 4
    UNION ALL SELECT 'phoenix_trainer05', 'Strength Training', 'ISSA Certified', 6
    UNION ALL SELECT 'phoenix_trainer06', 'Nutrition', 'Precision Nutrition', 3
    UNION ALL SELECT 'phoenix_trainer07', 'Cross Training', 'ACE Certified', 5
    UNION ALL SELECT 'phoenix_trainer08', 'Personal Training', 'NASM Certified', 7
    UNION ALL SELECT 'phoenix_trainer09', 'Flexibility', 'Yoga Alliance', 2
    UNION ALL SELECT 'phoenix_trainer10', 'Functional Training', 'ISSA Certified', 4
) AS v
JOIN auth_user u ON u.username = v.username
JOIN gym_userprofile p ON p.user_id = u.id;


-- =========================================================
-- PART 7: INSERT 10 MEMBERSHIP PLANS
-- =========================================================

INSERT INTO gym_membershipplan
(plan_name, price, duration_months, description, is_active)
VALUES
('Basic Training', 1000.00, 1, 'Basic training and yoga without personal trainer', TRUE),
('Advanced Training', 2500.00, 1, 'Advanced training with trainer, diet chart, yoga and zumba', TRUE),
('Personal Trainer', 4500.00, 1, 'Personal trainer, diet chart, weight training, yoga, zumba and sauna', TRUE),
('Quarterly Basic', 2800.00, 3, 'Basic gym access for three months', TRUE),
('Quarterly Advanced', 7000.00, 3, 'Advanced gym access for three months', TRUE),
('Half Year Basic', 5400.00, 6, 'Basic gym access for six months', TRUE),
('Half Year Advanced', 13500.00, 6, 'Advanced gym access for six months', TRUE),
('Annual Basic', 10000.00, 12, 'Basic gym access for one year', TRUE),
('Annual Advanced', 25000.00, 12, 'Advanced gym access for one year', TRUE),
('Annual Personal', 45000.00, 12, 'Annual personal training package', TRUE);


-- =========================================================
-- PART 8: INSERT 10 SUBSCRIPTIONS
-- Member 1 has two subscriptions.
-- Member 10 has no subscription for LEFT JOIN demonstration.
-- =========================================================

INSERT INTO gym_subscription
(member_id, plan_id, start_date, end_date, status)
SELECT m.member_id, p.plan_id, v.start_date, v.end_date, v.status
FROM (
    SELECT 'phoenix_member01' AS username, 'Basic Training' AS plan_name, '2026-01-01' AS start_date, '2026-01-31' AS end_date, 'expired' AS status
    UNION ALL SELECT 'phoenix_member01', 'Advanced Training', '2026-02-01', '2026-02-28', 'active'
    UNION ALL SELECT 'phoenix_member02', 'Personal Trainer', '2026-02-01', '2026-02-28', 'active'
    UNION ALL SELECT 'phoenix_member03', 'Quarterly Basic', '2026-01-01', '2026-03-31', 'active'
    UNION ALL SELECT 'phoenix_member04', 'Quarterly Advanced', '2026-01-01', '2026-03-31', 'active'
    UNION ALL SELECT 'phoenix_member05', 'Half Year Basic', '2026-01-01', '2026-06-30', 'active'
    UNION ALL SELECT 'phoenix_member06', 'Half Year Advanced', '2026-01-01', '2026-06-30', 'active'
    UNION ALL SELECT 'phoenix_member07', 'Annual Basic', '2026-01-01', '2026-12-31', 'active'
    UNION ALL SELECT 'phoenix_member08', 'Annual Advanced', '2026-01-01', '2026-12-31', 'active'
    UNION ALL SELECT 'phoenix_member09', 'Annual Personal', '2026-01-01', '2026-12-31', 'active'
) AS v
JOIN auth_user u ON u.username = v.username
JOIN gym_userprofile up ON up.user_id = u.id
JOIN gym_memberprofile m ON m.profile_id = up.profile_id
JOIN gym_membershipplan p ON p.plan_name = v.plan_name;


-- =========================================================
-- PART 9: INSERT 10 TRAINER APPLICATIONS
-- =========================================================

INSERT INTO gym_trainerapplication
(member_id, current_stage, status, progress_percentage,
 certification_details, admin_remarks, applied_on)
SELECT m.member_id, v.stage, v.status, v.progress,
       v.certification, v.remarks, v.applied
FROM (
    SELECT 'phoenix_member01' AS username, 'Application Submitted' AS stage, 'pending' AS status, 10 AS progress, 'Interested in fitness training' AS certification, 'Awaiting review' AS remarks, '2026-02-01' AS applied
    UNION ALL SELECT 'phoenix_member02', 'Fitness Assessment', 'in_progress', 40, 'Basic fitness certificate', 'Assessment ongoing', '2026-02-02'
    UNION ALL SELECT 'phoenix_member03', 'Application Submitted', 'pending', 10, 'No certification yet', 'Awaiting review', '2026-02-03'
    UNION ALL SELECT 'phoenix_member04', 'Practical Training', 'in_progress', 60, 'First aid certificate', 'Practical training underway', '2026-02-04'
    UNION ALL SELECT 'phoenix_member05', 'Application Submitted', 'pending', 10, 'Interested in coaching', 'Awaiting review', '2026-02-05'
    UNION ALL SELECT 'phoenix_member06', 'Certification Review', 'in_progress', 75, 'Yoga certification', 'Documents being checked', '2026-02-06'
    UNION ALL SELECT 'phoenix_member07', 'Approved', 'approved', 100, 'Fitness instructor certificate', 'Approved by admin', '2026-02-07'
    UNION ALL SELECT 'phoenix_member08', 'Application Submitted', 'pending', 10, 'Interested in personal training', 'Awaiting review', '2026-02-08'
    UNION ALL SELECT 'phoenix_member09', 'Rejected', 'rejected', 100, 'Insufficient documentation', 'Please reapply with documents', '2026-02-09'
    UNION ALL SELECT 'phoenix_member10', 'Fitness Assessment', 'in_progress', 50, 'Strength training certificate', 'Assessment underway', '2026-02-10'
) AS v
JOIN auth_user u ON u.username = v.username
JOIN gym_userprofile up ON up.user_id = u.id
JOIN gym_memberprofile m ON m.profile_id = up.profile_id;


-- =========================================================
-- PART 10: INSERT 10 PROGRESS RECORDS
-- =========================================================

INSERT INTO gym_progressrecord
(member_id, record_date, weight, body_fat, remarks)
SELECT m.member_id, v.record_date, v.weight, v.body_fat, v.remarks
FROM (
    SELECT 'phoenix_member01' AS username, '2026-02-01' AS record_date, 78.50 AS weight, 25.00 AS body_fat, 'Initial assessment' AS remarks
    UNION ALL SELECT 'phoenix_member02', '2026-02-02', 65.00, 22.00, 'Muscle building progress'
    UNION ALL SELECT 'phoenix_member03', '2026-02-03', 82.00, 28.00, 'Fitness assessment'
    UNION ALL SELECT 'phoenix_member04', '2026-02-04', 59.50, 20.00, 'Strength improving'
    UNION ALL SELECT 'phoenix_member05', '2026-02-05', 70.00, 24.00, 'Weight gain tracking'
    UNION ALL SELECT 'phoenix_member06', '2026-02-06', 55.00, 19.00, 'Flexibility improving'
    UNION ALL SELECT 'phoenix_member07', '2026-02-07', 88.00, 30.00, 'Weight loss tracking'
    UNION ALL SELECT 'phoenix_member08', '2026-02-08', 68.00, 21.00, 'Muscle development'
    UNION ALL SELECT 'phoenix_member09', '2026-02-09', 73.00, 23.00, 'General fitness'
    UNION ALL SELECT 'phoenix_member10', '2026-02-10', 76.00, 26.00, 'Strength assessment'
) AS v
JOIN auth_user u ON u.username = v.username
JOIN gym_userprofile up ON up.user_id = u.id
JOIN gym_memberprofile m ON m.profile_id = up.profile_id;


-- =========================================================
-- PART 11: INSERT 10 WORKOUT PLANS
-- =========================================================

INSERT INTO gym_workoutplan
(trainer_id, member_id, workout_name, start_date, end_date, notes)
SELECT t.trainer_id, m.member_id, v.workout_name,
       v.start_date, v.end_date, v.notes
FROM (
    SELECT 'phoenix_trainer01' AS trainer, 'phoenix_member01' AS member, 'Weight Loss Workout' AS workout_name, '2026-02-01' AS start_date, '2026-02-28' AS end_date, 'Cardio and strength' AS notes
    UNION ALL SELECT 'phoenix_trainer02', 'phoenix_member02', 'Yoga Routine', '2026-02-01', '2026-02-28', 'Daily yoga practice'
    UNION ALL SELECT 'phoenix_trainer03', 'phoenix_member03', 'Cardio Plan', '2026-02-01', '2026-02-28', 'Cardio endurance'
    UNION ALL SELECT 'phoenix_trainer04', 'phoenix_member04', 'Zumba Fitness', '2026-02-01', '2026-02-28', 'Dance fitness sessions'
    UNION ALL SELECT 'phoenix_trainer05', 'phoenix_member05', 'Strength Program', '2026-02-01', '2026-02-28', 'Strength development'
    UNION ALL SELECT 'phoenix_trainer06', 'phoenix_member06', 'Flexibility Plan', '2026-02-01', '2026-02-28', 'Stretching exercises'
    UNION ALL SELECT 'phoenix_trainer07', 'phoenix_member07', 'Cross Training', '2026-02-01', '2026-02-28', 'Full body training'
    UNION ALL SELECT 'phoenix_trainer08', 'phoenix_member08', 'Personal Training', '2026-02-01', '2026-02-28', 'One to one training'
    UNION ALL SELECT 'phoenix_trainer09', 'phoenix_member09', 'Mobility Workout', '2026-02-01', '2026-02-28', 'Mobility improvement'
    UNION ALL SELECT 'phoenix_trainer10', 'phoenix_member10', 'Functional Fitness', '2026-02-01', '2026-02-28', 'Functional movements'
) AS v
JOIN auth_user tu ON tu.username = v.trainer
JOIN gym_userprofile tp ON tp.user_id = tu.id
JOIN gym_trainerprofile t ON t.profile_id = tp.profile_id
JOIN auth_user mu ON mu.username = v.member
JOIN gym_userprofile mp ON mp.user_id = mu.id
JOIN gym_memberprofile m ON m.profile_id = mp.profile_id;


-- =========================================================
-- PART 12: INSERT 10 EXERCISES
-- =========================================================

INSERT INTO gym_exercise
(exercise_name, muscle_group, difficulty)
VALUES
('Push Ups', 'Chest', 'beginner'),
('Squats', 'Legs', 'beginner'),
('Pull Ups', 'Back', 'advanced'),
('Plank', 'Core', 'beginner'),
('Lunges', 'Legs', 'intermediate'),
('Bench Press', 'Chest', 'intermediate'),
('Deadlift', 'Back', 'advanced'),
('Shoulder Press', 'Shoulders', 'intermediate'),
('Burpees', 'Full Body', 'advanced'),
('Mountain Climbers', 'Core', 'intermediate');


-- =========================================================
-- PART 13: INSERT 10 WORKOUT-EXERCISE JUNCTION RECORDS
-- =========================================================

INSERT INTO gym_workoutexercise
(workout_id, exercise_id, sets, repetitions)
SELECT w.workout_id, e.exercise_id, v.sets, v.reps
FROM (
    SELECT 'Weight Loss Workout' AS workout_name, 'Push Ups' AS exercise_name, 3 AS sets, 12 AS reps
    UNION ALL SELECT 'Yoga Routine', 'Squats', 3, 15
    UNION ALL SELECT 'Cardio Plan', 'Pull Ups', 3, 8
    UNION ALL SELECT 'Zumba Fitness', 'Plank', 3, 30
    UNION ALL SELECT 'Strength Program', 'Lunges', 4, 12
    UNION ALL SELECT 'Flexibility Plan', 'Bench Press', 3, 10
    UNION ALL SELECT 'Cross Training', 'Deadlift', 3, 8
    UNION ALL SELECT 'Personal Training', 'Shoulder Press', 3, 12
    UNION ALL SELECT 'Mobility Workout', 'Burpees', 3, 10
    UNION ALL SELECT 'Functional Fitness', 'Mountain Climbers', 3, 20
) AS v
JOIN gym_workoutplan w ON w.workout_name = v.workout_name
JOIN gym_exercise e ON e.exercise_name = v.exercise_name;


-- =========================================================
-- PART 14: INSERT 10 ATTENDANCE RECORDS
-- =========================================================

INSERT INTO gym_attendance
(member_id, attendance_date, status)
SELECT m.member_id, v.attendance_date, v.status
FROM (
    SELECT 'phoenix_member01' AS username, '2026-02-11' AS attendance_date, 'present' AS status
    UNION ALL SELECT 'phoenix_member02', '2026-02-11', 'present'
    UNION ALL SELECT 'phoenix_member03', '2026-02-11', 'absent'
    UNION ALL SELECT 'phoenix_member04', '2026-02-11', 'present'
    UNION ALL SELECT 'phoenix_member05', '2026-02-11', 'late'
    UNION ALL SELECT 'phoenix_member06', '2026-02-11', 'present'
    UNION ALL SELECT 'phoenix_member07', '2026-02-11', 'present'
    UNION ALL SELECT 'phoenix_member08', '2026-02-11', 'absent'
    UNION ALL SELECT 'phoenix_member09', '2026-02-11', 'present'
    UNION ALL SELECT 'phoenix_member10', '2026-02-11', 'late'
) AS v
JOIN auth_user u ON u.username = v.username
JOIN gym_userprofile up ON up.user_id = u.id
JOIN gym_memberprofile m ON m.profile_id = up.profile_id;


-- =========================================================
-- PART 15: VERIFY RECORD COUNTS
-- Expected: 20 user profiles and at least 10 in every
-- other application table.
-- =========================================================

SELECT 'gym_userprofile' AS table_name, COUNT(*) AS total_records FROM gym_userprofile
UNION ALL SELECT 'gym_memberprofile', COUNT(*) FROM gym_memberprofile
UNION ALL SELECT 'gym_trainerprofile', COUNT(*) FROM gym_trainerprofile
UNION ALL SELECT 'gym_membershipplan', COUNT(*) FROM gym_membershipplan
UNION ALL SELECT 'gym_subscription', COUNT(*) FROM gym_subscription
UNION ALL SELECT 'gym_trainerapplication', COUNT(*) FROM gym_trainerapplication
UNION ALL SELECT 'gym_progressrecord', COUNT(*) FROM gym_progressrecord
UNION ALL SELECT 'gym_workoutplan', COUNT(*) FROM gym_workoutplan
UNION ALL SELECT 'gym_exercise', COUNT(*) FROM gym_exercise
UNION ALL SELECT 'gym_workoutexercise', COUNT(*) FROM gym_workoutexercise
UNION ALL SELECT 'gym_attendance', COUNT(*) FROM gym_attendance;


-- =========================================================
-- PART 16: REQUIRED SQL QUERY DEMONSTRATIONS
-- =========================================================

-- 1. SELECT: Display all members
SELECT * FROM gym_memberprofile;

-- 2. WHERE: Members interested in becoming trainers
SELECT *
FROM gym_memberprofile
WHERE wants_to_be_trainer = TRUE;

-- 3. DISTINCT + ORDER BY: Unique fitness goals
SELECT DISTINCT fitness_goal
FROM gym_memberprofile
ORDER BY fitness_goal;

-- 4. AGGREGATE: Average member weight
SELECT AVG(weight) AS average_weight
FROM gym_progressrecord;

-- 5. GROUP BY: Count members by fitness goal
SELECT fitness_goal, COUNT(*) AS total_members
FROM gym_memberprofile
GROUP BY fitness_goal;

-- 6. HAVING: Goals with at least two members
SELECT fitness_goal, COUNT(*) AS total_members
FROM gym_memberprofile
GROUP BY fitness_goal
HAVING COUNT(*) >= 2;

-- 7. INNER JOIN: Members and their subscriptions
SELECT u.username, mp.fitness_goal, s.status, s.start_date
FROM auth_user u
INNER JOIN gym_userprofile up ON up.user_id = u.id
INNER JOIN gym_memberprofile mp ON mp.profile_id = up.profile_id
INNER JOIN gym_subscription s ON s.member_id = mp.member_id;

-- 8. MULTI-TABLE JOIN: Member progress and account names
SELECT u.username, mp.fitness_goal, pr.weight, pr.body_fat
FROM auth_user u
INNER JOIN gym_userprofile up ON up.user_id = u.id
INNER JOIN gym_memberprofile mp ON mp.profile_id = up.profile_id
INNER JOIN gym_progressrecord pr ON pr.member_id = mp.member_id;

-- 9. LEFT JOIN: Members without subscriptions
SELECT u.username, mp.fitness_goal
FROM auth_user u
INNER JOIN gym_userprofile up ON up.user_id = u.id
INNER JOIN gym_memberprofile mp ON mp.profile_id = up.profile_id
LEFT JOIN gym_subscription s ON s.member_id = mp.member_id
WHERE s.subscription_id IS NULL;

-- 10. SUBQUERY: Members whose recorded weight is above average
SELECT member_id, weight
FROM gym_progressrecord
WHERE weight > (
    SELECT AVG(weight)
    FROM gym_progressrecord
);

-- 11. INSERT: Add a temporary plan
INSERT INTO gym_membershipplan
(plan_name, price, duration_months, description)
VALUES
('SQL Demo Plan', 500.00, 1, 'Temporary plan for INSERT UPDATE DELETE demonstration');

-- 12. UPDATE and DELETE: Update and remove the temporary plan
UPDATE gym_membershipplan
SET price = 600.00
WHERE plan_name = 'SQL Demo Plan';

DELETE FROM gym_membershipplan
WHERE plan_name = 'SQL Demo Plan';


-- =========================================================
-- PART 17: FINAL ACCOUNT AND ROLE VERIFICATION
-- =========================================================

SELECT u.username, up.role
FROM auth_user u
INNER JOIN gym_userprofile up ON up.user_id = u.id
WHERE u.username LIKE 'phoenix_member%'
   OR u.username LIKE 'phoenix_trainer%'
ORDER BY u.username;

ALTER TABLE gym_trainerapplication
ADD COLUMN specialization VARCHAR(100) NOT NULL DEFAULT '',
ADD COLUMN experience_years INT NOT NULL DEFAULT 0;

SELECT * FROM gym_trainerapplication;

SELECT * FROM gym_userprofile;

SELECT * FROM gym_trainerprofile;
SELECT
    ta.application_id,
    ta.member_id,
    up.user_id,
    up.role,
    ta.current_stage,
    ta.status,
    ta.progress_percentage
FROM gym_trainerapplication ta
JOIN gym_memberprofile mp
    ON ta.member_id = mp.member_id
JOIN gym_userprofile up
    ON mp.profile_id = up.profile_id
ORDER BY ta.application_id;

SELECT
    u.id AS user_id,
    u.username,
    u.email,
    up.role
FROM auth_user u
JOIN gym_userprofile up
    ON u.id = up.user_id
WHERE u.id IN (41, 42);

SELECT
    id,
    username,
    first_name,
    last_name,
    email
FROM auth_user
WHERE first_name = 'Harshil'
  AND last_name = 'Agarwal';