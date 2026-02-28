# push-to-github.ps1
Write-Host "🚀 Pushing PrepSenseAI to GitHub" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

# Get GitHub username
$githubUser = Read-Host "Enter your GitHub username"

# Navigate to project folder
Set-Location C:\Users\paulj\Downloads\prepsenseai

# Initialize git
Write-Host "`n📁 Initializing git repository..." -ForegroundColor Yellow
git init

# Create .gitignore
@"
# Python
__pycache__/
*.py[cod]
*.so
.Python

# Virtual Environment
venv/
env/
ENV/
env.bak/
venv.bak/

# Database
*.db
*.sqlite
*.sqlite3

# Streamlit
.streamlit/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
"@ | Out-File -FilePath .gitignore -Encoding utf8

# Add all files
Write-Host "`n📦 Adding files to git..." -ForegroundColor Yellow
git add .

# Commit
Write-Host "`n💾 Creating commit..." -ForegroundColor Yellow
git commit -m "Initial commit: PrepSenseAI - Personalized Exam Coach"

# Set up remote
Write-Host "`n🔗 Connecting to GitHub..." -ForegroundColor Yellow
git remote add origin "https://github.com/$githubUser/prepsenseai.git"
git branch -M main

# Push
Write-Host "`n📤 Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "Note: You may be prompted to login to GitHub" -ForegroundColor Magenta
git push -u origin main

Write-Host "`n✅ Done! Your code is now on GitHub!" -ForegroundColor Green
Write-Host "View it at: https://github.com/$githubUser/prepsenseai" -ForegroundColor Cyan