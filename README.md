# Fyers API Test Suite

Comprehensive testing framework for Fyers API integration. Tests live quotes, historical candle data, and market symbols without affecting the main ADR Scanner project.

## 📋 What Gets Tested

- **Connection Validation** - Verify API credentials and connectivity
- **Live Market Quotes** - Fetch current prices for 8 popular Indian stocks
- **Historical Daily Data** - Get 30 days of daily candles (OHLCV)
- **Historical Hourly Data** - Get 7 days of hourly candles (OHLCV)
- **Historical 5-Minute Data** - Get today's 5-minute candles (OHLCV)
- **Market Symbols** - Retrieve available stock symbols/tickers

## 🚀 Setup

### 1. Prerequisites

- Python 3.8+
- Fyers trading account with API access
- Fyers API credentials (App ID & Access Token)

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Credentials

**Option A: Using .env file (Recommended)**

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your Fyers credentials:
   ```
   FYERS_APP_ID=your_app_id_here
   FYERS_ACCESS_TOKEN=your_access_token_here
   ```

**Option B: Environment Variables**

Set environment variables directly:
```bash
# Windows (PowerShell)
$env:FYERS_APP_ID = "your_app_id"
$env:FYERS_ACCESS_TOKEN = "your_access_token"

# Linux/Mac
export FYERS_APP_ID="your_app_id"
export FYERS_ACCESS_TOKEN="your_access_token"
```

### 4. Get Your Fyers Credentials

1. Log in to [Fyers Dashboard](https://trade.fyers.in/dashboard)
2. Navigate to **Developer Settings** or **API Console**
3. Create an app and get:
   - **App ID** (Client ID)
   - **Access Token** (Bearer token for API calls)

## ▶️ Running Tests

### Run All Tests
```bash
python test_fyers_api.py
```

### Run Specific Test (Python REPL)
```python
from test_fyers_api import FyersAPITester

tester = FyersAPITester()

# Test live quotes
tester.test_live_quotes()

# Test historical daily
tester.test_historical_daily()

# Test market symbols
tester.test_market_symbols()
```

## 📊 Test Output

Each test produces:

1. **Console Output** - Real-time test results with sample data
2. **JSON Files** - `test_results/live_quotes.json`, `test_results/market_symbols.json`
3. **CSV Files** - Historical data: `test_results/historical_daily_*.csv`, `test_results/historical_hourly_*.csv`

### Sample Output Structure

```
Live Quote Data:
Symbol: NSE:SBIN-EQ
  Price (LTP):     550.25
  Bid:             550.20
  Ask:             550.30
  Volume:          1500000
  Timestamp:       1699564800

Historical Daily Data:
Date           Open       High       Low        Close      Volume
2024-01-15     550.00     552.50     549.75     551.50     2500000
2024-01-14     548.50     550.75     548.00     550.00     2200000
...
```

## 🔍 Test Symbols

The suite tests with 8 popular Indian stocks:

- **NSE:SBIN-EQ** - State Bank of India
- **NSE:INFY-EQ** - Infosys
- **NSE:TCS-EQ** - Tata Consultancy Services
- **NSE:RELIANCE-EQ** - Reliance Industries
- **NSE:HDFC-EQ** - HDFC Bank
- **NSE:ITC-EQ** - ITC Limited
- **NSE:LT-EQ** - Larsen & Toubro
- **NSE:MARUTI-EQ** - Maruti Suzuki

## 📈 Data Ranges

| Data Type | Range | Frequency |
|-----------|-------|-----------|
| Live Quotes | Real-time | Instant |
| Daily Candles | Last 30 days | 1 day |
| Hourly Candles | Last 7 days | 1 hour |
| 5-Min Candles | Today only | 5 minutes |

## 🛠️ Project Structure

```
fyers-api-test/
├── requirements.txt          # Python dependencies
├── .env.example              # Template for credentials
├── fyers_client.py           # Fyers API client wrapper
├── test_fyers_api.py         # Test suite
├── test_results/             # Generated test outputs
│   ├── live_quotes.json
│   ├── market_symbols.json
│   ├── historical_daily_*.csv
│   └── historical_hourly_*.csv
└── README.md                 # This file
```

## 🔗 Integration with ADR Scanner

After verifying all tests pass, integrate this code into the ADR Scanner project:

1. Copy `fyers_client.py` to ADR Scanner
2. Use `get_fyers_client()` to initialize API access
3. Call methods for live quotes, historical data, etc.

**Example Usage in ADR Scanner:**

```python
from fyers_client import get_fyers_client

# Initialize client
client = get_fyers_client()

# Get live quotes
quotes = client.get_live_quotes(['NSE:SBIN-EQ', 'NSE:INFY-EQ'])

# Get historical data
historical = client.get_historical_data(
    symbol='NSE:SBIN-EQ',
    resolution='D'  # Daily
)

# Get market symbols
symbols = client.get_market_symbols()
```

## ⚠️ Troubleshooting

### "Missing Fyers credentials in environment variables"
- Verify `.env` file exists and has correct format
- Check environment variables are set
- Ensure no typos in `FYERS_APP_ID` or `FYERS_ACCESS_TOKEN`

### "API Error: Invalid token"
- Access token may have expired
- Generate a new token from Fyers Dashboard
- Update `.env` with new token

### "No quote data received"
- Market may be closed (Indian market hours: 9:15 AM - 3:30 PM IST)
- Try with specific symbols or wait for market to open

### "No candle data received for 5-minute data"
- Market may be closed
- Try with daily or hourly data instead

## 📚 Fyers API Documentation

- [Official Docs](https://docs.fyers.in/)
- [API Reference](https://docs.fyers.in/api/)
- [Websocket/Live Data](https://docs.fyers.in/websocket/)

## ✅ Next Steps

After all tests pass:

1. ✅ Verify live data retrieval works
2. ✅ Confirm historical data structure
3. ✅ Validate market symbols available
4. ✅ Integrate `fyers_client.py` into ADR Scanner
5. ✅ Update ADR Scanner to use live API instead of mock
6. ✅ Test ADR calculations with real data

## 📝 Notes

- This test suite uses public test symbols (NSE stocks)
- No real trades or orders are executed
- All data is read-only
- Results saved to `test_results/` for verification
- .gitignore should exclude `.env` to keep credentials safe

## 🤝 Support

For issues or questions:
1. Check Fyers [Discord Community](https://discord.gg/fyerstrade)
2. Review [Fyers Docs](https://docs.fyers.in/)
3. Contact Fyers Support
