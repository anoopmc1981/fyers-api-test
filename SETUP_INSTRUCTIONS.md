# Fyers API Test Suite - Complete Setup Instructions

Complete step-by-step guide to set up and run the Fyers API test suite.

## 🎯 Goal

Create a separate test repository to validate Fyers API integration (live quotes, historical data, market symbols) before integrating into ADR Scanner project.

## ✅ Prerequisites

- Python 3.8 or higher
- Git installed
- Fyers trading account with API access
- Fyers App ID and Access Token

## 🚀 Setup Steps

### Step 1: Get Fyers Credentials

1. Login to [Fyers Trading Dashboard](https://trade.fyers.in/dashboard)
2. Navigate to **Developer Settings** or **API Console**
3. Create a new application or access existing one
4. Copy the following:
   - **App ID** (also called Client ID)
   - **Access Token** (Bearer token)
5. Keep these safe - you'll need them in Step 4

### Step 2: Repository is Ready

The repository is already cloned at:
```
D:\Project\Git-AI-Projects\fyers-api-test
```

Verify it exists and contains files:
```bash
cd D:\Project\Git-AI-Projects\fyers-api-test
dir
```

You should see:
- `fyers_client.py`
- `test_fyers_api.py`
- `utils.py`
- `requirements.txt`
- `README.md`
- And other documentation files

### Step 3: Install Python Dependencies

Open PowerShell in the project directory:

```bash
cd D:\Project\Git-AI-Projects\fyers-api-test
pip install -r requirements.txt
```

This installs:
- `fyers-apiv3` - Fyers API client library
- `python-dotenv` - Environment variable management
- `requests` - HTTP requests library
- `pandas` - Data processing library
- `pytest` - Testing framework (optional)

**Expected output:**
```
Successfully installed fyers-apiv3-1.0.1 python-dotenv-1.0.0 requests-2.31.0 pandas-2.1.1 ...
```

### Step 4: Configure Credentials

#### Option A: Using .env File (Recommended)

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Open `.env` in a text editor and fill in your credentials:
   ```
   FYERS_APP_ID=your_app_id_from_step_1
   FYERS_ACCESS_TOKEN=your_access_token_from_step_1
   ```

3. Save the file

**Important:** `.env` is in `.gitignore` to prevent accidental credential commits.

#### Option B: Using Environment Variables

```powershell
$env:FYERS_APP_ID = "your_app_id"
$env:FYERS_ACCESS_TOKEN = "your_access_token"
```

### Step 5: Verify Setup (Optional)

Run the diagnostic script to check everything:

```bash
python diagnose.py
```

Expected output:
```
✅ Python Environment
✅ Required Packages
✅ Fyers Credentials
✅ Project Files
✅ Network Connectivity
✅ Fyers API Connection

🎉 All checks passed! Your setup is ready.
```

If any checks fail, the diagnostic will tell you how to fix them.

## ▶️ Running Tests

### Run All Tests

```bash
python test_fyers_api.py
```

This will:
1. ✅ Validate API connection
2. ✅ Fetch live quotes for 8 Indian stocks
3. ✅ Get 30 days of daily candle data
4. ✅ Get 7 days of hourly candle data
5. ✅ Get today's 5-minute candle data
6. ✅ Retrieve available market symbols

**Expected output:**
```
================================================================================
 FYERS API TEST SUITE
================================================================================

📋 TEST 1: API Connection Validation
--------------------------------------------------------------------------------
2024-01-20 10:30:45 - INFO - Validating Fyers API connection...
✅ Connection test PASSED

📋 TEST 2: Live Market Quotes
--------------------------------------------------------------------------------
Fetching live quotes for 8 symbols...
✅ Received 8 quotes

Sample Quote Data:
Symbol: NSE:SBIN-EQ
  Price (LTP):     550.25
  Bid:             550.20
  Ask:             550.30
  Volume:          1500000
  Timestamp:       1699564800

... (more tests)

================================================================================
 TEST RESULTS SUMMARY
================================================================================

Test                      Status    
-----------------------------------
Connection                ✅ PASS
Live Quotes               ✅ PASS
Historical Daily          ✅ PASS
Historical Hourly         ✅ PASS
Historical 5-Min          ✅ PASS
Market Symbols            ✅ PASS
-----------------------------------
TOTAL                     6/6 PASSED

🎉 ALL TESTS PASSED!
```

### Run Specific Test

```python
# In Python REPL
from test_fyers_api import FyersAPITester

tester = FyersAPITester()

# Test live quotes
tester.test_live_quotes()

# Test historical daily
tester.test_historical_daily()

# Test market symbols
tester.test_market_symbols()
```

## 📊 Test Output Files

After running tests, check the `test_results/` folder:

```
test_results/
├── live_quotes.json              # Current market prices (8 stocks)
├── market_symbols.json           # Available market symbols
├── historical_daily_NSE:SBIN-EQ.csv    # 30 days of daily candles
└── historical_hourly_NSE:SBIN-EQ.csv   # 7 days of hourly candles
```

**Sample live_quotes.json:**
```json
{
  "success": true,
  "d": {
    "v": [
      {
        "symbol": "NSE:SBIN-EQ",
        "ltp": 550.25,
        "bid": 550.20,
        "ask": 550.30,
        "volume": 1500000,
        "timestamp": 1699564800
      },
      ...
    ]
  }
}
```

**Sample historical_daily_*.csv:**
```
timestamp,open,high,low,close,volume
2024-01-20 00:00:00,550.00,552.50,549.75,551.50,2500000
2024-01-19 00:00:00,548.50,550.75,548.00,550.00,2200000
...
```

## 🧪 Test Symbols

All tests use these 8 popular Indian stocks:

| Symbol | Company | Sector |
|--------|---------|--------|
| NSE:SBIN-EQ | State Bank of India | Banking |
| NSE:INFY-EQ | Infosys | IT |
| NSE:TCS-EQ | Tata Consultancy Services | IT |
| NSE:RELIANCE-EQ | Reliance Industries | Energy |
| NSE:HDFC-EQ | HDFC Bank | Banking |
| NSE:ITC-EQ | ITC Limited | FMCG |
| NSE:LT-EQ | Larsen & Toubro | Infrastructure |
| NSE:MARUTI-EQ | Maruti Suzuki | Automotive |

## 🔍 Data Available

| Data Type | Range | Frequency | Availability |
|-----------|-------|-----------|--------------|
| Live Quotes | Real-time | Instant | Market hours + extended |
| Daily Candles | 30 days | 1 day | Always available |
| Hourly Candles | 7 days | 1 hour | Intraday data only |
| 5-Min Candles | Today only | 5 minutes | Market hours only |

**Market Hours:** 9:15 AM - 3:30 PM IST, Monday-Friday

## ⚠️ Troubleshooting

### "Missing Fyers credentials in environment variables"
```
Solution:
1. Verify .env file exists in project root
2. Check format: FYERS_APP_ID=xxx
3. Restart Python after creating .env
4. Run: python diagnose.py
```

### "API Error: Invalid token"
```
Solution:
1. Generate new token from Fyers Dashboard
2. Update FYERS_ACCESS_TOKEN in .env
3. Restart Python
4. Run tests again
```

### "No quote data received"
```
Solution:
1. Check if market is open (9:15 AM - 3:30 PM IST)
2. If market closed, use daily/historical data
3. Verify symbols are correct
4. Check internet connection
```

### "No candle data for 5-minute"
```
Solution:
1. Market may be closed
2. Try with daily resolution (resolution='D')
3. Or hourly (resolution='60')
4. Run during market hours
```

### "ModuleNotFoundError: No module named 'fyers_apiv3'"
```
Solution:
1. Run: pip install -r requirements.txt
2. Verify Python version: python --version (need 3.8+)
3. If using virtual environment, activate it first
```

### "Connection timeout"
```
Solution:
1. Check internet connection
2. Verify Fyers API is accessible (ping api-t2.fyers.in)
3. Check firewall settings
4. Try again later
```

## 🛠️ Using in Your Code

After verifying tests pass, use in Python:

```python
# Import client
from fyers_client import get_fyers_client
from utils import parse_candle_data, calculate_adr

# Initialize
client = get_fyers_client()

# Get live quotes
response = client.get_live_quotes(['NSE:SBIN-EQ', 'NSE:INFY-EQ'])
quotes = response['d']['v']
print(f"Current price: {quotes[0]['ltp']}")

# Get historical data
response = client.get_historical_data(
    symbol='NSE:SBIN-EQ',
    resolution='D'  # 'D'=daily, '60'=hourly, '5'=5min
)

# Parse to DataFrame
df = parse_candle_data(response['candles'])
print(df)

# Calculate ADR
df = calculate_adr(df)
print(df['adr'])
```

## 🔄 Integration Workflow

```
1. ✅ Setup test suite (this document)
   └─ Run all tests, verify PASS

2. ✅ Validate data (review test_results/)
   └─ Check live quotes updating
   └─ Verify historical data structure

3. ✅ Copy to ADR Scanner
   └─ Copy fyers_client.py
   └─ Copy utils.py
   └─ Update imports

4. ✅ Replace mock API
   └─ Remove mock API calls
   └─ Use live Fyers API

5. ✅ Test ADR calculations
   └─ Verify ADR levels correct
   └─ Test crossing detection

6. ✅ Deploy
   └─ Commit changes
   └─ Deploy to production
   └─ Monitor performance
```

See `INTEGRATION_GUIDE.md` for detailed integration steps.

## 📚 Documentation

- **README.md** - Full documentation with API details
- **QUICKSTART.md** - 5-minute quick start guide
- **INTEGRATION_GUIDE.md** - Step-by-step integration into ADR Scanner
- **PROJECT_STRUCTURE.md** - Project layout and file descriptions
- **SETUP_INSTRUCTIONS.md** - This file

## ✅ Verification Checklist

After setup, verify:

- [ ] Python 3.8+ installed (`python --version`)
- [ ] Dependencies installed (`pip list | grep fyers`)
- [ ] `.env` file created with credentials
- [ ] All 6 tests pass (`python test_fyers_api.py`)
- [ ] `test_results/` folder has output files
- [ ] No errors in output
- [ ] Live prices are realistic
- [ ] Historical data has correct structure

## 🎉 You're Ready!

Once all tests pass:

1. ✅ Fyers API is validated and working
2. ✅ Data structure is confirmed
3. ✅ Ready to integrate into ADR Scanner

**Next step:** Read `INTEGRATION_GUIDE.md` to integrate into ADR Scanner

## 📞 Support

If you encounter issues:

1. Run diagnostic: `python diagnose.py`
2. Check troubleshooting section above
3. Review Fyers documentation: https://docs.fyers.in/
4. Check API status: https://trade.fyers.in/dashboard

## 🔐 Important Security Notes

- **Never** commit `.env` file to git
- **Never** log or print API credentials
- **Never** share access tokens in code/comments
- Always use environment variables for secrets
- Regenerate token if accidentally exposed
- Keep credentials in `.env` only

---

**Last Updated:** 2024-01-20
**Version:** 1.0
**Status:** Ready for Testing
