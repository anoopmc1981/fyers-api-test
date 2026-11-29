# Quick Start Guide - Fyers API Testing

Get your Fyers API tests running in 5 minutes.

## ⚡ 5-Minute Setup

### Step 1: Install Dependencies
```bash
cd D:\Project\Git-AI-Projects\fyers-api-test
pip install -r requirements.txt
```

### Step 2: Add Credentials
Create `.env` file (copy from `.env.example`):

```
FYERS_APP_ID=your_app_id_here
FYERS_ACCESS_TOKEN=your_access_token_here
```

**How to get credentials:**
1. Go to https://trade.fyers.in/dashboard
2. Navigate to Developer/API Settings
3. Create app and copy App ID and Access Token
4. Paste into `.env` file

### Step 3: Run Tests
```bash
python test_fyers_api.py
```

## 🎯 What Happens

The test suite will:

1. ✅ Validate API connection
2. ✅ Fetch live quotes for 8 Indian stocks
3. ✅ Get 30 days of daily candle data (OHLCV)
4. ✅ Get 7 days of hourly candle data (OHLCV)
5. ✅ Get today's 5-minute candle data
6. ✅ Retrieve available market symbols

**Expected output:**
```
================================================================================
 FYERS API TEST SUITE
================================================================================

📋 TEST 1: API Connection Validation
--------------------------------------------------------------------------------
2024-01-20 10:30:45 - fyers_client - INFO - Validating Fyers API connection...
2024-01-20 10:30:46 - fyers_client - INFO - ✓ /market-status/ - Success
2024-01-20 10:30:46 - fyers_client - INFO - ✓ Fyers API connection successful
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
...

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

## 📂 Generated Files

After running tests, check `test_results/` folder:

- `live_quotes.json` - Current market prices
- `market_symbols.json` - Available symbols
- `historical_daily_NSE:SBIN-EQ.csv` - 30 days of daily data
- `historical_hourly_NSE:SBIN-EQ.csv` - 7 days of hourly data

## 🔧 Using in Your Code

```python
from fyers_client import get_fyers_client

# Initialize
client = get_fyers_client()

# Get live quotes
response = client.get_live_quotes(['NSE:SBIN-EQ', 'NSE:INFY-EQ'])
print(response['d']['v'])  # List of quotes

# Get historical daily data (last 30 days)
response = client.get_historical_data(
    symbol='NSE:SBIN-EQ',
    resolution='D'  # 'D' = daily, '60' = hourly, '5' = 5-min
)
print(response['candles'])  # List of candles: [timestamp, open, high, low, close, volume]

# Get market symbols
response = client.get_market_symbols()
print(response['d'])  # Available markets and symbol counts
```

## ⚠️ Common Issues

**Error: "Missing Fyers credentials"**
- Make sure `.env` file exists with correct format
- Restart Python after creating `.env`

**Error: "Invalid token"**
- Generate new token from Fyers Dashboard
- Update `.env` file

**Error: "No data received"**
- Market may be closed (9:15 AM - 3:30 PM IST weekdays only)
- Try with daily data instead of intraday

**ModuleNotFoundError: No module named 'fyers_apiv3'**
- Run `pip install -r requirements.txt` again
- Check Python version (3.8+ required)

## ✅ Next Steps

Once all tests pass:

1. Copy `fyers_client.py` to ADR Scanner project
2. Replace mock API calls with live Fyers API
3. Test ADR calculations with real data
4. Update ADR Scanner code to handle live prices

## 📞 Need Help?

- Check full README.md for detailed docs
- Review Fyers API docs: https://docs.fyers.in/
- Join Fyers Discord: https://discord.gg/fyerstrade
