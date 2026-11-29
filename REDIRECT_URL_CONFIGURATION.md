# Redirect URL Configuration - Fyers API OAuth2

Complete guide to configure redirect URLs in Fyers API for OAuth2 authentication.

## 🎯 What is Redirect URL?

The **redirect URL** is where Fyers sends the user after they authenticate. It's essential for the OAuth2 flow.

```
User clicks "Login"
        ↓
Redirects to Fyers login page
        ↓
User enters credentials
        ↓
Fyers authenticates
        ↓
Redirects to YOUR redirect URL with auth code
        ↓
Your app exchanges code for access token
        ↓
Login complete! 🎉
```

## 🔐 Why Configure Redirect URL?

**Security:**
- Fyers validates that the redirect URL matches your registered URL
- Prevents unauthorized apps from getting access tokens
- Only allows redirects to URLs you've registered

**Examples:**
```
✅ ALLOWED (registered)
   http://localhost:8080/callback
   https://myapp.com/oauth/callback

❌ BLOCKED (not registered)
   http://attacker.com/phishing
   https://malicious-site.com
```

## 🛠️ Configure in Fyers Dashboard

### Step 1: Login to Fyers Dashboard

Go to: https://trade.fyers.in/dashboard

**Sign in with:**
- Email: Your Fyers account email
- Password: Your Fyers password

### Step 2: Navigate to Developer Settings

**Path Option 1:**
```
Dashboard → Settings → Developer Settings
```

**Path Option 2:**
```
Dashboard → API Console
```

**Path Option 3:**
```
Dashboard → Profile → API Settings
```

The exact path may vary. Look for:
- "Developer Settings"
- "API Console"
- "Applications"
- "API Settings"

### Step 3: Find Your App

You should see your applications listed:
```
App Name: My App
App ID: xxxxxxxxxxxx
App Status: Active
```

Click on your app to edit settings.

### Step 4: Add Redirect URLs

Look for field labeled:
- "Redirect URL"
- "Redirect URLs"
- "Authorized Redirect URLs"
- "Callback URL"
- "Return URL"

You can register multiple redirect URLs:

#### Add for Local Development
```
http://localhost:8080
http://localhost:8080/callback
http://localhost:3000/auth/callback
```

#### Add for Web App
```
https://yourdomain.com/callback
https://yourdomain.com/oauth
https://yourdomain.com/auth/fyers/callback
```

#### Add for Mobile App
```
com.yourapp://oauth/callback
```

### Step 5: Save Changes

Click: **Save** or **Update**

You should see confirmation:
```
✅ Redirect URLs updated successfully
```

## 📋 Common Redirect URL Patterns

### Local Development
```
http://localhost:8080/callback
http://localhost:3000/auth/fyers
http://127.0.0.1:8000/api/auth/callback
```

### Production Web
```
https://app.example.com/auth/callback
https://example.com/oauth/fyers/callback
https://api.example.com/auth/redirect
```

### Production with Multiple Environments
```
https://dev.example.com/callback
https://staging.example.com/callback
https://prod.example.com/callback
```

## 🔄 OAuth2 Flow with Redirect URL

### Complete Flow Diagram

```
1. User Initiates Login
   Your App → User clicks "Login with Fyers"

2. Authorization Request
   Your App → Fyers Login Page
   URL: https://api-t1.fyers.in/api/v3/auth/login?
        client_id=YOUR_APP_ID
        redirect_uri=YOUR_REDIRECT_URL
        response_type=code
        state=RANDOM_STATE

3. User Authenticates
   Fyers ← User enters credentials

4. Authorization Grant
   Fyers → Redirect to YOUR_REDIRECT_URL
   URL: https://yourdomain.com/callback?
        code=AUTH_CODE
        state=RANDOM_STATE

5. Token Exchange
   Your Backend → Fyers API
   POST /api/v3/auth/token
   {
     "client_id": "YOUR_APP_ID",
     "client_secret": "YOUR_SECRET",
     "code": "AUTH_CODE",
     "redirect_uri": "YOUR_REDIRECT_URL"
   }

6. Access Token Response
   Fyers API → Your Backend
   {
     "access_token": "TOKEN",
     "expires_in": 86400
   }

7. API Access
   Your App → Use access_token for API calls
   Authorization: Bearer TOKEN
```

## 💻 Code Example: Using Redirect URL

### Generate Authorization URL

```python
from fyers_client import get_fyers_client

# Initialize client with App ID and Secret
client = get_fyers_client(
    app_id=os.getenv('FYERS_APP_ID'),
    secret_id=os.getenv('FYERS_SECRET_ID')
)

# Generate auth URL with redirect URL
redirect_url = "https://yourdomain.com/callback"
auth_url = client.generate_auth_url(redirect_url)

# Send user to this URL
# https://api-t1.fyers.in/api/v3/auth/login?client_id=...&redirect_uri=...
print(f"Send user to: {auth_url}")
```

### Handle Redirect Callback

```python
from flask import Flask, request
from fyers_client import get_fyers_client

app = Flask(__name__)

@app.route('/callback', methods=['GET'])
def callback():
    # Fyers redirects here with auth code
    auth_code = request.args.get('code')
    state = request.args.get('state')
    
    if not auth_code:
        return "Error: No auth code received", 400
    
    # Exchange code for access token
    client = get_fyers_client(
        app_id=os.getenv('FYERS_APP_ID'),
        secret_id=os.getenv('FYERS_SECRET_ID')
    )
    
    redirect_url = "https://yourdomain.com/callback"
    response = client.exchange_code_for_token(auth_code, redirect_url)
    
    if 'error' in response:
        return f"Error: {response['error']}", 400
    
    # Store access token
    access_token = response.get('access_token')
    # Save token to database or session
    
    return "Login successful! Redirecting...", 200
```

## 🚀 For GitHub Actions

For GitHub Actions CI/CD, you typically use a localhost redirect since it's automated:

```yaml
env:
  FYERS_REDIRECT_URL: http://localhost:8080/callback
```

The code handles this locally without needing an actual HTTP server:

```python
# In GitHub Actions workflow
redirect_url = os.getenv('FYERS_REDIRECT_URL', 'http://localhost:8080/callback')

# Generate auth URL
auth_url = client.generate_auth_url(redirect_url)

# In tests, the redirect URL is registered but auth happens server-side
```

## ⚠️ Important Notes

### 1. Exact Match Required
Redirect URL must match **exactly**:
```
✅ Registered: https://app.example.com/callback
✅ Used in auth: https://app.example.com/callback
❌ Used in auth: https://app.example.com/callback?foo=bar
❌ Used in auth: https://APP.EXAMPLE.COM/callback (case-sensitive)
```

### 2. Protocols Must Match
```
✅ Registered: https://app.example.com
✅ Used: https://app.example.com/callback

❌ Registered: https://app.example.com
❌ Used: http://app.example.com (http vs https)
```

### 3. Can Register Multiple
You can register multiple redirect URLs:
```
http://localhost:8080/callback
http://localhost:3000/auth/callback
https://dev.example.com/callback
https://prod.example.com/callback
```

Each can be used independently.

### 4. Localhost Considerations
Localhost/127.0.0.1 is allowed for development:
```
✅ http://localhost:8080
✅ http://127.0.0.1:3000
✅ http://localhost:8000/callback

❌ Just http://localhost (needs port or path)
```

## 🔍 Verify Configuration

### Test the Redirect URL

1. Go to auth URL with your registered redirect:
```
https://api-t1.fyers.in/api/v3/auth/login?
client_id=YOUR_APP_ID&
redirect_uri=YOUR_REGISTERED_URL&
response_type=code
```

2. After login, Fyers should redirect to your URL with auth code

3. If it redirects elsewhere or errors, the URL isn't registered

### Check Your App Settings

1. Login to Fyers Dashboard
2. Go to Developer Settings
3. Click your app
4. Verify "Redirect URLs" section shows your URL
5. Confirm it matches exactly

## 🛠️ Troubleshooting

### "Invalid redirect_uri"
**Problem:** Redirect URL in auth request doesn't match registered URL

**Solution:**
1. Check typos in redirect URL
2. Verify case sensitivity
3. Check protocol (http vs https)
4. Verify port number if using localhost
5. Update if URL changed

### "Redirect URL not registered"
**Problem:** Fyers doesn't recognize the redirect URL

**Solution:**
1. Add URL to Fyers Dashboard
2. Wait 1-2 minutes for changes to propagate
3. Verify exact match (including protocol, domain, path)
4. Clear browser cache

### "Callback not received"
**Problem:** After login, doesn't redirect to callback URL

**Solution:**
1. Verify URL is registered in Fyers
2. Check URL is accessible/resolvable
3. Verify URL matches exactly in auth request
4. Check if URL requires HTTPS

## 📋 Checklist

Before deploying:

- [ ] Redirect URL added to Fyers Dashboard
- [ ] URL matches exactly (protocol, domain, path)
- [ ] URL works in browser (accessible)
- [ ] Multiple environments registered (dev, staging, prod)
- [ ] GitHub Secret `FYERS_REDIRECT_URL` set
- [ ] Code uses environment variable
- [ ] Tested in development locally
- [ ] Tested in staging environment
- [ ] Ready for production

## 📚 References

- [Fyers API OAuth2 Docs](https://docs.fyers.in/oauth2)
- [OAuth2 Standard](https://tools.ietf.org/html/rfc6749)
- [Redirect URI Specification](https://tools.ietf.org/html/rfc6749#section-3.1.3)

## 🎯 Next Steps

1. ✅ Add redirect URL(s) to Fyers Dashboard
2. ✅ Set GitHub Secret `FYERS_REDIRECT_URL`
3. ✅ Test OAuth2 flow locally
4. ✅ Deploy to GitHub Actions
5. ✅ Monitor test runs
6. ✅ Integrate with ADR Scanner

---

**Questions?** Check [GITHUB_ACTIONS_SETUP.md](GITHUB_ACTIONS_SETUP.md) or Fyers Docs: https://docs.fyers.in/

---

*Last Updated: 2024-01-20*  
*Version: 1.0*  
*Status: Ready*
