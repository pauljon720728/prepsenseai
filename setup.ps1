# setup.ps1
Write-Host "🔧 PrepSenseAI Setup Script" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

# Step 1: Check current directory
Write-Host "`n📂 Current directory: $pwd" -ForegroundColor Yellow

# Step 2: List Python files
Write-Host "`n📋 Python files in directory:" -ForegroundColor Yellow
Get-ChildItem *.py

# Step 3: Check if init_db.py exists
if (-not (Test-Path "init_db.py")) {
    Write-Host "`n❌ init_db.py not found! Creating it now..." -ForegroundColor Red
    # Create init_db.py (content from above)
    # ... (paste the content from Step 2)
}

# Step 4: Initialize database
Write-Host "`n🗄️ Initializing database..." -ForegroundColor Yellow
python init_db.py

# Step 5: Run the app
Write-Host "`n🚀 Starting PrepSenseAI..." -ForegroundColor Green
Write-Host "The app will open in your browser at http://localhost:8501" -ForegroundColor Green
streamlit run app.py