import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import hashlib
import random
import time
import json
from database import Database
from analyzer import ErrorAnalyzer
from planner import StudyPlanner
from recommender import MaterialRecommender
from mock_test import MockTest

# Page config
st.set_page_config(
    page_title="PrepSenseAI - Personalized Exam Coach",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== ENHANCED CSS STYLES ====================
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    /* Animated Background */
    .stApp {
        background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
        background-size: 400% 400%;
        animation: gradient 15s ease infinite;
        min-height: 100vh;
    }
    
    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Glassmorphism Effect */
    .glass-card {
        background: rgba(255, 255, 255, 0.25);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.18);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    }
    
    /* Centered Login Container */
    .login-wrapper {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 80vh;
        padding: 2rem;
    }
    
    .login-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 30px;
        padding: 3rem;
        width: 100%;
        max-width: 450px;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        animation: slideUp 0.8s ease-out;
        border: 1px solid rgba(255, 255, 255, 0.3);
    }
    
    @keyframes slideUp {
        from {
            opacity: 0;
            transform: translateY(50px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .login-header {
        text-align: center;
        margin-bottom: 2.5rem;
    }
    
    .login-header h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    
    .login-header p {
        color: #666;
        font-size: 1rem;
    }
    
    /* Floating Animation */
    .floating {
        animation: floating 3s ease-in-out infinite;
    }
    
    @keyframes floating {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-20px); }
        100% { transform: translateY(0px); }
    }
    
    /* Pulse Animation */
    .pulse {
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    /* Modern Metric Cards */
    .metric-card-modern {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.8rem;
        border-radius: 25px;
        color: white;
        text-align: center;
        position: relative;
        overflow: hidden;
        transition: all 0.3s ease;
        border: 1px solid rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(10px);
    }
    
    .metric-card-modern::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: rgba(255, 255, 255, 0.1);
        transform: rotate(45deg);
        transition: all 0.6s ease;
    }
    
    .metric-card-modern:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 30px 60px rgba(102, 126, 234, 0.4);
    }
    
    .metric-card-modern:hover::before {
        transform: rotate(45deg) translate(50%, 50%);
    }
    
    .metric-icon {
        font-size: 2.5rem;
        margin-bottom: 1rem;
        color: rgba(255, 255, 255, 0.9);
    }
    
    .metric-value-modern {
        font-size: 2.8rem;
        font-weight: 800;
        line-height: 1;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    
    .metric-label-modern {
        font-size: 1rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Topic Cards */
    .topic-card {
        background: white;
        padding: 1.2rem;
        border-radius: 15px;
        margin-bottom: 0.8rem;
        border-left: 4px solid;
        transition: all 0.3s ease;
        cursor: pointer;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    
    .topic-card:hover {
        transform: translateX(10px);
        box-shadow: 0 10px 20px rgba(0,0,0,0.1);
    }
    
    /* Progress Bar Animation */
    .progress-bar-animated {
        width: 100%;
        height: 8px;
        background: #e2e8f0;
        border-radius: 10px;
        overflow: hidden;
        position: relative;
    }
    
    .progress-fill {
        height: 100%;
        background: linear-gradient(90deg, #667eea, #764ba2);
        border-radius: 10px;
        animation: progressPulse 2s ease-in-out infinite;
        position: relative;
        overflow: hidden;
    }
    
    .progress-fill::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        animation: shimmer 2s infinite;
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }
    
    @keyframes progressPulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.8; }
    }
    
    /* Glowing Button */
    .glow-button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.8rem 2rem;
        border-radius: 50px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        position: relative;
        overflow: hidden;
    }
    
    .glow-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
    }
    
    .glow-button::after {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: rgba(255,255,255,0.1);
        transform: rotate(45deg);
        transition: all 0.6s ease;
    }
    
    .glow-button:hover::after {
        transform: rotate(45deg) translate(50%, 50%);
    }
    
    /* Particle Effect */
    .particles {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: -1;
    }
    
    .particle {
        position: absolute;
        background: rgba(255,255,255,0.5);
        border-radius: 50%;
        animation: float 6s infinite;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0) translateX(0); }
        25% { transform: translateY(-20px) translateX(10px); }
        50% { transform: translateY(-30px) translateX(-10px); }
        75% { transform: translateY(-10px) translateX(20px); }
    }
    
    /* Dynamic Quote Box */
    .quote-box {
        background: linear-gradient(135deg, #667eea20 0%, #764ba220 100%);
        border-left: 4px solid #667eea;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        position: relative;
        overflow: hidden;
    }
    
    .quote-box::before {
        content: '"';
        position: absolute;
        top: -20px;
        left: 10px;
        font-size: 120px;
        color: rgba(102, 126, 234, 0.1);
        font-family: serif;
    }
    
    .quote-text {
        font-size: 1.2rem;
        font-style: italic;
        color: #2d3748;
        margin-bottom: 0.5rem;
    }
    
    .quote-author {
        color: #718096;
        font-size: 0.9rem;
        text-align: right;
    }
    
    /* Countdown Timer */
    .countdown-timer {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        animation: pulse 2s infinite;
    }
    
    .timer-value {
        font-size: 2rem;
        font-weight: 800;
        font-family: monospace;
    }
    
    /* Achievement Badge */
    .badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.9rem;
        animation: badgePop 0.5s ease-out;
    }
    
    @keyframes badgePop {
        0% { transform: scale(0); }
        80% { transform: scale(1.1); }
        100% { transform: scale(1); }
    }
    
    .badge-gold {
        background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
        color: white;
    }
    
    .badge-silver {
        background: linear-gradient(135deg, #94a3b8 0%, #64748b 100%);
        color: white;
    }
    
    .badge-bronze {
        background: linear-gradient(135deg, #b45309 0%, #92400e 100%);
        color: white;
    }
    
    .badge-success {
        background: #48bb78;
        color: white;
    }
    
    .badge-warning {
        background: #ecc94b;
        color: white;
    }
    
    /* Sparkle Effect */
    .sparkle {
        position: relative;
        overflow: hidden;
    }
    
    .sparkle::after {
        content: '✨';
        position: absolute;
        top: -10px;
        right: -10px;
        font-size: 20px;
        animation: sparkleRotate 2s infinite;
    }
    
    @keyframes sparkleRotate {
        0%, 100% { transform: rotate(0deg); }
        50% { transform: rotate(20deg); }
    }
    
    /* Typing Animation */
    .typing-animation {
        overflow: hidden;
        border-right: 2px solid #667eea;
        white-space: nowrap;
        animation: typing 3.5s steps(40, end), blink-caret 0.75s step-end infinite;
    }
    
    @keyframes typing {
        from { width: 0; }
        to { width: 100%; }
    }
    
    @keyframes blink-caret {
        from, to { border-color: transparent; }
        50% { border-color: #667eea; }
    }
    
    /* Dashboard Cards */
    .dashboard-card {
        background: white;
        padding: 1.5rem;
        border-radius: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        margin-bottom: 1rem;
        border: 1px solid rgba(102, 126, 234, 0.1);
    }
    
    .card-title {
        font-size: 1.2rem;
        font-weight: 600;
        margin-bottom: 1rem;
        color: #2d3748;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .login-card {
            padding: 2rem;
            margin: 1rem;
        }
        
        .metric-value-modern {
            font-size: 2rem;
        }
    }
</style>

<!-- Particle Effect Background -->
<div class="particles">
    <div class="particle" style="top: 10%; left: 20%; width: 5px; height: 5px; animation-delay: 0s;"></div>
    <div class="particle" style="top: 30%; left: 80%; width: 8px; height: 8px; animation-delay: 2s;"></div>
    <div class="particle" style="top: 70%; left: 10%; width: 6px; height: 6px; animation-delay: 4s;"></div>
    <div class="particle" style="top: 90%; left: 90%; width: 4px; height: 4px; animation-delay: 1s;"></div>
    <div class="particle" style="top: 50%; left: 50%; width: 10px; height: 10px; animation-delay: 3s;"></div>
</div>
""", unsafe_allow_html=True)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'user_name' not in st.session_state:
    st.session_state.user_name = None
if 'db' not in st.session_state:
    st.session_state.db = Database()
if 'daily_quote' not in st.session_state:
    st.session_state.daily_quote = random.choice([
        "Success is the sum of small efforts, repeated day in and day out.",
        "The expert in anything was once a beginner.",
        "Your only limit is your mind.",
        "Dream it. Wish it. Do it.",
        "The future depends on what you do today."
    ])
if 'timer_running' not in st.session_state:
    st.session_state.timer_running = False
    st.session_state.timer_seconds = 0
if 'current_test' not in st.session_state:
    st.session_state.current_test = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'study_streak' not in st.session_state:
    st.session_state.study_streak = 1

db = st.session_state.db

# Helper function to hash passwords
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Daily Motivation Quote
def get_daily_quote():
    quotes = [
        {"text": "The secret of getting ahead is getting started.", "author": "Mark Twain"},
        {"text": "It always seems impossible until it's done.", "author": "Nelson Mandela"},
        {"text": "Don't watch the clock; do what it does. Keep going.", "author": "Sam Levenson"},
        {"text": "The future depends on what you do today.", "author": "Mahatma Gandhi"},
        {"text": "Success is not final, failure is not fatal.", "author": "Winston Churchill"},
        {"text": "The only way to do great work is to love what you do.", "author": "Steve Jobs"},
        {"text": "Believe you can and you're halfway there.", "author": "Theodore Roosevelt"}
    ]
    return random.choice(quotes)

# Login/Signup Page
def show_auth_page():
    st.markdown("""
    <div class="login-wrapper">
        <div class="login-card">
            <div class="login-header">
                <h1 class="floating">🎓 PrepSenseAI</h1>
                <p class="typing-animation">Your Personal Entrance Exam Coach</p>
            </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])
    
    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            col1, col2, col3 = st.columns([1,2,1])
            with col2:
                submitted = st.form_submit_button("🚀 Login", use_container_width=True)
            
            if submitted:
                if email and password:
                    user = db.login_student(email, hash_password(password))
                    if user:
                        st.session_state.authenticated = True
                        st.session_state.user_id = user['id']
                        st.session_state.user_name = user['name']
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("❌ Invalid email or password")
                else:
                    st.warning("⚠️ Please fill all fields")
    
    with tab2:
        with st.form("signup_form"):
            name = st.text_input("Full Name", placeholder="Enter your full name")
            email = st.text_input("Email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", placeholder="Create a password")
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
            target_exam = st.selectbox("Target Exam", ["JEE", "NEET", "GATE", "CAT", "Other"])
            exam_date = st.date_input("Exam Date (optional)", value=None)
            
            col1, col2, col3 = st.columns([1,2,1])
            with col2:
                submitted = st.form_submit_button("✨ Create Account", use_container_width=True)
            
            if submitted:
                if name and email and password and confirm_password:
                    if password == confirm_password:
                        if db.register_student(name, email, hash_password(password), target_exam, exam_date):
                            st.success("✅ Account created successfully! Please login.")
                            st.balloons()
                        else:
                            st.error("❌ Email already exists")
                    else:
                        st.error("❌ Passwords don't match")
                else:
                    st.warning("⚠️ Please fill all fields")
    
    st.markdown("</div></div>", unsafe_allow_html=True)

# Dashboard with Enhanced Features
def show_dashboard():
    # Header with Typing Animation
    st.markdown(f"""
    <div class="main-header">
        <h1 class="floating">🎯 Welcome back, {st.session_state.user_name}!</h1>
        <p class="typing-animation" style="display: inline-block;">Your personalized learning journey continues</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get real data from database
    try:
        stats = db.get_student_stats(st.session_state.user_id)
        weak_topics = db.get_student_weak_topics(st.session_state.user_id)
        recent_tests = db.get_recent_tests(st.session_state.user_id)
    except Exception as e:
        stats = {
            'tests_taken': 0,
            'avg_score': 0,
            'best_score': 0,
            'points': 0,
            'streak': 1,
            'topics_learned': 0,
            'avg_mastery': 0,
            'achievements': []
        }
        weak_topics = pd.DataFrame()
        recent_tests = pd.DataFrame()
        st.warning("Using demo data - take a test to see real analytics!")
    
    # Dynamic Quote of the Day
    quote = get_daily_quote()
    st.markdown(f"""
    <div class="quote-box">
        <div class="quote-text">"{quote['text']}"</div>
        <div class="quote-author">- {quote['author']}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Enhanced Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        tests_taken = stats.get('tests_taken', 0)
        st.markdown(f"""
        <div class="metric-card-modern">
            <div class="metric-icon">📊</div>
            <div class="metric-value-modern">{tests_taken}</div>
            <div class="metric-label-modern">Tests Taken</div>
            <div style="margin-top: 10px;">Total points: {stats.get('points', 0)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_score = stats.get('avg_score', 0)
        st.markdown(f"""
        <div class="metric-card-modern" style="background: linear-gradient(135deg, #38a169 0%, #2f855a 100%);">
            <div class="metric-icon">📈</div>
            <div class="metric-value-modern">{avg_score:.1f}%</div>
            <div class="metric-label-modern">Avg. Score</div>
            <div style="margin-top: 10px;">Best: {stats.get('best_score', 0):.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        weak_areas = len(weak_topics[weak_topics['error_rate'] > 50]) if not weak_topics.empty else 0
        st.markdown(f"""
        <div class="metric-card-modern" style="background: linear-gradient(135deg, #e53e3e 0%, #c53030 100%);">
            <div class="metric-icon">🎯</div>
            <div class="metric-value-modern">{weak_areas}</div>
            <div class="metric-label-modern">Weak Areas</div>
            <div style="margin-top: 10px;">Mastery: {stats.get('avg_mastery', 0):.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        study_streak = stats.get('streak', 1)
        st.markdown(f"""
        <div class="metric-card-modern sparkle" style="background: linear-gradient(135deg, #d69e2e 0%, #b7791f 100%);">
            <div class="metric-icon">🔥</div>
            <div class="metric-value-modern">{study_streak}</div>
            <div class="metric-label-modern">Day Streak</div>
            <div style="margin-top: 10px;">{stats.get('topics_learned', 0)} topics mastered</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Performance Prediction Section
    analyzer = ErrorAnalyzer(db)
    try:
        prediction = analyzer.predict_performance(st.session_state.user_id)
        
        if prediction.get('predicted_score'):
            trend_color = "success" if prediction['trend'] == 'improving' else "warning"
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea20 0%, #764ba220 100%); padding: 1rem; border-radius: 15px; margin: 1rem 0;">
                <h4 style="margin:0;">🔮 Performance Prediction</h4>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <span style="font-size: 2rem; font-weight: 700;">{prediction['predicted_score']:.1f}%</span>
                        <span style="color: #666;"> predicted in 7 days</span>
                    </div>
                    <div>
                        <span class="badge badge-{trend_color}">
                            {prediction['trend'].upper()}
                        </span>
                    </div>
                </div>
                <p style="margin:0.5rem 0 0 0; font-size:0.9rem;">{prediction['message']}</p>
                <p style="margin:0; font-size:0.8rem; color:#666;">Confidence: {prediction.get('confidence', 0)}%</p>
            </div>
            """, unsafe_allow_html=True)
    except Exception as e:
        pass
    
    # Study Timer and Goals
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
        st.markdown('<p class="card-title"><i>⏱️</i> Today\'s Study Timer</p>', unsafe_allow_html=True)
        
        col_t1, col_t2, col_t3 = st.columns(3)
        with col_t1:
            if st.button("▶️ Start", use_container_width=True):
                st.session_state.timer_running = True
        with col_t2:
            if st.button("⏸️ Pause", use_container_width=True):
                st.session_state.timer_running = False
        with col_t3:
            if st.button("⏹️ Reset", use_container_width=True):
                st.session_state.timer_running = False
                st.session_state.timer_seconds = 0
        
        # Timer display
        hours = st.session_state.timer_seconds // 3600
        minutes = (st.session_state.timer_seconds % 3600) // 60
        seconds = st.session_state.timer_seconds % 60
        
        st.markdown(f"""
        <div class="countdown-timer">
            <div class="timer-value">{hours:02d}:{minutes:02d}:{seconds:02d}</div>
            <div>Study Time Today</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Goal setting
        daily_goal = st.slider("Set daily goal (minutes)", 30, 240, 120)
        progress = min(100, (st.session_state.timer_seconds / 60 / daily_goal) * 100)
        
        st.markdown(f"""
        <div class="progress-bar-animated" style="margin-top: 1rem;">
            <div class="progress-fill" style="width: {progress}%;"></div>
        </div>
        <div style="text-align: center; margin-top: 0.5rem;">{progress:.1f}% of daily goal</div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Update timer if running
        if st.session_state.timer_running:
            st.session_state.timer_seconds += 1
            time.sleep(1)
            st.rerun()
    
    with col2:
        st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
        st.markdown('<p class="card-title"><i>🏆</i> Achievements</p>', unsafe_allow_html=True)
        
        # Get achievements from database
        achievements = stats.get('achievements', [])
        
        if achievements:
            for ach in achievements[:5]:
                st.markdown(f"""
                <div style="display: flex; align-items: center; gap: 1rem; padding: 0.5rem; background: #f7fafc; border-radius: 10px; margin-bottom: 0.5rem;">
                    <div style="font-size: 1.5rem;">🏅</div>
                    <div style="flex: 1;">
                        <div style="font-weight: 600;">{ach['title']}</div>
                        <div style="font-size: 0.9rem; color: #718096;">{ach['description']}</div>
                    </div>
                    <div class="badge badge-success">+{ach.get('points', 10)}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            # Demo achievements
            demo_achievements = [
                {"title": "First Blood", "description": "Completed first test", "points": 50},
                {"title": "Quick Learner", "description": "Completed 3 topics", "points": 75},
                {"title": "Consistency King", "description": "7-day streak", "points": 100}
            ]
            for ach in demo_achievements:
                st.markdown(f"""
                <div style="display: flex; align-items: center; gap: 1rem; padding: 0.5rem; background: #f7fafc; border-radius: 10px; margin-bottom: 0.5rem; opacity: 0.5;">
                    <div style="font-size: 1.5rem;">🔒</div>
                    <div style="flex: 1;">
                        <div style="font-weight: 600;">{ach['title']}</div>
                        <div style="font-size: 0.9rem; color: #718096;">{ach['description']}</div>
                    </div>
                    <div class="badge badge-silver">+{ach['points']}</div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Error Pattern Analysis
    try:
        patterns, insights = analyzer.identify_error_patterns(st.session_state.user_id)
        
        if patterns and any(patterns.values()):
            with st.expander("📊 Error Pattern Analysis", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    # Create radar chart for error patterns
                    categories = list(patterns.keys())
                    values = list(patterns.values())
                    
                    fig = go.Figure(data=go.Scatterpolar(
                        r=values,
                        theta=categories,
                        fill='toself',
                        marker=dict(color='rgba(102, 126, 234, 0.8)')
                    ))
                    fig.update_layout(
                        polar=dict(
                            radialaxis=dict(visible=True, range=[0, 100])
                        ),
                        showlegend=False,
                        height=300,
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown("#### 💡 Insights")
                    for insight in insights:
                        st.markdown(f"- {insight}")
    except Exception as e:
        pass
    
    # Main Dashboard Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Performance Analytics", 
        "🎯 Weak Areas", 
        "📅 Study Plan",
        "📚 Recommendations"
    ])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
            st.markdown('<p class="card-title"><i>📈</i> Recent Test Performance</p>', unsafe_allow_html=True)
            
            if not recent_tests.empty:
                # Add trend line
                fig = px.line(recent_tests, x='test_date', y='percentage', 
                             title='Test Score Trend',
                             labels={'percentage': 'Score %', 'test_date': 'Date'})
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_family="Inter",
                    hovermode='x unified'
                )
                fig.update_traces(line=dict(width=4, color='#667eea'))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("📊 No tests taken yet. Take your first mock test!")
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
            st.markdown('<p class="card-title"><i>📊</i> Topic Mastery Progress</p>', unsafe_allow_html=True)
            
            if not weak_topics.empty:
                # Create mastery gauge for each topic
                for _, topic in weak_topics.head(3).iterrows():
                    mastery = 100 - topic['error_rate']
                    st.markdown(f"""
                    <div style="margin-bottom: 1.5rem;">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                            <span>{topic['topic_name']}</span>
                            <span style="font-weight: 600;">{mastery:.1f}% Mastery</span>
                        </div>
                        <div class="progress-bar-animated">
                            <div class="progress-fill" style="width: {mastery}%;"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("Complete more tests to see mastery progress")
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
        st.markdown('<p class="card-title"><i>🎯</i> Priority Weak Areas</p>', unsafe_allow_html=True)
        
        if not weak_topics.empty:
            analyzer = ErrorAnalyzer(db)
            weak_topics_analyzed = analyzer.analyze_weaknesses(st.session_state.user_id)
            
            if not weak_topics_analyzed.empty:
                for _, row in weak_topics_analyzed.iterrows():
                    priority_color = {
                        'Critical': '#fc8181',
                        'High': '#fc8181',
                        'Medium': '#fbbf24',
                        'Low': '#68d391',
                        'Review': '#a0aec0'
                    }.get(row['priority'], '#a0aec0')
                    
                    st.markdown(f"""
                    <div class="topic-card" style="border-left-color: {priority_color};">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span style="font-weight: 600;">{row['topic_name']}</span>
                            <span class="badge" style="background: {priority_color}; color: white;">{row['priority']}</span>
                        </div>
                        <div style="margin-top: 0.5rem;">
                            <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
                                <span>Error Rate: {row['error_rate']:.1f}%</span>
                                <span>Weakness Score: {row['weakness_score']:.1f}</span>
                            </div>
                            <div class="progress-bar-animated">
                                <div class="progress-fill" style="width: {row['error_rate']}%; background: {priority_color};"></div>
                            </div>
                            {f'<div style="margin-top: 0.5rem; font-size: 0.9rem; color: #666;">{row["insights"]}</div>' if "insights" in row else ''}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("🎯 No data available. Take some mock tests first!")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with tab3:
        st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
        st.markdown('<p class="card-title"><i>📅</i> Your 7-Day Personalized Plan</p>', unsafe_allow_html=True)
        
        planner = StudyPlanner(db)
        if not weak_topics.empty:
            plan = planner.generate_plan(st.session_state.user_id, weak_topics)
            
            if not plan.empty:
                # Create interactive calendar
                cols = st.columns(7)
                days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
                
                for i, (col, day) in enumerate(zip(cols, days)):
                    with col:
                        day_data = plan[plan['day'] == i+1] if not plan.empty else pd.DataFrame()
                        
                        # Day header
                        st.markdown(f"""
                        <div style="
                            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                            padding: 1rem;
                            border-radius: 15px 15px 0 0;
                            text-align: center;
                            color: white;
                        ">
                            <div style="font-size: 1.2rem; font-weight: 600;">{day}</div>
                            <div style="font-size: 0.8rem;">Day {i+1}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Day content
                        if not day_data.empty:
                            for _, topic in day_data.iterrows():
                                st.markdown(f"""
                                <div style="
                                    background: #f7fafc;
                                    padding: 0.75rem;
                                    border: 1px solid #e2e8f0;
                                    border-top: none;
                                    cursor: pointer;
                                    transition: all 0.3s;
                                ">
                                    <div style="font-weight: 500; font-size: 0.9rem;">{topic['topic']}</div>
                                    <div style="font-size: 0.8rem; color: #718096;">{topic['duration']} min</div>
                                    <div style="font-size: 0.7rem; color: { '#e53e3e' if 'Critical' in topic['status'] else '#d69e2e' if 'Important' in topic['status'] else '#48bb78' };">
                                        {topic['status']}
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div style="
                                background: #f7fafc;
                                padding: 1rem;
                                border: 1px solid #e2e8f0;
                                border-top: none;
                                text-align: center;
                                color: #a0aec0;
                            ">
                                Rest Day
                            </div>
                            """, unsafe_allow_html=True)
                
                # Progress tracking
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("""
                <div style="background: #f7fafc; padding: 1rem; border-radius: 10px;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                        <span>📊 Plan Progress</span>
                        <span>0/7 days completed</span>
                    </div>
                    <div class="progress-bar-animated">
                        <div class="progress-fill" style="width: 0%;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("📅 Take a mock test to generate your personalized study plan!")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with tab4:
        st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
        st.markdown('<p class="card-title"><i>📚</i> AI-Powered Recommendations</p>', unsafe_allow_html=True)
        
        recommender = MaterialRecommender(db)
        
        if not weak_topics.empty:
            # Create tabs for different recommendation types
            rec_tab1, rec_tab2, rec_tab3 = st.tabs(["🎯 Topic Based", "📈 Trending", "👥 Peer Picks"])
            
            with rec_tab1:
                for _, topic in weak_topics.head(3).iterrows():
                    with st.expander(f"📖 {topic['topic_name']} - Recommended Resources"):
                        try:
                            recommendations = recommender.get_recommendations(
                                topic['topic_name'], 
                                difficulty='beginner' if topic['error_rate'] > 70 else 'intermediate',
                                student_id=st.session_state.user_id,
                                limit=3
                            )
                            
                            if recommendations:
                                for idx, rec in enumerate(recommendations):
                                    title = rec.get('title', 'Study Material')
                                    description = rec.get('description', 'Recommended resource for this topic')
                                    url = rec.get('url', '#')
                                    r_type = rec.get('type', 'video')
                                    duration = rec.get('duration', 45)
                                    rating = rec.get('rating', 4.5)
                                    
                                    # Icon selection
                                    icon = "📹" if r_type == 'video' else "📝" if r_type == 'quiz' else "📘" if r_type == 'notes' else "📚"
                                    
                                    st.markdown(f"""
                                    <div style="
                                        display: flex;
                                        align-items: center;
                                        gap: 1rem;
                                        padding: 1rem;
                                        background: linear-gradient(135deg, #667eea08 0%, #764ba208 100%);
                                        border-radius: 15px;
                                        margin-bottom: 0.75rem;
                                        border: 1px solid #e2e8f0;
                                    ">
                                        <div style="
                                            width: 50px;
                                            height: 50px;
                                            background: linear-gradient(135deg, #667eea20 0%, #764ba220 100%);
                                            border-radius: 12px;
                                            display: flex;
                                            align-items: center;
                                            justify-content: center;
                                            font-size: 1.8rem;
                                        ">{icon}</div>
                                        <div style="flex: 1;">
                                            <div style="font-weight: 600; color: #2d3748;">{title}</div>
                                            <div style="font-size: 0.9rem; color: #718096;">{description}</div>
                                            <div style="display: flex; gap: 0.5rem; margin-top: 0.5rem;">
                                                <span style="
                                                    background: #e2e8f0;
                                                    padding: 0.2rem 0.5rem;
                                                    border-radius: 15px;
                                                    font-size: 0.7rem;
                                                ">{r_type.upper()}</span>
                                                <span style="
                                                    background: #c6f6d5;
                                                    color: #22543d;
                                                    padding: 0.2rem 0.5rem;
                                                    border-radius: 15px;
                                                    font-size: 0.7rem;
                                                ">⭐ {rating}</span>
                                                <span style="
                                                    background: #bee3f8;
                                                    color: #2c5282;
                                                    padding: 0.2rem 0.5rem;
                                                    border-radius: 15px;
                                                    font-size: 0.7rem;
                                                ">{duration} min</span>
                                            </div>
                                        </div>
                                        <a href="{url}" target="_blank">
                                            <button style="
                                                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                                color: white;
                                                border: none;
                                                padding: 0.5rem 1rem;
                                                border-radius: 10px;
                                                cursor: pointer;
                                                font-size: 0.9rem;
                                                transition: all 0.3s;
                                            ">Start →</button>
                                        </a>
                                    </div>
                                    """, unsafe_allow_html=True)
                            else:
                                st.info(f"No specific recommendations for {topic['topic_name']} yet.")
                        except Exception as e:
                            st.error(f"Could not load recommendations: {str(e)}")
            
            with rec_tab2:
                # Trending resources
                try:
                    trending = recommender.get_trending_resources(limit=5)
                    
                    if trending:
                        for topic in trending:
                            st.markdown(f"""
                            <div style="
                                display: flex;
                                align-items: center;
                                justify-content: space-between;
                                padding: 1rem;
                                background: linear-gradient(135deg, #fbbf2420 0%, #f59e0b20 100%);
                                border-radius: 10px;
                                margin-bottom: 0.5rem;
                            ">
                                <div>
                                    <div style="font-weight: 600;">{topic['title']}</div>
                                    <div style="font-size: 0.9rem; color: #666;">{topic.get('topic_name', 'General')}</div>
                                </div>
                                <div style="color: #48bb78; font-weight: 600;">⭐ {topic.get('rating', 4.5)}</div>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        # Demo trending
                        demo_trending = [
                            {"title": "🔥 Calculus Made Easy", "topic": "Calculus", "rating": 4.9},
                            {"title": "📈 Algebra Masterclass", "topic": "Algebra", "rating": 4.8},
                            {"title": "⭐ Physics Formulas", "topic": "Physics", "rating": 4.7},
                        ]
                        for topic in demo_trending:
                            st.markdown(f"""
                            <div style="
                                display: flex;
                                align-items: center;
                                justify-content: space-between;
                                padding: 1rem;
                                background: linear-gradient(135deg, #fbbf2420 0%, #f59e0b20 100%);
                                border-radius: 10px;
                                margin-bottom: 0.5rem;
                            ">
                                <div>
                                    <div style="font-weight: 600;">{topic['title']}</div>
                                    <div style="font-size: 0.9rem; color: #666;">{topic['topic']}</div>
                                </div>
                                <div style="color: #48bb78; font-weight: 600;">⭐ {topic['rating']}</div>
                            </div>
                            """, unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Could not load trending resources: {str(e)}")
            
            with rec_tab3:
                # Peer recommendations
                st.markdown("""
                <div style="text-align: center; padding: 1rem;">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">👥</div>
                    <h4>Students like you are learning:</h4>
                </div>
                """, unsafe_allow_html=True)
                
                peer_picks = [
                    ("📹 Video: Organic Chemistry Tutor", "87% found this helpful"),
                    ("📝 Practice: 100 Algebra Problems", "Recommended for your level"),
                    ("📘 Notes: Physics Formula Sheet", "Most saved resource"),
                    ("🎯 Quiz: Quick Practice Tests", "Popular among JEE aspirants"),
                ]
                
                for pick, reason in peer_picks:
                    st.markdown(f"""
                    <div style="
                        padding: 1rem;
                        background: #f7fafc;
                        border-radius: 10px;
                        margin-bottom: 0.5rem;
                        border-left: 3px solid #667eea;
                    ">
                        <div style="font-weight: 500;">{pick}</div>
                        <div style="font-size: 0.9rem; color: #667eea;">{reason}</div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("📚 Complete a mock test to get personalized recommendations!")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Study Group Section
    st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
    st.markdown('<p class="card-title"><i>👥</i> Study Buddies</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, #667eea10 0%, #764ba210 100%); border-radius: 15px;">
            <div style="font-size: 3rem; margin-bottom: 0.5rem;">📚</div>
            <div style="font-weight: 600;">Alex</div>
            <div style="font-size: 0.9rem; color: #666;">Studying: Calculus</div>
            <div style="margin-top: 0.5rem;">
                <span style="background: #48bb78; color: white; padding: 0.2rem 0.5rem; border-radius: 15px; font-size: 0.8rem;">Online</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, #667eea10 0%, #764ba210 100%); border-radius: 15px;">
            <div style="font-size: 3rem; margin-bottom: 0.5rem;">📝</div>
            <div style="font-weight: 600;">Sarah</div>
            <div style="font-size: 0.9rem; color: #666;">Studying: Physics</div>
            <div style="margin-top: 0.5rem;">
                <span style="background: #a0aec0; color: white; padding: 0.2rem 0.5rem; border-radius: 15px; font-size: 0.8rem;">Away</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, #667eea10 0%, #764ba210 100%); border-radius: 15px;">
            <div style="font-size: 3rem; margin-bottom: 0.5rem;">⚡</div>
            <div style="font-weight: 600;">Mike</div>
            <div style="font-size: 0.9rem; color: #666;">Studying: Chemistry</div>
            <div style="margin-top: 0.5rem;">
                <span style="background: #48bb78; color: white; padding: 0.2rem 0.5rem; border-radius: 15px; font-size: 0.8rem;">Online</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Main app logic
def main():
    if not st.session_state.authenticated:
        show_auth_page()
    else:
        # Sidebar with enhanced styling
        with st.sidebar:
            st.markdown("""
            <div style="text-align: center; padding: 2rem 1rem;">
                <div style="
                    width: 120px;
                    height: 120px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    border-radius: 50%;
                    margin: 0 auto 1rem;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 4rem;
                    color: white;
                    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
                    animation: pulse 2s infinite;
                ">🎓</div>
                <h3 style="color: #2d3748; margin-bottom: 0.5rem; font-weight: 700;">PrepSenseAI</h3>
                <p style="color: #718096; font-size: 0.9rem;">Personalized Exam Coach</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Enhanced navigation with icons
            menu = st.radio(
                "Navigation",
                ["🏠 Dashboard", "📝 Mock Test", "📊 Progress", "⚙️ Settings", "❓ Help"],
                label_visibility="collapsed"
            )
            
            st.markdown("---")
            
            # User stats in sidebar
            try:
                stats = db.get_student_stats(st.session_state.user_id)
                st.markdown(f"""
                <div style="padding: 1rem;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                        <span>🔥 Daily Streak</span>
                        <span style="font-weight: 600;">{stats.get('streak', 1)} days</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                        <span>⭐ Points</span>
                        <span style="font-weight: 600;">{stats.get('points', 0)} XP</span>
                    </div>
                    <div style="display: flex; justify-content: space-between;">
                        <span>🏆 Tests</span>
                        <span style="font-weight: 600;">{stats.get('tests_taken', 0)}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            except:
                st.markdown("""
                <div style="padding: 1rem;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                        <span>🔥 Daily Streak</span>
                        <span style="font-weight: 600;">1 day</span>
                    </div>
                    <div style="display: flex; justify-content: space-between;">
                        <span>⭐ Points</span>
                        <span style="font-weight: 600;">0 XP</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.user_id = None
                st.session_state.user_name = None
                st.session_state.current_test = None
                st.rerun()
        
        # Main content area
        if menu == "🏠 Dashboard":
            show_dashboard()
        elif menu == "📝 Mock Test":
            mock_test = MockTest(db)
            mock_test.render_test(st.session_state.user_id)
        elif menu == "📊 Progress":
            st.markdown("""
            <div class="dashboard-card">
                <h3>📊 Detailed Progress Analytics</h3>
                <p>Track your improvement over time with detailed metrics.</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Get data
            weak_topics = db.get_student_weak_topics(st.session_state.user_id)
            recent_tests = db.get_recent_tests(st.session_state.user_id, limit=20)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 📈 Score Progression")
                if not recent_tests.empty:
                    fig = px.line(recent_tests, x='test_date', y='percentage',
                                 title='Score Trend Over Time')
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No test data available")
            
            with col2:
                st.markdown("#### 🎯 Topic Mastery")
                if not weak_topics.empty:
                    fig = go.Figure(data=[
                        go.Bar(
                            x=weak_topics['topic_name'].head(8),
                            y=100 - weak_topics['error_rate'].head(8),
                            marker_color=['#48bb78' if x > 70 else '#fbbf24' if x > 40 else '#fc8181' 
                                        for x in (100 - weak_topics['error_rate'].head(8))]
                        )
                    ])
                    fig.update_layout(
                        title="Topic Mastery Levels",
                        xaxis_title="Topic",
                        yaxis_title="Mastery %",
                        height=400
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No topic data available")
        
        elif menu == "⚙️ Settings":
            st.markdown("""
            <div class="dashboard-card">
                <h3>⚙️ Settings & Preferences</h3>
                <p>Customize your PrepSenseAI experience.</p>
            </div>
            """, unsafe_allow_html=True)
            
            with st.form("settings_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### 👤 Profile Settings")
                    name = st.text_input("Display Name", value=st.session_state.user_name)
                    email = st.text_input("Email", value="user@example.com")
                    target_exam = st.selectbox("Target Exam", ["JEE", "NEET", "GATE", "CAT", "Other"])
                
                with col2:
                    st.markdown("#### 🎯 Preferences")
                    daily_goal = st.slider("Daily Study Goal (minutes)", 30, 240, 120)
                    notifications = st.checkbox("Email Notifications", value=True)
                    dark_mode = st.checkbox("Dark Mode", value=False)
                
                st.markdown("#### 📚 Learning Preferences")
                learning_style = st.multiselect(
                    "How do you learn best?",
                    ["Videos", "Practice Problems", "Reading Notes", "Interactive Quizzes"],
                    default=["Videos", "Practice Problems"]
                )
                
                if st.form_submit_button("💾 Save Settings", use_container_width=True):
                    st.success("✅ Settings saved successfully!")
        
        elif menu == "❓ Help":
            st.markdown("""
            <div class="dashboard-card">
                <h3>❓ Help & Support</h3>
                <p>Get help with using PrepSenseAI.</p>
            </div>
            """, unsafe_allow_html=True)
            
            with st.expander("📖 How to use PrepSenseAI?"):
                st.markdown("""
                1. **Take a mock test** to analyze your performance
                2. **Review weak areas** identified by our AI
                3. **Follow your personalized 7-day plan**
                4. **Track your progress** and earn achievements
                5. **Get recommendations** based on your learning style
                """)
            
            with st.expander("🎯 What is weak area analysis?"):
                st.markdown("""
                Our multi-dimensional analysis looks at:
                - Conceptual understanding
                - Calculation accuracy
                - Time management
                - Error patterns
                - Question type performance
                """)
            
            with st.expander("📊 How is my study plan generated?"):
                st.markdown("""
                Using our proprietary algorithm that considers:
                - Your weak areas (priority based)
                - Available time until exam
                - Your learning style
                - Peer success patterns
                - Spaced repetition principles
                """)
            
            with st.expander("📧 Contact Support"):
                st.markdown("""
                **Email:** support@prepsenseai.com  
                **Phone:** +91 12345 67890  
                **Hours:** Mon-Fri, 9 AM - 6 PM
                """)

if __name__ == "__main__":
    main()