import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import threading
import logging
from contextlib import contextmanager
import json
from typing import Optional, List, Dict, Any, Tuple

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Database:
    """
    Enhanced database class with connection pooling, thread safety, and advanced features
    """
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, db_name="exam_coach.db"):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self, db_name="exam_coach.db"):
        if self._initialized:
            return
            
        self.db_name = db_name
        self._local = threading.local()
        self._create_tables()
        self._initialized = True
        logger.info("Database initialized successfully")
    
    @contextmanager
    def get_connection(self):
        """Thread-safe connection context manager"""
        if not hasattr(self._local, 'conn'):
            self._local.conn = sqlite3.connect(self.db_name, timeout=30)
            self._local.conn.row_factory = sqlite3.Row
            self._local.conn.execute("PRAGMA foreign_keys = ON")
            self._local.conn.execute("PRAGMA journal_mode = WAL")
        
        try:
            yield self._local.conn
        except Exception as e:
            self._local.conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            self._local.conn.commit()
    
    def _create_tables(self):
        """Create all tables with enhanced schema"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Students table with more fields
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE,
                    password TEXT,
                    target_exam TEXT,
                    exam_date DATE,
                    daily_goal INTEGER DEFAULT 120,
                    learning_style TEXT,
                    experience_level TEXT DEFAULT 'beginner',
                    points INTEGER DEFAULT 0,
                    streak INTEGER DEFAULT 0,
                    last_active DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Topics table with hierarchy
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS topics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    subject TEXT,
                    parent_id INTEGER,
                    difficulty INTEGER DEFAULT 3,
                    importance INTEGER DEFAULT 5,
                    prerequisites TEXT,
                    learning_objectives TEXT,
                    estimated_hours REAL DEFAULT 2,
                    FOREIGN KEY (parent_id) REFERENCES topics (id)
                )
            ''')
            
            # Questions table with enhanced metadata
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic_id INTEGER,
                    question_text TEXT,
                    options TEXT,
                    correct_answer TEXT,
                    explanation TEXT,
                    difficulty INTEGER,
                    question_type TEXT DEFAULT 'mcq',
                    tags TEXT,
                    time_estimate INTEGER DEFAULT 60,
                    times_used INTEGER DEFAULT 0,
                    success_rate REAL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (topic_id) REFERENCES topics (id)
                )
            ''')
            
            # Tests table with more details
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER,
                    test_name TEXT,
                    test_type TEXT DEFAULT 'practice',
                    test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    total_score INTEGER,
                    max_score INTEGER,
                    time_taken INTEGER,
                    difficulty TEXT,
                    question_stats TEXT,
                    feedback TEXT,
                    FOREIGN KEY (student_id) REFERENCES students (id)
                )
            ''')
            
            # Answers table with detailed tracking
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS answers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_id INTEGER,
                    question_id INTEGER,
                    student_answer TEXT,
                    is_correct BOOLEAN,
                    time_spent INTEGER,
                    confidence_level INTEGER DEFAULT 3,
                    needs_review BOOLEAN DEFAULT 0,
                    notes TEXT,
                    answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (test_id) REFERENCES tests (id),
                    FOREIGN KEY (question_id) REFERENCES questions (id)
                )
            ''')
            
            # Study materials table with ratings
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS materials (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic_id INTEGER,
                    title TEXT,
                    type TEXT,
                    content TEXT,
                    url TEXT,
                    difficulty INTEGER,
                    duration INTEGER,
                    rating REAL DEFAULT 0,
                    times_used INTEGER DEFAULT 0,
                    source TEXT,
                    tags TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (topic_id) REFERENCES topics (id)
                )
            ''')
            
            # Study plans table with progress tracking
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS study_plans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER,
                    plan_date DATE,
                    day_number INTEGER,
                    topic_id INTEGER,
                    material_id INTEGER,
                    status TEXT DEFAULT 'pending',
                    priority INTEGER DEFAULT 3,
                    completed BOOLEAN DEFAULT 0,
                    completed_at TIMESTAMP,
                    time_spent INTEGER DEFAULT 0,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students (id),
                    FOREIGN KEY (topic_id) REFERENCES topics (id),
                    FOREIGN KEY (material_id) REFERENCES materials (id)
                )
            ''')
            
            # User progress tracking
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS progress (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER,
                    topic_id INTEGER,
                    mastery_level REAL DEFAULT 0,
                    questions_attempted INTEGER DEFAULT 0,
                    questions_correct INTEGER DEFAULT 0,
                    time_spent INTEGER DEFAULT 0,
                    last_practiced TIMESTAMP,
                    confidence_score REAL DEFAULT 0,
                    FOREIGN KEY (student_id) REFERENCES students (id),
                    FOREIGN KEY (topic_id) REFERENCES topics (id),
                    UNIQUE(student_id, topic_id)
                )
            ''')
            
            # Achievements system
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS achievements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER,
                    achievement_type TEXT,
                    title TEXT,
                    description TEXT,
                    points INTEGER DEFAULT 10,
                    earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students (id)
                )
            ''')
            
            # Create indexes for performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_tests_student ON tests(student_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_answers_test ON answers(test_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_progress_student ON progress(student_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_plans_student ON study_plans(student_id)')
            
            logger.info("Tables created successfully")
    
    def register_student(self, name: str, email: str, password: str, target_exam: str, 
                        exam_date: Optional[str] = None, learning_style: Optional[str] = None) -> bool:
        """Register a new student with enhanced information"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """INSERT INTO students 
                       (name, email, password, target_exam, exam_date, learning_style, last_active) 
                       VALUES (?, ?, ?, ?, ?, ?, date('now'))""",
                    (name, email, password, target_exam, exam_date, learning_style)
                )
                student_id = cursor.lastrowid
                
                # Initialize progress for important topics
                self._initialize_student_progress(student_id)
                
                logger.info(f"Student registered successfully: {email}")
                return True
        except sqlite3.IntegrityError:
            logger.warning(f"Email already exists: {email}")
            return False
        except Exception as e:
            logger.error(f"Registration error: {e}")
            return False
    
    def _initialize_student_progress(self, student_id: int):
        """Initialize progress tracking for a new student"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM topics")
            topics = cursor.fetchall()
            
            for topic in topics:
                cursor.execute(
                    """INSERT OR IGNORE INTO progress 
                       (student_id, topic_id) VALUES (?, ?)""",
                    (student_id, topic[0])
                )
    
    def login_student(self, email: str, password: str) -> Optional[Dict]:
        """Login student and return user data"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM students WHERE email = ? AND password = ?",
                (email, password)
            )
            row = cursor.fetchone()
            
            if row:
                # Update last active
                cursor.execute(
                    "UPDATE students SET last_active = date('now') WHERE id = ?",
                    (row['id'],)
                )
                
                # Check and update streak
                self._update_streak(row['id'])
                
                return dict(row)
            return None
    
    def _update_streak(self, student_id: int):
        """Update student's study streak"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT last_active, streak FROM students WHERE id = ?",
                (student_id,)
            )
            row = cursor.fetchone()
            
            if row:
                last_active = row['last_active']
                today = datetime.now().date()
                
                if last_active:
                    last_date = datetime.strptime(last_active, '%Y-%m-%d').date()
                    if (today - last_date).days == 1:
                        # Consecutive day
                        cursor.execute(
                            "UPDATE students SET streak = streak + 1 WHERE id = ?",
                            (student_id,)
                        )
                    elif (today - last_date).days > 1:
                        # Streak broken
                        cursor.execute(
                            "UPDATE students SET streak = 1 WHERE id = ?",
                            (student_id,)
                        )
    
    def save_test_results(self, student_id: int, answers: List[Dict], 
                         total_score: int, max_score: int, 
                         test_name: str = "Mock Test", time_taken: int = 0) -> int:
        """Save test results with enhanced tracking"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Calculate question statistics
            topic_performance = {}
            for ans in answers:
                cursor.execute(
                    "SELECT topic_id FROM questions WHERE id = ?",
                    (ans['question_id'],)
                )
                question = cursor.fetchone()
                if question:
                    topic_id = question['topic_id']
                    if topic_id not in topic_performance:
                        topic_performance[topic_id] = {'correct': 0, 'total': 0}
                    topic_performance[topic_id]['total'] += 1
                    if ans['is_correct']:
                        topic_performance[topic_id]['correct'] += 1
            
            # Save test
            cursor.execute(
                """INSERT INTO tests 
                   (student_id, test_name, total_score, max_score, time_taken, question_stats) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (student_id, test_name, total_score, max_score, time_taken, 
                 json.dumps(topic_performance))
            )
            test_id = cursor.lastrowid
            
            # Save answers and update progress
            for ans in answers:
                cursor.execute(
                    """INSERT INTO answers 
                       (test_id, question_id, student_answer, is_correct, time_spent, confidence_level) 
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (test_id, ans['question_id'], ans.get('student_answer', ''),
                     ans['is_correct'], ans.get('time_spent', 0), ans.get('confidence', 3))
                )
                
                # Update progress
                self._update_progress(student_id, ans['question_id'], ans['is_correct'])
            
            # Check for achievements
            self._check_achievements(student_id)
            
            # Add points
            points_earned = total_score * 10
            cursor.execute(
                "UPDATE students SET points = points + ? WHERE id = ?",
                (points_earned, student_id)
            )
            
            logger.info(f"Test saved successfully: {test_id}")
            return test_id
    
    def _update_progress(self, student_id: int, question_id: int, is_correct: bool):
        """Update student's progress on a topic"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get question's topic
            cursor.execute("SELECT topic_id FROM questions WHERE id = ?", (question_id,))
            question = cursor.fetchone()
            if not question:
                return
            
            topic_id = question['topic_id']
            
            # Update or insert progress
            cursor.execute("""
                INSERT INTO progress (student_id, topic_id, questions_attempted, questions_correct, last_practiced)
                VALUES (?, ?, 1, ?, datetime('now'))
                ON CONFLICT(student_id, topic_id) DO UPDATE SET
                    questions_attempted = questions_attempted + 1,
                    questions_correct = questions_correct + ?,
                    last_practiced = datetime('now'),
                    mastery_level = (
                        (questions_correct + ?) * 100.0 / (questions_attempted + 1)
                    ),
                    confidence_score = MIN(100, confidence_score + ?)
            """, (student_id, topic_id, 
                  1 if is_correct else 0,
                  1 if is_correct else 0,
                  1 if is_correct else 0,
                  5 if is_correct else -2))
    
    def _check_achievements(self, student_id: int):
        """Check and award achievements"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get student stats
            cursor.execute("""
                SELECT 
                    COUNT(DISTINCT test_id) as tests_taken,
                    AVG(CASE WHEN is_correct THEN 1 ELSE 0 END) * 100 as avg_accuracy,
                    SUM(time_spent) as total_time
                FROM answers a
                JOIN tests t ON a.test_id = t.id
                WHERE t.student_id = ?
            """, (student_id,))
            
            stats = cursor.fetchone()
            if not stats:
                return
            
            # Check for first test achievement
            if stats['tests_taken'] == 1:
                self._award_achievement(student_id, 'first_test', 'First Test', 'Completed your first mock test!', 50)
            
            # Check for accuracy achievement
            if stats['avg_accuracy'] and stats['avg_accuracy'] >= 80:
                self._award_achievement(student_id, 'accuracy_master', 'Accuracy Master', 'Scored 80%+ average accuracy', 100)
            
            # Check for time achievement
            if stats['total_time'] and stats['total_time'] >= 3600:  # 1 hour
                self._award_achievement(student_id, 'dedication', 'Dedicated Learner', 'Studied for over 1 hour', 75)
    
    def _award_achievement(self, student_id: int, ach_type: str, title: str, 
                          description: str, points: int):
        """Award an achievement to student"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check if already awarded
            cursor.execute("""
                SELECT id FROM achievements 
                WHERE student_id = ? AND achievement_type = ?
            """, (student_id, ach_type))
            
            if not cursor.fetchone():
                cursor.execute("""
                    INSERT INTO achievements (student_id, achievement_type, title, description, points)
                    VALUES (?, ?, ?, ?, ?)
                """, (student_id, ach_type, title, description, points))
                
                cursor.execute("""
                    UPDATE students SET points = points + ? WHERE id = ?
                """, (points, student_id))
    
    def get_student_weak_topics(self, student_id: int) -> pd.DataFrame:
        """Get weak topics with advanced analytics"""
        query = """
            WITH topic_stats AS (
                SELECT 
                    t.id as topic_id,
                    t.name as topic_name,
                    t.subject,
                    t.difficulty,
                    COUNT(DISTINCT q.id) as total_questions,
                    SUM(CASE WHEN a.is_correct = 0 THEN 1 ELSE 0 END) as wrong_answers,
                    COUNT(a.id) as attempts,
                    ROUND(AVG(a.time_spent)) as avg_time_spent,
                    ROUND(100.0 * SUM(CASE WHEN a.is_correct = 0 THEN 1 ELSE 0 END) / 
                          NULLIF(COUNT(a.id), 0), 2) as error_rate,
                    ROUND(AVG(p.mastery_level), 2) as current_mastery,
                    p.confidence_score,
                    MAX(a.answered_at) as last_practiced
                FROM topics t
                LEFT JOIN questions q ON t.id = q.topic_id
                LEFT JOIN answers a ON q.id = a.question_id
                LEFT JOIN tests ts ON a.test_id = ts.id AND ts.student_id = ?
                LEFT JOIN progress p ON t.id = p.topic_id AND p.student_id = ?
                GROUP BY t.id, t.name, t.subject, t.difficulty, p.mastery_level, p.confidence_score
            )
            SELECT 
                *,
                CASE 
                    WHEN error_rate >= 70 OR current_mastery < 30 THEN 'Critical'
                    WHEN error_rate >= 40 OR current_mastery < 60 THEN 'Needs Work'
                    ELSE 'Review'
                END as status,
                ROUND(
                    (error_rate * 0.4) + 
                    (100 - COALESCE(current_mastery, 0)) * 0.3 + 
                    (difficulty * 10) * 0.3, 2
                ) as weakness_score
            FROM topic_stats
            WHERE attempts > 0 OR current_mastery IS NOT NULL
            ORDER BY weakness_score DESC
        """
        
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=(student_id, student_id))
    
    def get_recent_tests(self, student_id: int, limit: int = 10) -> pd.DataFrame:
        """Get recent tests with detailed analytics"""
        query = """
            SELECT 
                id,
                test_name,
                test_date,
                total_score,
                max_score,
                time_taken,
                ROUND(100.0 * total_score / max_score, 2) as percentage,
                ROUND(100.0 * total_score / max_score - 
                      LAG(ROUND(100.0 * total_score / max_score, 2)) OVER (ORDER BY test_date), 2) as improvement
            FROM tests
            WHERE student_id = ?
            ORDER BY test_date DESC
            LIMIT ?
        """
        
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=(student_id, limit))
    
    def get_topic_mastery(self, student_id: int) -> pd.DataFrame:
        """Get topic mastery levels"""
        query = """
            SELECT 
                t.name as topic_name,
                t.subject,
                p.mastery_level,
                p.confidence_score,
                p.questions_attempted,
                p.questions_correct,
                p.time_spent,
                p.last_practiced,
                DATEDIFF('day', p.last_practiced, 'now') as days_since_practice
            FROM progress p
            JOIN topics t ON p.topic_id = t.id
            WHERE p.student_id = ?
            ORDER BY p.mastery_level ASC
        """
        
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=(student_id,))
    
    def get_recommendations(self, student_id: int, topic_id: Optional[int] = None, 
                           limit: int = 5) -> List[Dict]:
        """Get personalized recommendations"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            if topic_id:
                # Get materials for specific topic
                cursor.execute("""
                    SELECT m.*, t.name as topic_name,
                           COALESCE(m.rating, 0) as popularity_score
                    FROM materials m
                    JOIN topics t ON m.topic_id = t.id
                    WHERE m.topic_id = ?
                    ORDER BY m.rating DESC, m.times_used DESC
                    LIMIT ?
                """, (topic_id, limit))
            else:
                # Get recommendations based on weak topics
                cursor.execute("""
                    WITH weak_topics AS (
                        SELECT topic_id, weakness_score
                        FROM get_student_weak_topics(?)
                        LIMIT 3
                    )
                    SELECT m.*, t.name as topic_name,
                           wt.weakness_score,
                           COALESCE(m.rating, 0) * wt.weakness_score as relevance_score
                    FROM materials m
                    JOIN topics t ON m.topic_id = t.id
                    JOIN weak_topics wt ON m.topic_id = wt.topic_id
                    ORDER BY relevance_score DESC
                    LIMIT ?
                """, (student_id, limit))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def create_study_plan(self, student_id: int, days: int = 7) -> List[Dict]:
        """Create an intelligent study plan"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get weak topics
            weak_topics_df = self.get_student_weak_topics(student_id)
            if weak_topics_df.empty:
                return []
            
            # Clear old plan
            cursor.execute(
                "DELETE FROM study_plans WHERE student_id = ? AND completed = 0",
                (student_id,)
            )
            
            plan = []
            start_date = datetime.now().date()
            
            # Sort by weakness score
            weak_topics = weak_topics_df.sort_values('weakness_score', ascending=False).to_dict('records')
            
            # Distribute topics across days
            for day in range(1, days + 1):
                day_topics = []
                
                # Critical topics (first 2 days)
                if day <= 2:
                    day_topics = weak_topics[:2]
                # Important topics (next 3 days)
                elif day <= 5:
                    day_topics = weak_topics[2:5]
                # Review topics (last 2 days)
                else:
                    day_topics = weak_topics[:3]
                
                for topic in day_topics:
                    # Get recommended materials
                    cursor.execute("""
                        SELECT id FROM materials 
                        WHERE topic_id = ? 
                        ORDER BY rating DESC, times_used DESC 
                        LIMIT 1
                    """, (topic['topic_id'],))
                    material = cursor.fetchone()
                    
                    plan_date = start_date + timedelta(days=day-1)
                    
                    cursor.execute("""
                        INSERT INTO study_plans 
                        (student_id, plan_date, day_number, topic_id, material_id, priority)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (student_id, plan_date.isoformat(), day, 
                         topic['topic_id'], material['id'] if material else None,
                         1 if day <= 2 else 2 if day <= 5 else 3))
                    
                    plan.append({
                        'day': day,
                        'date': plan_date.isoformat(),
                        'topic': topic['topic_name'],
                        'priority': 'High' if day <= 2 else 'Medium' if day <= 5 else 'Low',
                        'material_id': material['id'] if material else None
                    })
            
            return plan
    
    def get_study_plan(self, student_id: int) -> pd.DataFrame:
        """Get current study plan"""
        query = """
            SELECT 
                sp.day_number,
                sp.plan_date,
                t.name as topic_name,
                t.subject,
                m.title as material_title,
                m.type as material_type,
                sp.status,
                sp.completed,
                sp.priority,
                sp.time_spent
            FROM study_plans sp
            JOIN topics t ON sp.topic_id = t.id
            LEFT JOIN materials m ON sp.material_id = m.id
            WHERE sp.student_id = ? AND sp.plan_date >= date('now')
            ORDER BY sp.day_number, sp.priority
        """
        
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=(student_id,))
    
    def get_student_stats(self, student_id: int) -> Dict:
        """Get comprehensive student statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Basic stats
            cursor.execute("""
                SELECT 
                    COUNT(DISTINCT t.id) as tests_taken,
                    ROUND(AVG(100.0 * t.total_score / t.max_score), 2) as avg_score,
                    MAX(100.0 * t.total_score / t.max_score) as best_score,
                    SUM(t.time_taken) as total_time,
                    s.streak,
                    s.points
                FROM tests t
                JOIN students s ON t.student_id = s.id
                WHERE t.student_id = ?
            """, (student_id,))
            
            basic_stats = dict(cursor.fetchone() or {})
            
            # Topic mastery
            cursor.execute("""
                SELECT 
                    COUNT(*) as topics_learned,
                    ROUND(AVG(mastery_level), 2) as avg_mastery
                FROM progress
                WHERE student_id = ? AND mastery_level >= 70
            """, (student_id,))
            
            mastery_stats = dict(cursor.fetchone() or {})
            
            # Recent achievements
            cursor.execute("""
                SELECT title, description, earned_at
                FROM achievements
                WHERE student_id = ?
                ORDER BY earned_at DESC
                LIMIT 5
            """, (student_id,))
            
            achievements = [dict(row) for row in cursor.fetchall()]
            
            # Study streak
            cursor.execute("SELECT streak FROM students WHERE id = ?", (student_id,))
            streak = cursor.fetchone()['streak']
            
            return {
                **basic_stats,
                **mastery_stats,
                'achievements': achievements,
                'streak': streak
            }
    
    def close(self):
        """Close all connections"""
        if hasattr(self._local, 'conn'):
            self._local.conn.close()
            logger.info("Database connection closed")