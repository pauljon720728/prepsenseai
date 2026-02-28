import streamlit as st
import random
import time
import json
from datetime import datetime
import pandas as pd

class MockTest:
    def __init__(self, db):
        self.db = db
    
    def generate_test(self, student_id, topic=None, num_questions=10, difficulty='mixed'):
        """Generate a mock test with adaptive difficulty"""
        
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            if topic and topic != "All Topics":
                # Get questions from specific topic
                cursor.execute("""
                    SELECT q.*, t.name as topic_name
                    FROM questions q
                    JOIN topics t ON q.topic_id = t.id
                    WHERE t.name LIKE ?
                    ORDER BY RANDOM()
                    LIMIT ?
                """, (f'%{topic}%', num_questions))
            else:
                # Get mixed questions with adaptive difficulty
                # Consider student's weak areas
                weak_topics_df = self.db.get_student_weak_topics(student_id)
                
                if not weak_topics_df.empty and difficulty == 'adaptive':
                    # Prioritize weak topics
                    weak_topic_ids = weak_topics_df.head(3)['topic_id'].tolist()
                    placeholders = ','.join(['?'] * len(weak_topic_ids))
                    
                    query = f"""
                        SELECT q.*, t.name as topic_name
                        FROM questions q
                        JOIN topics t ON q.topic_id = t.id
                        WHERE q.topic_id IN ({placeholders})
                        ORDER BY RANDOM()
                        LIMIT ?
                    """
                    params = weak_topic_ids + [num_questions]
                    cursor.execute(query, params)
                else:
                    # Random questions
                    cursor.execute("""
                        SELECT q.*, t.name as topic_name
                        FROM questions q
                        JOIN topics t ON q.topic_id = t.id
                        ORDER BY RANDOM()
                        LIMIT ?
                    """, (num_questions,))
            
            questions = cursor.fetchall()
            
            # Format questions for display
            formatted_questions = []
            for q in questions:
                # Parse options if they exist
                options = []
                if q[3]:  # options field
                    try:
                        options = json.loads(q[3])
                    except:
                        options = self._generate_options(q[2])  # question_text
                else:
                    # Generate dummy options for demo
                    options = self._generate_options(q[2])
                
                formatted_questions.append({
                    'id': q[0],
                    'text': q[2],
                    'options': options,
                    'correct': q[4],
                    'topic': q[8] if len(q) > 8 else "General",
                    'difficulty': q[5],
                    'explanation': q[6] if len(q) > 6 else "No explanation available"
                })
            
            return formatted_questions
    
    def _generate_options(self, question_text):
        """Generate dummy options for demo"""
        return [
            f"Option A for: {question_text[:30]}...",
            f"Option B for: {question_text[:30]}...",
            f"Option C for: {question_text[:30]}...",
            f"Option D for: {question_text[:30]}..."
        ]
    
    def render_test(self, student_id):
        """Render the mock test interface"""
        st.markdown("""
        <div class="dashboard-card">
            <h3>📝 Mock Test</h3>
            <p>Test your knowledge with adaptive questions</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Test configuration
        col1, col2, col3 = st.columns(3)
        
        with col1:
            topic = st.selectbox(
                "Topic",
                ["All Topics", "Algebra", "Geometry", "Calculus", "Physics - Mechanics"]
            )
        
        with col2:
            num_questions = st.selectbox("Number of Questions", [5, 10, 15, 20])
        
        with col3:
            difficulty = st.selectbox("Difficulty", ["adaptive", "easy", "medium", "hard"])
        
        if st.button("🚀 Start Test", use_container_width=True):
            questions = self.generate_test(
                student_id, 
                topic,
                num_questions,
                difficulty
            )
            st.session_state.current_test = {
                'questions': questions,
                'answers': [],
                'start_time': time.time(),
                'current_q': 0,
                'user_answers': {}
            }
            st.rerun()
        
        # Display test if active
        if st.session_state.current_test:
            self._render_test_interface(student_id)
    
    def _render_test_interface(self, student_id):
        """Render the active test interface"""
        test = st.session_state.current_test
        questions = test['questions']
        current_idx = test['current_q']
        
        if current_idx >= len(questions):
            self._show_results(student_id)
            return
        
        q = questions[current_idx]
        
        # Progress bar
        progress = (current_idx / len(questions)) * 100
        st.markdown(f"""
        <div class="progress-bar-animated" style="margin: 1rem 0;">
            <div class="progress-fill" style="width: {progress}%;"></div>
        </div>
        <div style="text-align: center;">Question {current_idx + 1} of {len(questions)}</div>
        """, unsafe_allow_html=True)
        
        # Question card
        st.markdown(f"""
        <div style="
            background: white;
            padding: 2rem;
            border-radius: 15px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin: 1rem 0;
        ">
            <div style="display: flex; justify-content: space-between; margin-bottom: 1rem;">
                <span style="background: #667eea; color: white; padding: 0.2rem 1rem; border-radius: 20px;">
                    {q['topic']}
                </span>
                <span style="background: #f7fafc; padding: 0.2rem 1rem; border-radius: 20px;">
                    Difficulty: {'⭐' * q['difficulty']}
                </span>
            </div>
            <h4>{q['text']}</h4>
        </div>
        """, unsafe_allow_html=True)
        
        # Options
        st.markdown("### Select your answer:")
        
        # Create radio buttons for options
        selected = st.radio(
            "Options",
            q['options'],
            key=f"q_{q['id']}",
            label_visibility="collapsed",
            index=None
        )
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("⏮️ Previous", disabled=current_idx == 0):
                test['current_q'] -= 1
                st.rerun()
        
        with col2:
            if st.button("Save & Next", type="primary"):
                if selected:
                    # Save answer
                    is_correct = (selected == q['correct']) or (selected.startswith(q['correct']))
                    test['user_answers'][q['id']] = {
                        'answer': selected,
                        'is_correct': is_correct,
                        'time_spent': int(time.time() - test['start_time'])
                    }
                    test['current_q'] += 1
                    st.rerun()
                else:
                    st.warning("Please select an answer before proceeding!")
        
        with col3:
            if st.button("Skip"):
                test['current_q'] += 1
                st.rerun()
    
    def _show_results(self, student_id):
        """Show test results"""
        test = st.session_state.current_test
        questions = test['questions']
        answers = test['user_answers']
        
        # Calculate score
        correct_count = sum(1 for ans in answers.values() if ans['is_correct'])
        total = len(questions)
        percentage = (correct_count / total) * 100
        
        st.balloons()
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 3rem;
            border-radius: 30px;
            text-align: center;
            color: white;
            margin: 2rem 0;
        ">
            <h1 style="font-size: 4rem; margin: 0;">{percentage:.1f}%</h1>
            <p style="font-size: 1.5rem;">You got {correct_count} out of {total} correct!</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Save to database
        try:
            # Format answers for database
            db_answers = []
            for q in questions:
                if q['id'] in answers:
                    db_answers.append({
                        'question_id': q['id'],
                        'student_answer': answers[q['id']]['answer'],
                        'is_correct': answers[q['id']]['is_correct'],
                        'time_spent': answers[q['id']]['time_spent']
                    })
                else:
                    db_answers.append({
                        'question_id': q['id'],
                        'student_answer': '',
                        'is_correct': False,
                        'time_spent': 0
                    })
            
            test_id = self.db.save_test_results(
                student_id,
                db_answers,
                correct_count,
                total,
                "Mock Test",
                int(time.time() - test['start_time'])
            )
            
            st.success("✅ Test results saved successfully!")
        except Exception as e:
            st.error(f"Error saving results: {e}")
        
        # Review answers
        with st.expander("📝 Review Your Answers", expanded=True):
            for i, q in enumerate(questions):
                user_ans = answers.get(q['id'], {})
                is_correct = user_ans.get('is_correct', False)
                
                # Determine color based on correctness
                color = "#48bb78" if is_correct else "#fc8181"
                icon = "✅" if is_correct else "❌"
                
                st.markdown(f"""
                <div style="
                    background: #f7fafc;
                    padding: 1rem;
                    border-radius: 10px;
                    margin-bottom: 1rem;
                    border-left: 4px solid {color};
                ">
                    <div style="display: flex; justify-content: space-between;">
                        <span style="font-weight: 600;">Q{i+1}: {q['text'][:100]}...</span>
                        <span>{icon}</span>
                    </div>
                    <div style="margin-top: 0.5rem;">
                        <div><strong>Your answer:</strong> {user_ans.get('answer', 'Not answered')}</div>
                        <div><strong>Correct answer:</strong> {q['correct']}</div>
                        {f'<div style="margin-top: 0.5rem; background: #e2e8f0; padding: 0.5rem; border-radius: 5px;"><strong>Explanation:</strong> {q["explanation"]}</div>' if q['explanation'] else ''}
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔄 Take Another Test", use_container_width=True):
                st.session_state.current_test = None
                st.rerun()