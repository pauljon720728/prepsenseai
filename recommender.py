import random
import numpy as np
from typing import List, Dict, Optional
from datetime import datetime

class MaterialRecommender:
    """
    Intelligent recommendation system with content-based filtering and collaborative features
    """
    
    def __init__(self, db):
        self.db = db
        
        # Enhanced resource templates with more variety
        self.resource_templates = {
            'Algebra': {
                'beginner': [
                    {'title': 'Algebra Fundamentals', 'description': 'Master the basics of algebra with interactive lessons', 'url': '#', 'type': 'video', 'duration': 45, 'rating': 4.8},
                    {'title': 'Algebra Practice Problems', 'description': '100+ practice questions with step-by-step solutions', 'url': '#', 'type': 'quiz', 'duration': 60, 'rating': 4.7},
                    {'title': 'Algebra Formula Sheet', 'description': 'Complete reference for all algebra formulas', 'url': '#', 'type': 'notes', 'duration': 30, 'rating': 4.9},
                    {'title': 'Algebra Visual Guide', 'description': 'Learn algebra through visual representations', 'url': '#', 'type': 'interactive', 'duration': 50, 'rating': 4.6}
                ],
                'intermediate': [
                    {'title': 'Advanced Algebra Concepts', 'description': 'Quadratic equations, polynomials, and complex numbers', 'url': '#', 'type': 'video', 'duration': 60, 'rating': 4.9},
                    {'title': 'Algebra Problem Solving', 'description': 'Learn advanced problem-solving strategies', 'url': '#', 'type': 'notes', 'duration': 45, 'rating': 4.8},
                    {'title': 'Algebra Mastery Course', 'description': 'Complete intermediate to advanced algebra', 'url': '#', 'type': 'course', 'duration': 180, 'rating': 5.0},
                    {'title': 'Algebra Challenge Problems', 'description': '50 challenging problems with solutions', 'url': '#', 'type': 'quiz', 'duration': 90, 'rating': 4.7}
                ],
                'advanced': [
                    {'title': 'Linear Algebra Deep Dive', 'description': 'Matrices, vectors, and transformations', 'url': '#', 'type': 'video', 'duration': 120, 'rating': 4.9},
                    {'title': 'Abstract Algebra', 'description': 'Groups, rings, and fields explained', 'url': '#', 'type': 'course', 'duration': 240, 'rating': 4.8},
                    {'title': 'Algebra Research Papers', 'description': 'Advanced topics in modern algebra', 'url': '#', 'type': 'article', 'duration': 90, 'rating': 4.5}
                ]
            },
            'Calculus': {
                'beginner': [
                    {'title': 'Calculus Basics', 'description': 'Introduction to limits, derivatives, and integrals', 'url': '#', 'type': 'video', 'duration': 60, 'rating': 4.9},
                    {'title': 'Derivatives Explained', 'description': 'Simple derivative rules with examples', 'url': '#', 'type': 'notes', 'duration': 40, 'rating': 4.8},
                    {'title': 'Calculus Visualized', 'description': 'Interactive calculus visualizations', 'url': '#', 'type': 'interactive', 'duration': 50, 'rating': 4.7}
                ],
                'intermediate': [
                    {'title': 'Integration Techniques', 'description': 'Master integration methods with practice', 'url': '#', 'type': 'video', 'duration': 75, 'rating': 4.9},
                    {'title': 'Calculus Problems', 'description': 'Practice problems with detailed solutions', 'url': '#', 'type': 'quiz', 'duration': 90, 'rating': 4.8},
                    {'title': 'Application of Calculus', 'description': 'Real-world applications and problems', 'url': '#', 'type': 'notes', 'duration': 55, 'rating': 4.6}
                ]
            },
            'Physics': {
                'beginner': [
                    {'title': 'Newton\'s Laws', 'description': 'Understanding forces and motion with examples', 'url': '#', 'type': 'video', 'duration': 50, 'rating': 4.9},
                    {'title': 'Kinematics', 'description': 'Equations of motion and problem solving', 'url': '#', 'type': 'notes', 'duration': 45, 'rating': 4.8},
                    {'title': 'Physics Simulations', 'description': 'Interactive physics experiments', 'url': '#', 'type': 'interactive', 'duration': 40, 'rating': 4.7}
                ],
                'intermediate': [
                    {'title': 'Work, Energy, Power', 'description': 'Comprehensive guide with problems', 'url': '#', 'type': 'video', 'duration': 65, 'rating': 4.8},
                    {'title': 'Rotational Motion', 'description': 'Angular velocity, torque, and inertia', 'url': '#', 'type': 'notes', 'duration': 55, 'rating': 4.7},
                    {'title': 'Physics Problem Solving', 'description': 'Strategy guide for physics problems', 'url': '#', 'type': 'guide', 'duration': 50, 'rating': 4.9}
                ]
            }
        }
    
    def get_recommendations(self, topic_name: str, difficulty: str = 'beginner', 
                           student_id: Optional[int] = None, limit: int = 3) -> List[Dict]:
        """
        Get personalized recommendations using multiple strategies
        """
        recommendations = []
        
        # Strategy 1: Database recommendations
        db_materials = self._get_database_recommendations(topic_name, difficulty)
        if db_materials:
            recommendations.extend(db_materials)
        
        # Strategy 2: Template-based recommendations
        if len(recommendations) < limit:
            template_recs = self._get_template_recommendations(topic_name, difficulty)
            recommendations.extend(template_recs)
        
        # Strategy 3: Personalized based on student history
        if student_id:
            personalized_recs = self._get_personalized_recommendations(student_id, topic_name)
            recommendations.extend(personalized_recs)
        
        # Remove duplicates and limit
        seen = set()
        unique_recs = []
        for rec in recommendations:
            rec_key = f"{rec['title']}_{rec['type']}"
            if rec_key not in seen and len(unique_recs) < limit:
                seen.add(rec_key)
                unique_recs.append(rec)
        
        return unique_recs
    
    def _get_database_recommendations(self, topic_name: str, difficulty: str) -> List[Dict]:
        """Get recommendations from database"""
        try:
            materials = self.db.get_materials_for_topic_by_name(topic_name)
            
            if not materials.empty:
                records = []
                for _, row in materials.iterrows():
                    records.append({
                        'title': row['title'],
                        'description': f"Study material for {topic_name}",
                        'url': row['url'] if row['url'] else '#',
                        'type': row['type'],
                        'duration': row.get('duration', 45),
                        'rating': row.get('rating', 4.5),
                        'source': 'Database'
                    })
                return records
        except Exception as e:
            print(f"Database recommendation error: {e}")
        
        return []
    
    def _get_template_recommendations(self, topic_name: str, difficulty: str) -> List[Dict]:
        """Get recommendations from templates"""
        # Check for exact topic match
        for topic_key in self.resource_templates:
            if topic_key.lower() in topic_name.lower() or topic_name.lower() in topic_key.lower():
                resources = self.resource_templates[topic_key].get(difficulty, [])
                if resources:
                    # Add source and shuffle
                    resources = resources.copy()
                    for r in resources:
                        r['source'] = 'Template'
                    random.shuffle(resources)
                    return resources
        
        # Check subject areas
        subjects = {
            'math': ['Algebra', 'Calculus', 'Geometry', 'Trigonometry'],
            'physics': ['Physics'],
            'chemistry': ['Chemistry'],
            'biology': ['Biology']
        }
        
        for subject, topics in subjects.items():
            if any(t.lower() in topic_name.lower() for t in topics):
                for topic in topics:
                    if topic in self.resource_templates:
                        resources = self.resource_templates[topic].get(difficulty, [])
                        if resources:
                            resources = resources.copy()
                            for r in resources:
                                r['source'] = 'Template'
                            random.shuffle(resources)
                            return resources
        
        return []
    
    def _get_personalized_recommendations(self, student_id: int, topic_name: str) -> List[Dict]:
        """Get personalized recommendations based on student history"""
        personalized = []
        
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Find what similar students are using
            cursor.execute("""
                SELECT m.*, COUNT(*) as popularity
                FROM materials m
                JOIN study_plans sp ON m.id = sp.material_id
                JOIN topics t ON m.topic_id = t.id
                WHERE t.name LIKE ? AND sp.completed = 1
                GROUP BY m.id
                ORDER BY popularity DESC, m.rating DESC
                LIMIT 3
            """, (f'%{topic_name}%',))
            
            rows = cursor.fetchall()
            for row in rows:
                personalized.append({
                    'title': row['title'],
                    'description': f"Popular among peers: {row['description'] if row['description'] else 'Highly rated resource'}",
                    'url': row['url'] if row['url'] else '#',
                    'type': row['type'],
                    'duration': row.get('duration', 45),
                    'rating': row.get('rating', 4.5),
                    'source': 'Peer Recommendation',
                    'popularity': row['popularity']
                })
        
        return personalized
    
    def get_trending_resources(self, limit: int = 5) -> List[Dict]:
        """Get trending resources based on usage"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    m.*,
                    t.name as topic_name,
                    COUNT(*) as usage_count,
                    AVG(m.rating) as avg_rating
                FROM materials m
                JOIN topics t ON m.topic_id = t.id
                LEFT JOIN study_plans sp ON m.id = sp.material_id
                WHERE sp.completed = 1
                GROUP BY m.id
                ORDER BY usage_count DESC, m.rating DESC
                LIMIT ?
            """, (limit,))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def get_learning_path(self, student_id: int, topic_name: str) -> List[Dict]:
        """Generate a learning path for a topic"""
        path = []
        
        # Get student's current level
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT mastery_level, confidence_score
                FROM progress p
                JOIN topics t ON p.topic_id = t.id
                WHERE p.student_id = ? AND t.name LIKE ?
            """, (student_id, f'%{topic_name}%'))
            
            progress = cursor.fetchone()
            
            if progress and progress['mastery_level']:
                if progress['mastery_level'] < 30:
                    levels = ['beginner']
                elif progress['mastery_level'] < 60:
                    levels = ['beginner', 'intermediate']
                else:
                    levels = ['intermediate', 'advanced']
            else:
                levels = ['beginner']
        
        # Build learning path
        for level in levels:
            resources = self.get_recommendations(topic_name, level, student_id, limit=2)
            path.append({
                'level': level.capitalize(),
                'resources': resources,
                'estimated_time': sum(r.get('duration', 45) for r in resources)
            })
        
        return path