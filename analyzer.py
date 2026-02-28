import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import json

class ErrorAnalyzer:
    """
    Advanced error analysis with ML-inspired algorithms and pattern recognition
    """
    
    def __init__(self, db):
        self.db = db
        
    def analyze_weaknesses(self, student_id: int) -> pd.DataFrame:
        """
        Multi-dimensional weakness analysis
        """
        weak_topics = self.db.get_student_weak_topics(student_id)
        
        if weak_topics.empty:
            return pd.DataFrame()
        
        # Calculate recency factor
        weak_topics['recency_factor'] = weak_topics['last_practiced'].apply(
            lambda x: self._calculate_recency_factor(x)
        )
        
        weak_topics['mastery_gap'] = 100 - weak_topics['current_mastery'].fillna(0)
        
        weak_topics['confidence_adjustment'] = (
            (100 - weak_topics['confidence_score'].fillna(50)) / 100
        )
        
        # Composite score calculation
        weak_topics['weakness_score'] = (
            weak_topics['error_rate'].fillna(50) * 0.3 +
            weak_topics['mastery_gap'] * 0.3 +
            weak_topics['difficulty'] * 10 * 0.2 +
            weak_topics['recency_factor'] * 20 * 0.2
        ) * weak_topics['confidence_adjustment']
        
        # Add priority levels with more granularity
        weak_topics['priority'] = weak_topics.apply(self._determine_priority, axis=1)
        
        # Generate insights for each topic
        weak_topics['insights'] = weak_topics.apply(self._generate_topic_insights, axis=1)
        
        return weak_topics.sort_values('weakness_score', ascending=False)
    
    def _calculate_recency_factor(self, last_practiced) -> float:
        """Calculate how recently a topic was practiced"""
        if pd.isna(last_practiced):
            return 1.0  # Never practiced - high priority
        
        try:
            last_date = pd.to_datetime(last_practiced)
            days_ago = (datetime.now() - last_date).days
            
            if days_ago <= 1:
                return 0.2  # Practiced yesterday
            elif days_ago <= 3:
                return 0.4  # Practiced within 3 days
            elif days_ago <= 7:
                return 0.6  # Practiced within a week
            elif days_ago <= 14:
                return 0.8  # Practiced within two weeks
            else:
                return 1.0  # Not practiced recently
        except:
            return 0.5
    
    def _determine_priority(self, row) -> str:
        """Determine priority level with more granularity"""
        score = row['weakness_score']
        error_rate = row.get('error_rate', 0)
        mastery = row.get('current_mastery', 0)
        
        if score >= 70 or error_rate >= 80 or mastery < 20:
            return 'Critical'
        elif score >= 50 or error_rate >= 60 or mastery < 40:
            return 'High'
        elif score >= 30 or error_rate >= 40 or mastery < 60:
            return 'Medium'
        elif score >= 15 or error_rate >= 20:
            return 'Low'
        else:
            return 'Review'
    
    def _generate_topic_insights(self, row) -> str:
        """Generate specific insights for each topic"""
        insights = []
        
        error_rate = row.get('error_rate', 0)
        mastery = row.get('current_mastery', 0)
        avg_time = row.get('avg_time_spent', 0)
        confidence = row.get('confidence_score', 50)
        
        if error_rate > 70:
            insights.append("🔴 Conceptual understanding needs work")
        elif error_rate > 50:
            insights.append("🟡 Practice more to improve accuracy")
        
        if mastery < 30:
            insights.append("📚 Start with basic concepts")
        elif mastery < 60:
            insights.append("📈 Moving to intermediate level")
        
        if avg_time and avg_time > 120:
            insights.append("⏱️ Work on speed - try timed practice")
        
        if confidence < 40:
            insights.append("💪 Build confidence with easier questions")
        
        return " | ".join(insights) if insights else "✅ On track, keep practicing"
    
    def identify_error_patterns(self, student_id: int, test_id: Optional[int] = None) -> Tuple[Dict, List]:
        """
        Identify patterns in errors using advanced analytics
        """
        patterns = {
            'careless_mistakes': 0,
            'conceptual_gaps': 0,
            'time_pressure_errors': 0,
            'calculation_errors': 0
        }
        
        insights = []
        
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            if test_id:
                # Analyze specific test
                cursor.execute("""
                    SELECT q.*, a.is_correct, a.time_spent, a.confidence_level
                    FROM answers a
                    JOIN questions q ON a.question_id = q.id
                    WHERE a.test_id = ?
                """, (test_id,))
            else:
                # Analyze all recent tests
                cursor.execute("""
                    SELECT q.*, a.is_correct, a.time_spent, a.confidence_level
                    FROM answers a
                    JOIN questions q ON a.question_id = q.id
                    JOIN tests t ON a.test_id = t.id
                    WHERE t.student_id = ?
                    ORDER BY a.answered_at DESC
                    LIMIT 50
                """, (student_id,))
            
            answers = cursor.fetchall()
            
            if not answers:
                return patterns, ["No data available for analysis"]
            
            # Analyze each answer
            for ans in answers:
                # Check for time pressure errors
                if not ans['is_correct'] and ans['time_spent'] < 30:
                    patterns['time_pressure_errors'] += 1
                
                # Check for careless mistakes (quick wrong answers on easy questions)
                if not ans['is_correct'] and ans['difficulty'] <= 2 and ans['time_spent'] < 45:
                    patterns['careless_mistakes'] += 1
                
                # Check for conceptual gaps (wrong answers on same topic repeatedly)
                if not ans['is_correct']:
                    cursor.execute("""
                        SELECT COUNT(*) as wrong_count
                        FROM answers a2
                        JOIN questions q2 ON a2.question_id = q2.id
                        WHERE q2.topic_id = ? AND a2.is_correct = 0
                    """, (ans['topic_id'],))
                    wrong_count = cursor.fetchone()[0] if cursor.fetchone() else 0
                    
                    if wrong_count > 3:
                        patterns['conceptual_gaps'] += 1
                
                # Check for calculation errors (medium difficulty, reasonable time, wrong)
                if not ans['is_correct'] and ans['difficulty'] == 3 and 60 <= ans['time_spent'] <= 120:
                    patterns['calculation_errors'] += 1
            
            # Normalize patterns
            total = len(answers)
            if total > 0:
                for key in patterns:
                    patterns[key] = round((patterns[key] / total) * 100, 2)
            
            # Generate insights
            if patterns['careless_mistakes'] > 30:
                insights.append("You're making many careless mistakes. Try the 'Pause & Check' technique before submitting answers.")
            
            if patterns['time_pressure_errors'] > 25:
                insights.append("Time pressure affects your accuracy. Practice with timed quizzes to improve speed.")
            
            if patterns['conceptual_gaps'] > 40:
                insights.append("Focus on understanding core concepts. Review theory before attempting practice questions.")
            
            if patterns['calculation_errors'] > 20:
                insights.append("Strengthen your calculation skills with mental math exercises.")
            
            if patterns['time_pressure_errors'] < 10 and patterns['careless_mistakes'] < 15:
                insights.append("Excellent! You're showing good control over errors. Keep challenging yourself with harder questions.")
        
        return patterns, insights
    
    def predict_performance(self, student_id: int, days_ahead: int = 7) -> Dict:
        """
        Predict future performance based on historical data
        """
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get historical performance
            cursor.execute("""
                SELECT 
                    test_date,
                    100.0 * total_score / max_score as score
                FROM tests
                WHERE student_id = ?
                ORDER BY test_date
            """, (student_id,))
            
            history = cursor.fetchall()
            
            if len(history) < 3:
                return {
                    'predicted_score': None,
                    'trend': 'insufficient_data',
                    'message': 'Take more tests to enable predictions',
                    'confidence': 0
                }
            
            # Simple trend analysis
            scores = [h[1] for h in history]  # Fixed: using index instead of key
            dates = [pd.to_datetime(h[0]) for h in history]
            
            # Calculate moving average
            window = min(3, len(scores))
            ma = np.convolve(scores, np.ones(window)/window, mode='valid')
            
            # Calculate trend
            if len(ma) >= 2:
                trend_slope = (ma[-1] - ma[-2]) / (dates[-1] - dates[-2]).days if len(dates) > 1 else 0
            else:
                trend_slope = 0
            
            # Predict future score with confidence interval
            last_score = scores[-1]
            avg_improvement = np.mean(np.diff(scores)) if len(scores) > 1 else 0
            
            predicted = last_score + (avg_improvement * days_ahead)
            predicted = min(100, max(0, predicted))
            
            # Calculate confidence based on data consistency
            score_std = np.std(scores)
            confidence = max(0, min(100, 100 - (score_std * 2)))
            
            return {
                'predicted_score': round(predicted, 2),
                'confidence': round(confidence, 2),
                'trend': 'improving' if avg_improvement > 0 else 'declining' if avg_improvement < 0 else 'stable',
                'message': self._get_prediction_message(predicted, confidence, avg_improvement)
            }
    
    def _get_prediction_message(self, predicted: float, confidence: float, trend: float) -> str:
        """Generate user-friendly prediction message"""
        if predicted >= 90:
            return "You're on track for excellence! Keep up the great work."
        elif predicted >= 75:
            return "Good progress! With consistent effort, you'll reach your goals."
        elif predicted >= 60:
            return "You're improving steadily. Focus on weak areas to boost your score."
        else:
            if trend > 0:
                return "You're showing improvement. Keep practicing to build momentum."
            else:
                return "Consider adjusting your study strategy. Focus on fundamentals first."