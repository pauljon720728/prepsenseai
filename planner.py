import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random

class StudyPlanner:
    """
    Advanced study planner with adaptive scheduling and spaced repetition
    """
    
    def __init__(self, db):
        self.db = db
        self.plan_duration = 7  # Default plan duration in days
    
    def generate_plan(self, student_id: int, weak_topics: pd.DataFrame, 
                     duration_days: int = 7) -> pd.DataFrame:
        """
        Generate an adaptive study plan based on weak areas and learning patterns
        """
        if weak_topics.empty:
            return pd.DataFrame()
        
        # Get student preferences
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT daily_goal, learning_style FROM students WHERE id = ?", (student_id,))
            student = cursor.fetchone()
            daily_goal = student['daily_goal'] if student else 120
        
        # Prepare topics with priority scores
        topics_to_study = weak_topics.copy()
        topics_to_study['priority_score'] = topics_to_study.apply(
            lambda x: self._calculate_priority_score(x), axis=1
        )
        topics_to_study = topics_to_study.sort_values('priority_score', ascending=False)
        
        plan = []
        
        # Day 1-2: Critical topics (highest priority)
        critical_topics = topics_to_study.head(max(2, int(len(topics_to_study) * 0.3)))
        
        # Day 3-4: Important topics
        important_topics = topics_to_study.iloc[len(critical_topics):].head(
            max(2, int(len(topics_to_study) * 0.3))
        )
        
        # Day 5-6: Moderate topics with spaced repetition
        moderate_topics = topics_to_study.iloc[
            len(critical_topics) + len(important_topics):
        ]
        
        # Day 7: Mixed practice and review
        
        # Allocate time based on priority
        for day in range(1, duration_days + 1):
            day_allocations = self._allocate_day_topics(
                day, critical_topics, important_topics, moderate_topics,
                daily_goal, duration_days
            )
            
            for topic in day_allocations:
                # Find appropriate material
                material = self._recommend_material(student_id, topic['topic_id'])
                
                plan.append({
                    'day': day,
                    'topic_id': topic['topic_id'],
                    'topic': topic['topic_name'],
                    'duration': topic['duration'],
                    'status': topic['priority'],
                    'material': material,
                    'learning_objectives': self._get_learning_objectives(topic)
                })
        
        # Add review sessions with spaced repetition
        plan = self._add_spaced_repetition(plan, topics_to_study)
        
        # Save plan to database
        self._save_plan(student_id, plan)
        
        return pd.DataFrame(plan)
    
    def _calculate_priority_score(self, topic) -> float:
        """Calculate priority score using multiple factors"""
        score = topic['weakness_score']
        
        # Boost score for fundamentals (simulated)
        if 'Algebra' in topic['topic_name'] or 'Basics' in topic['topic_name']:
            score *= 1.3
        
        # Boost for rarely practiced topics
        if topic.get('last_practiced') is None:
            score *= 1.2
        
        return min(100, score)
    
    def _allocate_day_topics(self, day: int, critical: pd.DataFrame, 
                            important: pd.DataFrame, moderate: pd.DataFrame,
                            daily_goal: int, total_days: int) -> List[Dict]:
        """Allocate topics to a specific day based on priority"""
        allocations = []
        time_used = 0
        
        if day <= 2:  # Critical days
            topics_pool = critical
            base_duration = 45
            priority = '🔴 Critical'
        elif day <= 4:  # Important days
            topics_pool = important
            base_duration = 35
            priority = '🟡 Important'
        else:  # Moderate days
            topics_pool = moderate
            base_duration = 25
            priority = '🟢 Moderate'
        
        # Add topics until daily goal is met
        for _, topic in topics_pool.iterrows():
            if time_used + base_duration <= daily_goal:
                allocations.append({
                    'topic_id': topic['topic_id'],
                    'topic_name': topic['topic_name'],
                    'duration': base_duration,
                    'priority': priority,
                    'error_rate': topic.get('error_rate', 50)
                })
                time_used += base_duration
        
        return allocations
    
    def _recommend_material(self, student_id: int, topic_id: int) -> Dict:
        """Get recommended material for a topic"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Try to find best material for topic
            cursor.execute("""
                SELECT m.*, 
                       CASE 
                           WHEN m.rating >= 4.5 THEN 'Excellent'
                           WHEN m.rating >= 4.0 THEN 'Good'
                           ELSE 'Average'
                       END as quality
                FROM materials m
                WHERE m.topic_id = ?
                ORDER BY m.rating DESC, m.times_used DESC
                LIMIT 1
            """, (topic_id,))
            
            material = cursor.fetchone()
            
            if material:
                return dict(material)
            
            # Return generic recommendation if no material found
            return {
                'title': f'Practice {topic_id}',
                'type': 'practice',
                'quality': 'Recommended'
            }
    
    def _add_spaced_repetition(self, plan: List[Dict], topics: pd.DataFrame) -> List[Dict]:
        """Add spaced repetition sessions to the plan"""
        spaced_plan = []
        topic_review_days = {}
        
        for item in plan:
            spaced_plan.append(item)
            topic_id = item['topic_id']
            
            # Schedule review sessions based on Ebbinghaus forgetting curve
            if topic_id not in topic_review_days:
                topic_review_days[topic_id] = []
            
            # Add review sessions at increasing intervals
            review_intervals = [1, 3, 7]  # Review after 1, 3, and 7 days
            
            for interval in review_intervals:
                review_day = item['day'] + interval
                if review_day <= self.plan_duration and review_day not in topic_review_days[topic_id]:
                    topic_data = topics[topics['topic_id'] == topic_id].iloc[0]
                    
                    spaced_plan.append({
                        'day': review_day,
                        'topic_id': topic_id,
                        'topic': topic_data['topic_name'],
                        'duration': 15,  # Shorter review sessions
                        'status': '🔄 Review',
                        'is_review': True,
                        'original_day': item['day']
                    })
                    topic_review_days[topic_id].append(review_day)
        
        # Sort by day
        spaced_plan.sort(key=lambda x: x['day'])
        return spaced_plan
    
    def _get_learning_objectives(self, topic) -> List[str]:
        """Generate learning objectives for a topic"""
        error_rate = topic.get('error_rate', 50)
        
        if error_rate > 70:
            return [
                "Master fundamental concepts",
                "Practice basic problems",
                "Review core formulas"
            ]
        elif error_rate > 40:
            return [
                "Solve intermediate problems",
                "Identify common patterns",
                "Improve application speed"
            ]
        else:
            return [
                "Tackle advanced problems",
                "Practice under time constraints",
                "Review edge cases"
            ]
    
    def _save_plan(self, student_id: int, plan: List[Dict]):
        """Save study plan to database"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Clear old uncompleted plans
            cursor.execute(
                "DELETE FROM study_plans WHERE student_id = ? AND completed = 0",
                (student_id,)
            )
            
            start_date = datetime.now().date()
            
            for item in plan:
                plan_date = start_date + timedelta(days=item['day'] - 1)
                
                cursor.execute("""
                    INSERT INTO study_plans 
                    (student_id, plan_date, day_number, topic_id, status, priority, time_spent)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    student_id,
                    plan_date.isoformat(),
                    item['day'],
                    item['topic_id'],
                    item['status'],
                    1 if 'Critical' in item['status'] else 2 if 'Important' in item['status'] else 3,
                    item['duration']
                ))
    
    def get_plan_progress(self, student_id: int) -> Dict:
        """Get progress on current study plan"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_sessions,
                    SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed_sessions,
                    SUM(time_spent) as total_time_spent,
                    AVG(CASE WHEN completed = 1 THEN time_spent ELSE NULL END) as avg_completion_time
                FROM study_plans
                WHERE student_id = ? AND plan_date >= date('now')
            """, (student_id,))
            
            stats = cursor.fetchone()
            
            if not stats['total_sessions']:
                return {'progress': 0, 'message': 'No active study plan'}
            
            progress = (stats['completed_sessions'] / stats['total_sessions']) * 100
            
            return {
                'progress': round(progress, 2),
                'completed': stats['completed_sessions'],
                'total': stats['total_sessions'],
                'time_spent': stats['total_time_spent'] or 0,
                'avg_completion': stats['avg_completion_time'] or 0
            }