from database import Database
import random
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_sample_data():
    print("🚀 Initializing PrepSenseAI database...")
    db = Database()
    
    # Clear existing data
    tables = ['study_plans', 'answers', 'tests', 'materials', 'questions', 'topics', 'students']
    for table in tables:
        db.cursor.execute(f"DELETE FROM {table}")
    
    # Add topics
    topics = [
        ("Algebra", "Mathematics", 3),
        ("Geometry", "Mathematics", 4),
        ("Calculus", "Mathematics", 5),
        ("Trigonometry", "Mathematics", 3),
        ("Physics - Mechanics", "Physics", 4),
        ("Chemistry - Organic", "Chemistry", 4),
        ("Biology - Cell Biology", "Biology", 3),
    ]
    
    for topic in topics:
        db.cursor.execute(
            "INSERT INTO topics (name, subject, difficulty) VALUES (?, ?, ?)",
            topic
        )
    
    # Add questions
    questions = [
        (1, "Solve for x: 2x + 5 = 13", "4", 2, "Subtract 5 then divide by 2"),
        (1, "If f(x) = 3x - 7, find f(5)", "8", 2, "Substitute x=5"),
        (2, "What is the area of a circle with radius 5?", "78.54", 3, "πr²"),
        (2, "Pythagorean theorem: a² + b² = ?", "c²", 1, "For right triangles"),
        (3, "Find derivative of x²", "2x", 3, "Power rule"),
        (4, "sin²θ + cos²θ = ?", "1", 2, "Trigonometric identity"),
    ]
    
    for q in questions:
        db.cursor.execute(
            """INSERT INTO questions 
               (topic_id, question_text, correct_answer, difficulty, explanation) 
               VALUES (?, ?, ?, ?, ?)""",
            q
        )
    
    # Add study materials
    materials = [
        (1, "Algebra Basics", "video", "Khan Academy", "https://youtu.be/example1", 2),
        (1, "Algebra Practice", "quiz", "Self-made", "#", 3),
        (2, "Geometry Fundamentals", "video", "Khan Academy", "https://youtu.be/example2", 3),
        (2, "Geometry Formulas", "notes", "Quick reference", "#", 2),
        (3, "Calculus Crash Course", "video", "3B1B", "https://youtu.be/example3", 4),
        (4, "Trigonometry Tables", "notes", "Formula sheet", "#", 2),
    ]
    
    for m in materials:
        db.cursor.execute(
            """INSERT INTO materials 
               (topic_id, title, type, content, url, difficulty) 
               VALUES (?, ?, ?, ?, ?, ?)""",
            m
        )
    
    # Add sample student
    db.register_student("Demo Student", "demo@test.com", hash_password("password123"), "JEE")
    
    # Add sample test results
    for test_num in range(3):
        test_answers = []
        for i in range(10):
            is_correct = random.choice([True, False])
            test_answers.append({
                'question_id': random.randint(1, 6),
                'student_answer': 'answer',
                'is_correct': is_correct,
                'time_spent': random.randint(30, 120)
            })
        
        db.save_test_results(1, test_answers, 
                            sum(1 for a in test_answers if a['is_correct']), 
                            len(test_answers))
    
    db.conn.commit()
    print("✅ Sample data initialized successfully!")
    print("\n📝 Demo Login Credentials:")
    print("   Email: demo@test.com")
    print("   Password: password123")
    db.close()

if __name__ == "__main__":
    init_sample_data()

    