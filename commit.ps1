# Fyers API Test Suite - Git Commit Script
# This script stages, commits, and pushes all changes to GitHub

Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   Fyers API Test Suite - Git Commit Script                    ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Get current directory
$currentDir = Get-Location
Write-Host "📁 Current directory: $currentDir" -ForegroundColor Yellow
Write-Host ""

# Check if we're in the right directory
if (-not (Test-Path ".git")) {
    Write-Host "❌ ERROR: Not in a git repository!" -ForegroundColor Red
    Write-Host "   Please navigate to: D:\Project\Git-AI-Projects\fyers-api-test" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Git repository found" -ForegroundColor Green
Write-Host ""

# Step 1: Check git status
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "STEP 1: Checking git status" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

git status --short
Write-Host ""

# Step 2: Stage all changes
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "STEP 2: Staging all changes (git add .)" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

git add .
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ All files staged successfully" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to stage files" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 3: Verify staged changes
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "STEP 3: Verifying staged changes" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

git status
Write-Host ""

# Step 4: Commit changes
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "STEP 4: Committing changes" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

$commitMessage = @"
feat: add Fyers API test suite with GitHub Actions and OAuth2

✨ New Features:
- Production-ready Fyers API client (fyers_client.py)
- 6 comprehensive test cases (test_fyers_api.py)
- ADR calculation utilities (utils.py)
- Automated setup verification (diagnose.py)
- GitHub Actions workflow for CI/CD
- OAuth2 authentication support
- GitHub Secrets integration

📚 Documentation:
- Complete setup guides (3 levels)
- API reference and integration guide
- GitHub Actions setup instructions
- OAuth2 and redirect URL configuration
- Troubleshooting guides

🔐 Security:
- .gitignore for credentials
- .env.example template
- GitHub Secrets support
- No credentials in code

🚀 Ready For:
- Automated testing on GitHub Actions
- OAuth2 secure authentication
- Scheduled test runs
- ADR Scanner integration
"@

git commit -m $commitMessage
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Changes committed successfully" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to commit changes" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 5: Show commit log
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "STEP 5: Latest commits" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

git log --oneline -5
Write-Host ""

# Step 6: Ask to push
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "STEP 6: Push to GitHub?" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

$response = Read-Host "Push changes to GitHub? (yes/no)"
if ($response -eq "yes" -or $response -eq "y") {
    Write-Host ""
    Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
    git push origin main
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Successfully pushed to GitHub!" -ForegroundColor Green
    } else {
        Write-Host "❌ Failed to push to GitHub" -ForegroundColor Red
        Write-Host "   Try: git push origin main" -ForegroundColor Yellow
        exit 1
    }
} else {
    Write-Host "⏭️  Skipped pushing to GitHub" -ForegroundColor Yellow
    Write-Host "   To push later, run: git push origin main" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   ✅ Git operations completed successfully!                   ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

Write-Host "📋 Next Steps:" -ForegroundColor Yellow
Write-Host "   1. Add GitHub Secrets:" -ForegroundColor Yellow
Write-Host "      - FYERS_APP_ID" -ForegroundColor Yellow
Write-Host "      - FYERS_SECRET_ID" -ForegroundColor Yellow
Write-Host "      - FYERS_REDIRECT_URL" -ForegroundColor Yellow
Write-Host ""
Write-Host "   2. See: GITHUB_SECRETS_QUICK_SETUP.md" -ForegroundColor Yellow
Write-Host ""
Write-Host "   3. GitHub Actions tests will run automatically!" -ForegroundColor Green
Write-Host ""
