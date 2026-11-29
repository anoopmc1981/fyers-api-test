# Fyers API Test Suite - Project Structure

## 📁 Repository Structure

```
fyers-api-test/
├── README.md                    # Main documentation
├── QUICKSTART.md                # 5-minute setup guide
├── INTEGRATION_GUIDE.md         # How to integrate with ADR Scanner
├── PROJECT_STRUCTURE.md         # This file
├── requirements.txt             # Python dependencies
├── .env.example                 # Credential template
├── .gitignore                   # Git ignore rules
│
├── fyers_client.py              # Main Fyers API client
├── utils.py                     # Utility functions for data processing
├── test_fyers_api.py            # Comprehensive test suite
│
└── test_results/                # Generated test outputs
    ├── live_quotes.json
    ├── market_symbols.json
    ├── historical_daily_*.csv
    └── historical_hourly_*.csv
```

## 📄 File Descriptions

### Core Files

#### `fyers_client.py`
**Purpose:** Fyers API client wrapper
**Key Classes:**
- `FyersClient` - Main API client with methods for:
  - `get_live_quotes()` - Fetch current market prices
  - `get_historical_data()` - Fetch candle data (1min, 5min, hourly, daily)
  - `get_market_symbols()` - Fetch available symbols
  - `get_market_status()` - Fetch market status
  - `validate_connection()` - Test API connection

**Key Functions:**
- `get_fyers_client()` - Factory function to create client from env variables

**Usage:**
```python
from fyers_client import get_fyers_client
client = get_fyers_client()
quotes = client.get_live_quotes(['NSE:SBIN-EQ'])
```

#### `test_fyers_api.py`
**Purpose:** Comprehensive test suite
**Key Class:**
- `FyersAPITester` - Runs all tests

**Tests Included:**
1. `test_connection()` - Validate API connection
2. `test_live_quotes()` - Get current prices for 8 stocks
3. `test_historical_daily()` - Get 30 days of daily candles
4. `test_historical_hourly()` - Get 7 days of hourly candles
5. `test_historical_5min()` - Get today's 5-minute candles
6. `test_market_symbols()` - Get available symbols

**Output:**
- Console: Real-time test results with sample data
- Files: JSON and CSV data saved to `test_results/`

**Usage:**
```bash
python test_fyers_api.py
```

#### `utils.py`
**Purpose:** Utility functions for data processing
**Key Functions:**
- `parse_candle_data()` - Convert candles to DataFrame
- `calculate_adr()` - Calculate 14-day ADR
- `calculate_adr_levels()` - Get upper/lower ADR levels
- `detect_crossing()` - Detect price crossings
- `filter_crossings()` - Filter crossings by type
- `format_crossing_report()` - Format report
- `export_to_csv()` / `export_to_json()` - Export data
- `is_market_open()` - Check market status
- `get_time_to_market_open()` - Get time until market opens

**Usage:**
```python
from utils import parse_candle_data, calculate_adr, calculate_adr_levels
df = parse_candle_data(candles)
df = calculate_adr(df)
levels = calculate_adr_levels(df)
```

### Documentation Files

#### `README.md`
Comprehensive documentation including:
- Setup instructions
- Test descriptions
- Data ranges
- Troubleshooting guide
- Integration reference

**When to read:**
- Initial setup
- Understanding test outputs
- API endpoint details

#### `QUICKSTART.md`
Fast-track setup guide for impatient developers:
- 5-minute setup
- Expected output
- Common issues
- Quick code examples

**When to read:**
- Want to get running quickly
- Need quick reference

#### `INTEGRATION_GUIDE.md`
Step-by-step guide for integrating with ADR Scanner:
- Files to copy
- Code changes needed
- Complete example implementation
- Testing checklist
- Deployment steps

**When to read:**
- After all tests pass
- Ready to integrate into ADR Scanner
- Need example implementation

#### `PROJECT_STRUCTURE.md` (This File)
Overview of repository structure and file purposes

**When to read:**
- Understanding project layout
- Finding specific files
- Understanding dependencies

### Configuration Files

#### `requirements.txt`
Python package dependencies:
```
fyers-apiv3==1.0.1      # Fyers API client
python-dotenv==1.0.0    # Environment variable management
requests==2.31.0        # HTTP library
pandas==2.1.1           # Data processing
pytest==7.4.2           # Testing framework (optional)
```

**Install:**
```bash
pip install -r requirements.txt
```

#### `.env.example`
Template for environment variables:
```
FYERS_APP_ID=your_app_id_here
FYERS_ACCESS_TOKEN=your_access_token_here
```

**Use:**
1. Copy to `.env`
2. Fill in with actual credentials
3. `.env` automatically loaded by `python-dotenv`

#### `.gitignore`
Files to exclude from git:
- `.env` (contains secrets)
- `__pycache__/` (compiled Python)
- `venv/` (virtual environment)
- `test_results/*.csv` (generated data)

**Important:** `.env` is NOT committed to prevent credential leaks

## 🔄 Data Flow

```
Fyers API
   ↑
   │ HTTP requests
   │
FyersClient
   ↑
   │ Uses
   │
test_fyers_api.py ────→ test_results/
   ↑                    - JSON files
   │                    - CSV files
   │
  .env (credentials)
```

## 📊 Test Data Flow

```
Fyers Live Market
        ↓
FyersClient.get_live_quotes()
        ↓
test_fyers_api.py::test_live_quotes()
        ↓
Console Output + test_results/live_quotes.json
```

## 🎯 Test Symbols

All tests use these 8 Indian stocks:
- NSE:SBIN-EQ (State Bank of India)
- NSE:INFY-EQ (Infosys)
- NSE:TCS-EQ (Tata Consultancy Services)
- NSE:RELIANCE-EQ (Reliance Industries)
- NSE:HDFC-EQ (HDFC Bank)
- NSE:ITC-EQ (ITC Limited)
- NSE:LT-EQ (Larsen & Toubro)
- NSE:MARUTI-EQ (Maruti Suzuki)

## 📈 Data Ranges

| Data Type | Range | Frequency |
|-----------|-------|-----------|
| Live | Real-time | Instant |
| Daily | 30 days | 1 day |
| Hourly | 7 days | 1 hour |
| 5-Min | Today | 5 minutes |

## 🔗 Dependencies

```
fyers_client.py
├── requests (HTTP calls to Fyers API)
├── dotenv (Load .env credentials)
└── datetime, json, logging (Standard library)

test_fyers_api.py
├── fyers_client.py
├── pandas (Data processing)
├── datetime, json, logging, os (Standard library)
└── typing (Type hints)

utils.py
├── pandas (DataFrame operations)
├── datetime, json, typing (Standard library)
└── Can work standalone
```

## 🚀 Workflow

### Phase 1: Setup
1. Clone repo: `git clone ...`
2. Install deps: `pip install -r requirements.txt`
3. Configure: Create `.env` with credentials
4. Test: `python test_fyers_api.py`

### Phase 2: Validation
1. ✅ All tests pass
2. ✅ Check `test_results/` files
3. ✅ Verify data structure
4. ✅ Confirm live prices updating

### Phase 3: Integration
1. Copy `fyers_client.py` to ADR Scanner
2. Copy `utils.py` to ADR Scanner
3. Update ADR Scanner imports
4. Replace mock API calls
5. Test ADR calculations
6. Deploy

### Phase 4: Monitoring
1. Monitor API response times
2. Check error rates
3. Validate ADR calculations
4. Alert on market hours
5. Log all crossings

## 🧪 Testing Strategy

**Unit Tests** (via pytest):
```bash
pytest test_fyers_api.py -v
```

**Manual Testing** (via Python REPL):
```python
from test_fyers_api import FyersAPITester
tester = FyersAPITester()
tester.test_live_quotes()
```

**Integration Testing** (in ADR Scanner):
```python
from fyers_client import get_fyers_client
from utils import calculate_adr_levels
# Test live ADR calculations
```

## 📋 Checklist for Usage

### Before Running Tests
- [ ] Python 3.8+ installed
- [ ] `pip install -r requirements.txt` completed
- [ ] `.env` file created with credentials
- [ ] Fyers account has API access

### After Running Tests
- [ ] All 6 tests show PASS
- [ ] `test_results/` directory created
- [ ] JSON files contain data
- [ ] CSV files have correct format
- [ ] No API errors in output

### Before Integration
- [ ] Copy `fyers_client.py` to ADR Scanner
- [ ] Copy `utils.py` to ADR Scanner
- [ ] Update imports in ADR Scanner
- [ ] `.env` configured in ADR Scanner
- [ ] Dependencies added to ADR Scanner

## 🔐 Security Notes

- **Never** commit `.env` file
- **Never** log API credentials
- **Never** share access tokens
- Use `.gitignore` to prevent accidents
- Regenerate token if exposed
- Use environment variables for secrets

## 🤝 Contributing

When modifying this test suite:
1. Test locally first
2. Update documentation
3. Keep backwards compatible
4. Add new tests for new features
5. Update INTEGRATION_GUIDE.md

## 📚 Additional Resources

- [Fyers API Documentation](https://docs.fyers.in/)
- [Python Requests Library](https://requests.readthedocs.io/)
- [Pandas Documentation](https://pandas.pydata.org/)
- [Environment Variables in Python](https://www.twilio.com/blog/2017/01/how-to-set-and-get-environment-variables-in-python.html)

## 🆘 Common Questions

**Q: How often should I run tests?**
A: Before each ADR Scanner update or weekly for validation.

**Q: Can I modify test symbols?**
A: Yes, edit `TEST_SYMBOLS` in `test_fyers_api.py`.

**Q: What if market is closed?**
A: Use daily/hourly historical data. 5-min data won't be available.

**Q: How to debug failed tests?**
A: Check logs in console output and verify `.env` credentials.

**Q: Can I run tests in production?**
A: Yes, tests are read-only and don't execute trades.
