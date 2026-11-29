# AWS + GitHub Secrets Setup Guide

Complete guide to set up AWS credentials with GitHub Actions for automated deployment.

## 📋 Overview

You've added:
- ✅ FYERS_APP_ID
- ✅ FYERS_SECRET_ID
- ✅ AWS_ACCESS_KEY_ID
- ✅ AWS_SECRET_ACCESS_KEY

Now add:
- ⏳ AWS_REGION
- ⏳ AWS_ACCOUNT_ID (optional, for creating new Lambda)

---

## 🔐 GitHub Secrets Required

### Fyers Secrets
```
FYERS_APP_ID = your_app_id_from_fyers
FYERS_SECRET_ID = your_secret_id_from_fyers
FYERS_REDIRECT_URL = http://localhost:8080/callback
```

### AWS Secrets
```
AWS_ACCESS_KEY_ID = AKIA... (from AWS IAM)
AWS_SECRET_ACCESS_KEY = wJal... (from AWS IAM)
AWS_REGION = ap-south-1
AWS_ACCOUNT_ID = 123456789 (optional)
```

---

## 🚀 Add Remaining AWS Secrets

### Add Secret: AWS_REGION

1. Go to: GitHub Settings → Secrets and variables → Actions
2. Click: New repository secret
3. Enter:
   ```
   Name: AWS_REGION
   Value: ap-south-1
   ```
4. Click: Add secret

### Add Secret: AWS_ACCOUNT_ID (Optional)

For automatic Lambda creation, add your AWS Account ID:

1. Click: New repository secret
2. Enter:
   ```
   Name: AWS_ACCOUNT_ID
   Value: 123456789 (your AWS account ID)
   ```
3. Click: Add secret

**How to find your AWS Account ID:**
- AWS Console → Click your name (top right) → Account
- Shows: Account ID number

---

## ✅ Verify All Secrets Added

GitHub Settings → Secrets and variables → Actions

Should show:
```
✅ AWS_ACCESS_KEY_ID
✅ AWS_SECRET_ACCESS_KEY
✅ AWS_REGION
✅ FYERS_APP_ID
✅ FYERS_SECRET_ID
✅ FYERS_REDIRECT_URL
✅ AWS_ACCOUNT_ID (optional)
```

---

## 🔄 How GitHub Actions Uses Secrets

### Workflow Access

```yaml
- name: Configure AWS credentials
  uses: aws-actions/configure-aws-credentials@v2
  with:
    aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
    aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
    aws-region: ${{ secrets.AWS_REGION }}
```

### Code Access

```python
import os

# In GitHub Actions
aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
aws_region = os.getenv('AWS_REGION')

# Automatically provided by configure-aws-credentials action
```

---

## 🛠️ AWS IAM Setup (If Not Done)

### Create IAM User

1. AWS Console → IAM → Users
2. Click: Create user
3. User name: `fyers-github-actions`
4. Next → Attach policies directly

### Add Permissions

Search and select:
- ✅ `AWSLambdaFullAccess`
- ✅ `APIGatewayFullAccess`
- ✅ `CloudWatchLogsFullAccess`
- ✅ `IAMFullAccess` (for creating roles)

Click: Next → Create user

### Generate Access Keys

1. Click your user: `fyers-github-actions`
2. Security credentials tab
3. Access keys section
4. Click: Create access key
5. Use case: GitHub Actions
6. Click: Create access key

**Copy:**
- Access Key ID → `AWS_ACCESS_KEY_ID`
- Secret Access Key → `AWS_SECRET_ACCESS_KEY`

---

## 🏗️ AWS Lambda Setup

### Create Lambda Execution Role

1. AWS Console → IAM → Roles
2. Click: Create role
3. Service: Lambda
4. Next → Attach policies:
   - `AWSLambdaBasicExecutionRole`
   - `AmazonVPCFullAccess` (if using VPC)
5. Role name: `lambda-execution-role`
6. Click: Create role

### Copy Role ARN

1. Click your role: `lambda-execution-role`
2. Copy: ARN (looks like `arn:aws:iam::123456789:role/lambda-execution-role`)
3. Note this for Lambda creation

---

## 📊 Deployment Flow

### Step 1: Push to Main
```
git push origin main
```

### Step 2: GitHub Actions Triggers
```
- Tests run locally ✅
- If tests pass → AWS deployment
```

### Step 3: AWS Deployment
```
AWS Lambda updated with:
  - Code from fyers-api-test/
  - Environment variables (FYERS_APP_ID, etc)
  - Timeout: 60 seconds
  - Memory: 256 MB
```

### Step 4: Result
```
GitHub shows:
  ✅ Tests passed
  ✅ AWS deployment successful
  
Lambda ready:
  ✅ Function deployed
  ✅ API Gateway ready
  ✅ Public endpoint live
```

---

## 🌐 Access Deployed Lambda

After successful deployment:

```
Lambda Function:
  https://console.aws.amazon.com/lambda
  → Functions → fyers-api-test

API Gateway:
  https://console.aws.amazon.com/apigateway
  → APIs → fyers-api-gateway
  → Stages → prod
  → Invoke URL
```

---

## 📈 Test Deployment

### 1. Manual Test Run

```bash
# Trigger workflow manually
gh workflow run fyers-api-tests.yml

# Or via GitHub UI:
# Actions → Fyers API Tests → Run workflow
```

### 2. Monitor Deployment

```
GitHub Actions → Fyers API Tests → Latest run
  ├─ test job ✅
  ├─ integration-check job ✅
  └─ deploy-to-aws job ✅
```

### 3. Check AWS

```
AWS Lambda Console
  → Functions
  → fyers-api-test
  → Code
  → Should show your code ✅
```

### 4. Test Lambda

```bash
# Invoke function manually
aws lambda invoke \
  --function-name fyers-api-test \
  --payload '{"httpMethod":"GET","path":"/quotes"}' \
  response.json \
  --region ap-south-1

cat response.json
```

---

## 🔐 Security Checklist

- [ ] AWS_ACCESS_KEY_ID in GitHub Secrets
- [ ] AWS_SECRET_ACCESS_KEY in GitHub Secrets
- [ ] AWS credentials NOT in code
- [ ] IAM user has minimal permissions
- [ ] No hardcoded credentials
- [ ] Rotate keys every 90 days
- [ ] Enable CloudTrail for auditing
- [ ] Set up IAM access alerts

---

## 📋 Workflow Secrets Summary

```
GitHub Actions Workflow:

Fyers Secrets:
  → FYERS_APP_ID: Used for OAuth2 auth
  → FYERS_SECRET_ID: Used for token exchange
  → FYERS_REDIRECT_URL: OAuth2 redirect

AWS Secrets:
  → AWS_ACCESS_KEY_ID: AWS authentication
  → AWS_SECRET_ACCESS_KEY: AWS authentication
  → AWS_REGION: Deployment region (ap-south-1)
  → AWS_ACCOUNT_ID: For Lambda role ARN

Flow:
  1. GitHub Actions reads secrets
  2. Passes to AWS CLI
  3. AWS CLI authenticates
  4. Lambda updated
  5. Tests run
  6. Results reported
```

---

## 🛠️ Troubleshooting

### "InvalidUserID.Malformed" Error
**Solution:**
- Check AWS_ACCESS_KEY_ID format (starts with AKIA)
- Verify no extra spaces in secret
- Regenerate key if needed

### "SignatureDoesNotMatch" Error
**Solution:**
- Verify AWS_SECRET_ACCESS_KEY is correct
- Ensure no typos or truncation
- Regenerate key if needed

### "AccessDenied" on Lambda Update
**Solution:**
- Check IAM user has `AWSLambdaFullAccess`
- Verify credentials are for correct AWS account
- Check AWS region is correct

### Lambda Function Not Found
**Solution:**
- Create function manually first:
  ```bash
  aws lambda create-function \
    --function-name fyers-api-test \
    --runtime python3.10 \
    --role arn:aws:iam::123456789:role/lambda-execution-role \
    --handler lambda_function.lambda_handler \
    --zip-file fileb://lambda-deployment.zip
  ```
- Or add AWS_ACCOUNT_ID to auto-create

### Deployment Passes but Function Doesn't Work
**Solution:**
- Check CloudWatch logs: `aws logs tail /aws/lambda/fyers-api-test`
- Verify environment variables set
- Check Fyers credentials are valid
- Review function timeout (might be too short)

---

## 📚 Documentation

- [AWS IAM Documentation](https://docs.aws.amazon.com/iam/)
- [AWS Lambda Documentation](https://docs.aws.amazon.com/lambda/)
- [GitHub Actions AWS](https://github.com/aws-actions/configure-aws-credentials)
- [GitHub Secrets Docs](https://docs.github.com/en/actions/security-guides/using-secrets-in-github-actions)

---

## ✅ Complete Setup Checklist

- [ ] AWS_REGION secret added
- [ ] AWS_ACCOUNT_ID secret added (optional)
- [ ] All 7 secrets verified in GitHub
- [ ] AWS IAM user created
- [ ] Lambda execution role created
- [ ] Workflow file includes deploy-to-aws job
- [ ] Pushed changes to main branch
- [ ] Manual test run triggered
- [ ] Deployment successful
- [ ] Lambda function verified on AWS
- [ ] CloudWatch logs checked

---

## 🎯 Next Steps

1. ✅ Add AWS_REGION secret
2. ✅ Add AWS_ACCOUNT_ID secret (optional)
3. ✅ Verify all secrets added
4. ✅ Push to main branch
5. ✅ Monitor GitHub Actions
6. ✅ Check AWS Lambda console
7. ✅ Test Lambda function
8. ✅ Monitor CloudWatch logs

---

**Status:** ✅ Ready for AWS Deployment

See: `AWS_DEPLOYMENT_GUIDE.md` for detailed deployment instructions.

---

*Last Updated: 2024-01-20*  
*Version: 1.0*  
*Status: Ready*
