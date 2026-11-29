# ⚡ GitHub Secrets Quick Setup - 5 Minutes

Fast track to set up GitHub Secrets for Fyers API OAuth2 authentication.

## 🎯 Goal

Configure GitHub Secrets so your GitHub Actions workflow can authenticate with Fyers API using OAuth2.

## 📋 What You'll Do

1. Get your credentials from Fyers
2. Add 2-3 secrets to GitHub
3. Run GitHub Actions workflow
4. Done! ✅

**Time:** 5 minutes

---

## Step 1: Get Your Fyers Credentials (2 minutes)

### From Fyers Dashboard

1. Go to: https://trade.fyers.in/dashboard
2. Login with your Fyers account
3. Navigate to: **Developer Settings** or **API Console**
4. Find your app and copy:
   - **App ID** (also called Client ID)
   - **Secret ID** (also called Client Secret)

**Example:**
```
App ID:     a1b2c3d4e5f6g7h8i9j0
Secret ID:  s1e2c3r4e5t6i7d8h9e0
```

### Configure Redirect URL

Before adding secrets, configure the redirect URL in Fyers:

1. In Fyers Dashboard, in your app settings
2. Add Redirect URL(s):
   ```
   http://localhost:8080/callback
   ```

For detailed instructions, see: [REDIRECT_URL_CONFIGURATION.md](REDIRECT_URL_CONFIGURATION.md)

---

## Step 2: Add GitHub Secrets (2 minutes)

### Go to GitHub Repository Settings

1. Open your GitHub repository
2. Click: **Settings** (top right)
3. Click: **Secrets and variables** (left sidebar)
4. Click: **Actions**

### Add Secret 1: FYERS_APP_ID

1. Click: **New repository secret**
2. Enter:
   ```
   Name: FYERS_APP_ID
   Value: a1b2c3d4e5f6g7h8i9j0
   ```
3. Click: **Add secret**

### Add Secret 2: FYERS_SECRET_ID

1. Click: **New repository secret**
2. Enter:
   ```
   Name: FYERS_SECRET_ID
   Value: s1e2c3r4e5t6i7d8h9e0
   ```
3. Click: **Add secret**

### Add Secret 3: FYERS_REDIRECT_URL (Recommended)

1. Click: **New repository secret**
2. Enter:
   ```
   Name: FYERS_REDIRECT_URL
   Value: http://localhost:8080/callback
   ```
3. Click: **Add secret**

### Verify All Secrets Added

You should see:
```
✅ FYERS_APP_ID
✅ FYERS_SECRET_ID
✅ FYERS_REDIRECT_URL
```

---

## Step 3: Verify Workflow File (1 minute)

### Check Workflow Exists

1. In your repository, check: `.github/workflows/fyers-api-tests.yml`
2. Should contain:
   ```yaml
   env:
     FYERS_APP_ID: ${{ secrets.FYERS_APP_ID }}
     FYERS_SECRET_ID: ${{ secrets.FYERS_SECRET_ID }}
     FYERS_REDIRECT_URL: ${{ secrets.FYERS_REDIRECT_URL }}
   ```

If missing, copy from: [.github/workflows/fyers-api-tests.yml](.github/workflows/fyers-api-tests.yml)

---

## Step 4: Trigger Workflow (Automatic)

### Automatic Trigger

The workflow runs automatically when:
- You push to `main` branch
- You create a pull request to `main`
- Scheduled: Every weekday at 9 AM UTC

### Manual Trigger (Optional)

To test immediately:
1. Go to: **Actions** tab
2. Click: **Fyers API Tests**
3. Click: **Run workflow**
4. Click: **Run workflow** (button)

---

## ✅ Verify It Works

### Check Workflow Run

1. Go to: **Actions** tab in GitHub
2. Click: **Fyers API Tests**
3. Should see latest run:
   ```
   ✅ PASSED - All Fyers API tests passed
   ```

### Monitor Test Progress

1. Click the run
2. Watch steps complete:
   ```
   ✅ Checkout code
   ✅ Set up Python 3.10
   ✅ Install dependencies
   ✅ Run diagnostic check
   ✅ Run Fyers API tests
   ✅ Upload test results
   ```

### Download Test Results

1. Click the run
2. Click: **Artifacts**
3. Download: `fyers-test-results.zip`
4. Contains:
   - `live_quotes.json`
   - `market_symbols.json`
   - `historical_daily_*.csv`
   - `historical_hourly_*.csv`

---

## 🔐 Security Checklist

- ✅ Secrets added to GitHub (not in repo)
- ✅ Credentials never logged
- ✅ HTTPS only for API calls
- ✅ No .env file committed
- ✅ Secrets masked in workflow logs

---

## 🛠️ Troubleshooting

### "Workflow not running"
**Solution:**
- Workflow file exists: `.github/workflows/fyers-api-tests.yml`
- Push to `main` branch to trigger
- Or manually trigger from Actions tab

### "Missing FYERS_SECRET_ID"
**Solution:**
- Go to Settings → Secrets and variables → Actions
- Verify secret exists with exact name: `FYERS_SECRET_ID`
- Wait 1-2 minutes after adding
- Retry workflow

### "API connection failed"
**Solution:**
- Verify credentials are correct
- Check if Fyers API is accessible
- Verify redirect URL configured
- Check network connectivity in GitHub Actions

### "Test results not uploaded"
**Solution:**
- Check if tests actually ran
- Review workflow logs
- Artifact retention: 30 days
- May not exist if tests failed

---

## 📊 Expected Output

### Success
```
✅ Checkout code
✅ Set up Python 3.10
✅ Install dependencies
✅ Run diagnostic check
✅ Run Fyers API tests
✅ Upload test results
✅ Create test summary

🎉 All Fyers API tests passed!
✅ Ready for ADR Scanner integration
```

### Failure
```
❌ Run Fyers API tests
❌ Error: Missing FYERS_APP_ID

Check GitHub Secrets configuration
```

---

## 🚀 Next Steps

1. ✅ Add GitHub Secrets (FYERS_APP_ID, FYERS_SECRET_ID)
2. ✅ Configure Redirect URL in Fyers
3. ✅ Verify workflow file exists
4. ✅ Trigger workflow manually or push to main
5. ✅ Monitor Actions tab
6. ✅ Download test results

---

## 📚 More Information

- [Fyers API OAuth2 Docs](https://docs.fyers.in/oauth2)
- [GitHub Secrets Documentation](https://docs.github.com/en/actions/security-guides/using-secrets-in-github-actions)
- [Redirect URL Configuration](REDIRECT_URL_CONFIGURATION.md)
- [Full GitHub Actions Setup](GITHUB_ACTIONS_SETUP.md)

---

## 💡 Pro Tips

1. **Test locally first**
   ```bash
   pip install -r requirements.txt
   python test_fyers_api.py
   ```

2. **Schedule tests during market hours**
   ```yaml
   # 9 AM UTC = 2:30 PM IST (Market open)
   - cron: '0 9 * * 1-5'
   ```

3. **Monitor multiple environments**
   - Add separate secrets for dev/staging/prod
   - Use branch protection rules

4. **Set up notifications**
   - GitHub Notifications
   - Email alerts on failure
   - Slack integration

---

## 🎉 You're Done!

Your GitHub Actions workflow is now set up with Fyers API OAuth2 authentication.

**Tests will run automatically on:**
- Push to main
- Pull requests to main
- Every weekday at 9 AM UTC
- Manual trigger from Actions tab

---

**Questions?** See [GITHUB_ACTIONS_SETUP.md](GITHUB_ACTIONS_SETUP.md) or [REDIRECT_URL_CONFIGURATION.md](REDIRECT_URL_CONFIGURATION.md)

---

*Last Updated: 2024-01-20*  
*Version: 1.0*  
*Status: Ready*
