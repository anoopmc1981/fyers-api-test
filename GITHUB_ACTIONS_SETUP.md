# GitHub Actions Setup - Fyers API Test Suite

Configure the Fyers API test suite to run on GitHub Actions using OAuth2 authentication with secrets.

## 📋 Overview

You'll set up GitHub Actions to:
1. Run Fyers API tests automatically
2. Use OAuth2 authentication with GitHub Secrets
3. Generate access tokens securely
4. Report test results

## 🔐 GitHub Secrets Configuration

### Step 1: Store Credentials in GitHub Secrets

Go to your GitHub repository:

1. Navigate to: **Settings** → **Secrets and variables** → **Actions**
2. Click: **New repository secret**
3. Add these secrets:

#### Secret 1: FYERS_APP_ID
```
Name: FYERS_APP_ID
Value: your_app_id_from_fyers_dashboard
```

#### Secret 2: FYERS_SECRET_ID
```
Name: FYERS_SECRET_ID
Value: your_secret_id_from_fyers_dashboard
```

#### Secret 3: FYERS_REDIRECT_URL (Optional but Recommended)
```
Name: FYERS_REDIRECT_URL
Value: http://localhost:8080/callback
```

### Step 2: Verify Secrets Added

You should see all 3 secrets listed:
```
✅ FYERS_APP_ID
✅ FYERS_SECRET_ID
✅ FYERS_REDIRECT_URL
```

## 🛠️ Create GitHub Actions Workflow

### Step 1: Create Workflow Directory

In your repository root:
```bash
mkdir -p .github/workflows
```

### Step 2: Create Workflow File

Create: `.github/workflows/fyers-api-tests.yml`

```yaml
name: Fyers API Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]
  schedule:
    - cron: '0 9 * * 1-5'  # Run every weekday at 9 AM UTC

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r fyers-api-test/requirements.txt
    
    - name: Run Fyers API tests
      env:
        FYERS_APP_ID: ${{ secrets.FYERS_APP_ID }}
        FYERS_SECRET_ID: ${{ secrets.FYERS_SECRET_ID }}
        FYERS_REDIRECT_URL: ${{ secrets.FYERS_REDIRECT_URL }}
      run: |
        cd fyers-api-test
        python test_fyers_api.py
    
    - name: Upload test results
      if: always()
      uses: actions/upload-artifact@v3
      with:
        name: test-results
        path: fyers-api-test/test_results/
        retention-days: 30
    
    - name: Notify on failure
      if: failure()
      run: |
        echo "❌ Fyers API tests failed"
        exit 1
    
    - name: Notify on success
      if: success()
      run: |
        echo "✅ All Fyers API tests passed"
```

## 📝 Environment Variables in GitHub Actions

### How Secrets Work

GitHub Secrets are injected as environment variables:

```yaml
env:
  FYERS_APP_ID: ${{ secrets.FYERS_APP_ID }}
  FYERS_SECRET_ID: ${{ secrets.FYERS_SECRET_ID }}
  FYERS_REDIRECT_URL: ${{ secrets.FYERS_REDIRECT_URL }}
```

The code reads them:
```python
import os
app_id = os.getenv('FYERS_APP_ID')
secret_id = os.getenv('FYERS_SECRET_ID')
```

## 🔄 OAuth2 Authentication Flow for GitHub Actions

### How It Works

1. **OAuth2 Client Credentials Flow:**
   ```
   GitHub Actions
      ↓
   Sends: App ID + Secret ID to Fyers API
      ↓
   Fyers API validates
      ↓
   Returns: Access Token
      ↓
   Use token for API calls
   ```

2. **Token Lifecycle:**
   - Generated fresh each workflow run
   - Used for all API calls
   - Expires after session
   - New token generated on next run

### Updated Code Usage

The code automatically handles both auth methods:

```python
from fyers_client import get_fyers_client

# Automatically uses FYERS_ACCESS_TOKEN if available
# Falls back to FYERS_SECRET_ID for OAuth2
client = get_fyers_client()

# Or explicitly pass credentials
client = get_fyers_client(
    app_id=os.getenv('FYERS_APP_ID'),
    secret_id=os.getenv('FYERS_SECRET_ID')
)

# For OAuth2, generate token
auth_url = client.generate_auth_url(
    redirect_url=os.getenv('FYERS_REDIRECT_URL')
)
response = client.exchange_code_for_token(auth_code, redirect_url)
```

## 🚀 Pushing to GitHub

### Step 1: Create Branch
```bash
git checkout -b feature/fyers-github-actions
```

### Step 2: Add Files
```bash
git add .github/workflows/fyers-api-tests.yml
git add fyers-api-test/fyers_client.py
git add fyers-api-test/.env.example
```

### Step 3: Commit
```bash
git commit -m "feat: add Fyers API GitHub Actions workflow with OAuth2"
```

### Step 4: Push
```bash
git push -u origin feature/fyers-github-actions
```

### Step 5: Create PR
```bash
gh pr create --title "Add Fyers API GitHub Actions" --body "Automated testing with OAuth2"
```

## ✅ Verify Setup

### Check Secrets Added
```bash
# In GitHub UI: Settings → Secrets and variables → Actions
# Should see:
✅ FYERS_APP_ID
✅ FYERS_SECRET_ID
✅ FYERS_REDIRECT_URL
```

### Check Workflow File
```bash
# In GitHub UI: Actions tab
# Should show:
✅ Fyers API Tests workflow
```

### Trigger Test Run
1. Push to main branch OR
2. Create pull request OR
3. Wait for scheduled time (9 AM UTC weekdays)

### Monitor Test Results
1. Go to: **Actions** tab in GitHub
2. Click: **Fyers API Tests**
3. Click: Latest run
4. Check: Test results and logs

## 📊 Workflow Outputs

### On Success
```
✅ All Fyers API tests passed
✅ Test results uploaded as artifact
✅ Workflow completed successfully
```

### On Failure
```
❌ Fyers API tests failed
❌ Check logs for error details
❌ Workflow failed
```

### Test Artifacts
Downloaded from GitHub UI:
```
test_results/
├── live_quotes.json
├── market_symbols.json
├── historical_daily_*.csv
└── historical_hourly_*.csv
```

## 🔧 Troubleshooting GitHub Actions

### Issue: "Missing FYERS_SECRET_ID"
**Solution:**
- Go to Settings → Secrets
- Verify FYERS_SECRET_ID is added
- Check spelling matches exactly
- Redeploy workflow

### Issue: "Credentials not found"
**Solution:**
- Verify all 3 secrets are added:
  - FYERS_APP_ID
  - FYERS_SECRET_ID
  - FYERS_REDIRECT_URL
- Wait 1-2 minutes after adding
- Try a new commit to trigger workflow

### Issue: "API connection timeout"
**Solution:**
- Check if Fyers API is accessible
- Verify network in GitHub Actions
- Try re-running workflow
- Check Fyers status page

### Issue: "Test fails but works locally"
**Solution:**
- Different Python version? (Specify in workflow)
- Different timezone? (Market hours check)
- Different data? (Time-dependent tests)
- Check workflow logs for details

## 📚 OAuth2 Redirect URL

### What is Redirect URL?

The redirect URL is where Fyers sends the user after authentication. 

### Configure in Fyers Dashboard

1. Login to: https://trade.fyers.in/dashboard
2. Go to: **Developer Settings** or **API Console**
3. Find your app settings
4. Add **Authorized Redirect URLs:**
   ```
   http://localhost:8080/callback
   https://yourdomain.com/callback
   https://your-app.example.com/oauth/callback
   ```

### For GitHub Actions

You typically use a localhost callback since it's automated:
```
http://localhost:8080/callback
```

The code handles this locally without actual HTTP server in automated tests.

## 🔐 Security Best Practices

### ✅ DO:
- Use GitHub Secrets for sensitive data
- Never commit credentials to repo
- Rotate tokens periodically
- Use separate app for testing vs production
- Review workflow logs for issues
- Limit workflow permissions

### ❌ DON'T:
- Hardcode credentials in code
- Commit .env files to repo
- Share access tokens
- Use production credentials in tests
- Log sensitive data
- Use same credentials everywhere

## 📋 Workflow Schedule

The example workflow runs:
- On push to `main` or `develop` branches
- On pull requests to `main`
- Every weekday at 9 AM UTC

Modify the schedule in `.github/workflows/fyers-api-tests.yml`:

```yaml
on:
  schedule:
    # Run every weekday at 9 AM UTC (market open)
    - cron: '0 9 * * 1-5'
    
    # Or run every day at 10 AM UTC
    # - cron: '0 10 * * *'
    
    # Or run every 6 hours
    # - cron: '0 */6 * * *'
```

## 🎯 Next Steps

1. ✅ Add GitHub Secrets (FYERS_APP_ID, FYERS_SECRET_ID)
2. ✅ Create `.github/workflows/fyers-api-tests.yml`
3. ✅ Push to GitHub
4. ✅ Check Actions tab
5. ✅ Monitor test results
6. ✅ Set up notifications (optional)

## 📞 Support

For issues with:
- **GitHub Actions:** Check GitHub Docs: https://docs.github.com/en/actions
- **Fyers API:** Check Fyers Docs: https://docs.fyers.in/
- **OAuth2:** Check OAuth2 Docs: https://oauth.net/2/

## 🎉 You're All Set!

Your Fyers API test suite will now run automatically on GitHub Actions with secure OAuth2 authentication.

---

**Next Step:** Push to GitHub and watch the tests run! 🚀

---

*Last Updated: 2024-01-20*  
*Version: 1.0*  
*Status: Ready*
