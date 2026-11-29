# AWS Deployment Guide - Fyers API Test Suite

Deploy the Fyers API test suite to AWS Lambda with GitHub Actions CI/CD integration.

## 📋 Overview

This guide covers:
- AWS Lambda deployment
- API Gateway configuration
- GitHub Actions with AWS credentials
- Automated testing and deployment

## 🔐 GitHub Secrets for AWS

You've already added these AWS secrets to GitHub:

```
AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY
```

Add these additional secrets for complete AWS integration:

### Secret 1: AWS_ACCESS_KEY_ID
```
Name: AWS_ACCESS_KEY_ID
Value: AKIA... (from AWS IAM)
```

### Secret 2: AWS_SECRET_ACCESS_KEY
```
Name: AWS_SECRET_ACCESS_KEY
Value: wJal... (from AWS IAM)
```

### Secret 3: AWS_REGION
```
Name: AWS_REGION
Value: ap-south-1
```

---

## 🛠️ Get AWS Credentials

### Step 1: Create IAM User

1. Go to: AWS Console → IAM → Users
2. Click: Create user
3. User name: `fyers-api-deployment`
4. Click: Next

### Step 2: Set Permissions

1. Click: Attach policies directly
2. Search: `AWSLambdaFullAccess`
3. Select: `AWSLambdaFullAccess`
4. Search: `APIGatewayFullAccess`
5. Select: `APIGatewayFullAccess`
6. Click: Next → Create user

### Step 3: Generate Access Keys

1. Click your user: `fyers-api-deployment`
2. Click: Security credentials tab
3. Scroll: Access keys section
4. Click: Create access key
5. Use case: GitHub Actions
6. Click: Create access key
7. Copy and save:
   - **Access Key ID** (AWS_ACCESS_KEY_ID)
   - **Secret Access Key** (AWS_SECRET_ACCESS_KEY)

⚠️ **Important:** Save these immediately. You won't see them again.

### Step 4: Add to GitHub Secrets

1. GitHub repo Settings → Secrets and variables → Actions
2. Add Secret 1:
   ```
   Name: AWS_ACCESS_KEY_ID
   Value: AKIA...
   ```
3. Add Secret 2:
   ```
   Name: AWS_SECRET_ACCESS_KEY
   Value: wJal...
   ```
4. Add Secret 3:
   ```
   Name: AWS_REGION
   Value: ap-south-1
   ```

---

## 🚀 AWS Lambda Deployment

### What Gets Deployed

```
AWS Lambda Function
  ├─ Function Name: fyers-api-test
  ├─ Runtime: Python 3.10
  ├─ Handler: lambda_function.lambda_handler
  ├─ Code: Fyers API client + tests
  └─ Timeout: 60 seconds

API Gateway
  ├─ Endpoint: /fyers
  ├─ Methods: GET, POST
  ├─ Lambda Integration: Connected
  └─ Public: Yes (for testing)
```

### Deployment via GitHub Actions

Add this to `.github/workflows/fyers-api-tests.yml`:

```yaml
deploy-to-aws:
  runs-on: ubuntu-latest
  needs: test
  if: success() && github.ref == 'refs/heads/main'
  
  steps:
  - uses: actions/checkout@v4
  
  - name: Configure AWS credentials
    uses: aws-actions/configure-aws-credentials@v2
    with:
      aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
      aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
      aws-region: ap-south-1
  
  - name: Deploy to Lambda
    run: |
      cd fyers-api-test
      zip -r function.zip .
      aws lambda update-function-code \
        --function-name fyers-api-test \
        --zip-file fileb://function.zip
  
  - name: Create Lambda if not exists
    run: |
      aws lambda create-function \
        --function-name fyers-api-test \
        --runtime python3.10 \
        --role arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-role \
        --handler lambda_function.lambda_handler \
        --zip-file fileb://function.zip \
        --region ap-south-1 || true
```

---

## 📊 AWS Architecture

```
GitHub Repository
      ↓ (on push/PR)
GitHub Actions
      ↓
Run Tests Locally
      ↓ (if passed)
AWS Lambda
      ├─ Update function code
      ├─ Deploy new version
      └─ Invoke tests
      ↓
API Gateway
      ├─ Update endpoint
      ├─ Enable public access
      └─ Ready for requests
      ↓
Test Results
      ├─ Upload to S3 (optional)
      ├─ Email notification
      └─ GitHub status check
```

---

## 🔄 Deployment Flow

### 1. Local Testing (GitHub Actions)
```
git push origin main
      ↓
GitHub Actions triggers
      ↓
Run test_fyers_api.py
      ↓
✅ 6/6 tests pass
      ↓
Proceed to AWS deployment
```

### 2. AWS Deployment
```
AWS Lambda updated
      ↓
Function code replaced
      ↓
API Gateway updated
      ↓
✅ Live on AWS
```

### 3. Verification
```
Run live tests
      ↓
Call Lambda via API Gateway
      ↓
Verify responses
      ↓
✅ Deployment successful
```

---

## 🌐 API Endpoint

After deployment to AWS Lambda + API Gateway:

```
https://YOUR_API_GATEWAY_ID.execute-api.ap-south-1.amazonaws.com/prod/fyers
```

### Test the Endpoint

```bash
# Get live quotes
curl -X GET "https://YOUR_API_GATEWAY_ID.execute-api.ap-south-1.amazonaws.com/prod/fyers/quotes?symbols=NSE:SBIN-EQ"

# Get historical data
curl -X POST "https://YOUR_API_GATEWAY_ID.execute-api.ap-south-1.amazonaws.com/prod/fyers/history" \
  -H "Content-Type: application/json" \
  -d '{"symbol":"NSE:SBIN-EQ","resolution":"D"}'
```

---

## 📝 Lambda Handler

Create `lambda_function.py` in your Lambda function:

```python
"""
AWS Lambda handler for Fyers API
"""

import json
import os
from fyers_client import get_fyers_client
from utils import parse_candle_data, calculate_adr

def lambda_handler(event, context):
    """
    Lambda handler for Fyers API
    
    Event:
        {
            "httpMethod": "GET" or "POST",
            "path": "/quotes" or "/history",
            "queryStringParameters": {...},
            "body": {...}
        }
    """
    
    try:
        # Get client
        client = get_fyers_client()
        
        # Route requests
        path = event.get('path', '')
        method = event.get('httpMethod', 'GET')
        
        if path == '/quotes' and method == 'GET':
            # Get live quotes
            symbols = event.get('queryStringParameters', {}).get('symbols', 'NSE:SBIN-EQ').split(',')
            response = client.get_live_quotes(symbols)
            
            return {
                'statusCode': 200,
                'body': json.dumps(response),
                'headers': {'Content-Type': 'application/json'}
            }
        
        elif path == '/history' and method == 'POST':
            # Get historical data
            body = json.loads(event.get('body', '{}'))
            symbol = body.get('symbol', 'NSE:SBIN-EQ')
            resolution = body.get('resolution', 'D')
            
            response = client.get_historical_data(symbol, resolution)
            
            return {
                'statusCode': 200,
                'body': json.dumps(response),
                'headers': {'Content-Type': 'application/json'}
            }
        
        else:
            return {
                'statusCode': 404,
                'body': json.dumps({'error': 'Endpoint not found'}),
                'headers': {'Content-Type': 'application/json'}
            }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)}),
            'headers': {'Content-Type': 'application/json'}
        }
```

---

## ☁️ AWS S3 for Test Results (Optional)

Save test artifacts to S3:

```yaml
- name: Upload results to S3
  run: |
    aws s3 cp fyers-api-test/test_results/ s3://fyers-api-results/ --recursive
  env:
    AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
    AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
```

---

## 🔐 Security Best Practices

✅ **DO:**
- Use IAM roles for Lambda
- Limit permissions (principle of least privilege)
- Rotate access keys regularly
- Use secrets in GitHub Actions
- Enable AWS CloudTrail logging
- Use VPC for Lambda (optional)

❌ **DON'T:**
- Commit AWS credentials
- Use root AWS account
- Share access keys
- Log sensitive data
- Keep old access keys

---

## 📊 Monitoring

### CloudWatch Logs
```bash
# View Lambda logs
aws logs tail /aws/lambda/fyers-api-test --follow
```

### CloudWatch Metrics
```
AWS Console → Lambda → fyers-api-test → Monitor

Metrics:
  ✅ Invocations
  ✅ Duration
  ✅ Errors
  ✅ Throttles
```

### Set Alarms
```
AWS Console → CloudWatch → Alarms

Alert on:
  ✅ Function errors > 0
  ✅ Duration > 30 seconds
  ✅ Throttles > 0
```

---

## 🚨 Troubleshooting

### "Permission denied" on Lambda update
**Solution:**
- Verify IAM user has `AWSLambdaFullAccess`
- Check AWS credentials in GitHub Secrets
- Verify region is correct

### "Lambda function not found"
**Solution:**
- Create function first: AWS Console → Lambda → Create function
- Or uncomment "Create Lambda if not exists" step
- Check function name matches

### "API Gateway timeout"
**Solution:**
- Increase Lambda timeout
- Check cold start time
- Optimize function code
- Check network connectivity

### "Access denied to Fyers API from Lambda"
**Solution:**
- Lambda needs internet access
- Check security group (if using VPC)
- Verify credentials in environment variables
- Check AWS Lambda execution role

---

## 📈 Scaling

### For Higher Traffic

```yaml
# Lambda Concurrency
aws lambda put-function-concurrency \
  --function-name fyers-api-test \
  --reserved-concurrent-executions 100

# API Gateway Throttling
aws apigateway update-stage \
  --rest-api-id YOUR_API_ID \
  --stage-name prod \
  --patch-operations op=replace,path=/*/*/throttle/rateLimit,value=10000
```

---

## 📚 Documentation

- [AWS Lambda Docs](https://docs.aws.amazon.com/lambda/)
- [API Gateway Docs](https://docs.aws.amazon.com/apigateway/)
- [IAM Best Practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/)
- [GitHub Actions AWS](https://github.com/aws-actions/configure-aws-credentials)

---

## ✅ Deployment Checklist

- [ ] AWS IAM user created
- [ ] Access keys generated and saved
- [ ] GitHub Secrets added (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY)
- [ ] Lambda function created (or auto-create enabled)
- [ ] API Gateway configured
- [ ] IAM role created for Lambda
- [ ] GitHub Actions workflow includes deploy step
- [ ] Test locally before deploying
- [ ] Verify deployment on AWS
- [ ] Monitor CloudWatch logs
- [ ] Set up alarms (optional)

---

## 🎯 Next Steps

1. ✅ Create AWS IAM user
2. ✅ Generate access keys
3. ✅ Add GitHub Secrets
4. ✅ Create Lambda function
5. ✅ Configure API Gateway
6. ✅ Update GitHub Actions workflow
7. ✅ Deploy and test
8. ✅ Monitor and maintain

---

## 📞 Support

For help with:
- **AWS Setup:** See AWS documentation
- **GitHub Actions:** See GITHUB_ACTIONS_SETUP.md
- **Fyers API:** See README.md
- **Troubleshooting:** See section above

---

*Last Updated: 2024-01-20*  
*Version: 1.0*  
*Status: Ready*
