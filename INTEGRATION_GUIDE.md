# Integration Guide - Using Fyers API Test Suite with ADR Scanner

This guide explains how to integrate the validated Fyers API client into your ADR Scanner project after all tests pass.

## 🔄 Integration Workflow

```
Test Suite (this repo)
     ↓ (verify all tests pass)
Copy validated code
     ↓
Integrate into ADR Scanner
     ↓
Replace mock API with live API
     ↓
Test ADR calculations
     ↓
Deploy
```

## 📦 What to Copy

After all tests pass, copy these files to your ADR Scanner project:

```
fyers-api-test/
├── fyers_client.py      ← Copy this
├── utils.py             ← Copy this
└── .env.example         ← Reference for credential setup
```

## 🛠️ Integration Steps

### Step 1: Copy Files

```bash
# From fyers-api-test repo
cp fyers_client.py D:\Project\Git-AI-Projects\adr-scanner\
cp utils.py D:\Project\Git-AI-Projects\adr-scanner\
```

### Step 2: Update ADR Scanner Dependencies

Add to ADR Scanner's `requirements.txt`:

```
fyers-apiv3==1.0.1
python-dotenv==1.0.0
pandas==2.1.1
```

### Step 3: Configure Credentials

Copy `.env.example` to your ADR Scanner:

```
D:\Project\Git-AI-Projects\adr-scanner\.env
```

Add your Fyers credentials:

```
FYERS_APP_ID=your_app_id
FYERS_ACCESS_TOKEN=your_access_token
```

### Step 4: Update ADR Scanner Code

Replace mock API calls with live Fyers API:

**Before (Mock API):**
```python
def get_stock_data(symbol):
    # Mock data from DynamoDB
    return mock_data[symbol]
```

**After (Live API):**
```python
from fyers_client import get_fyers_client
from utils import parse_candle_data, calculate_adr, calculate_adr_levels

# Initialize client once
client = get_fyers_client()

def get_stock_data(symbol):
    # Live data from Fyers
    response = client.get_live_quotes([symbol])
    if 'error' in response:
        raise Exception(f"Failed to get quotes: {response['error']}")
    
    quotes = response['d']['v']
    return quotes[0] if quotes else None


def get_historical_data(symbol, resolution='D', days=30):
    # Get historical candles from Fyers
    response = client.get_historical_data(
        symbol=symbol,
        resolution=resolution
    )
    
    if 'error' in response:
        raise Exception(f"Failed to get history: {response['error']}")
    
    candles = response['candles']
    df = parse_candle_data(candles)
    return df


def calculate_adr_for_symbol(symbol):
    # Get historical data and calculate ADR
    df = get_historical_data(symbol)
    
    # Calculate ADR (14-day average)
    from utils import calculate_adr, calculate_adr_levels
    df = calculate_adr(df)
    
    # Get current ADR levels
    levels = calculate_adr_levels(df, adr_multiplier=1.0)
    
    return levels
```

## 📊 Complete Example - ADR Scanner Integration

```python
"""
ADR Scanner with Live Fyers API Integration
"""

from fyers_client import get_fyers_client
from utils import (
    parse_candle_data,
    calculate_adr,
    calculate_adr_levels,
    detect_crossing,
    filter_crossings,
    is_market_open,
    get_time_to_market_open
)
import logging

logger = logging.getLogger(__name__)


class LiveADRScanner:
    """ADR Scanner using live Fyers API"""
    
    def __init__(self):
        self.client = get_fyers_client()
        self.symbols = []  # List of symbols to monitor
    
    def add_symbol(self, symbol):
        """Add symbol to monitor"""
        self.symbols.append(symbol)
    
    def scan_adr_crossings(self):
        """Scan all symbols for ADR crossings"""
        
        # Check market status
        if not is_market_open():
            logger.warning("Market is closed. Skipping scan.")
            return []
        
        crossings = []
        
        for symbol in self.symbols:
            try:
                # Get live price
                quote_response = self.client.get_live_quotes([symbol])
                if 'error' in quote_response:
                    logger.error(f"Failed to get quote for {symbol}: {quote_response['error']}")
                    continue
                
                quotes = quote_response['d']['v']
                if not quotes:
                    continue
                
                current_price = quotes[0].get('ltp')
                
                # Get historical data
                hist_response = self.client.get_historical_data(symbol, resolution='D')
                if 'error' in hist_response:
                    logger.error(f"Failed to get history for {symbol}: {hist_response['error']}")
                    continue
                
                # Parse candles to DataFrame
                candles = hist_response['candles']
                df = parse_candle_data(candles)
                
                # Calculate ADR
                df = calculate_adr(df)
                levels = calculate_adr_levels(df, adr_multiplier=1.0)
                
                # Detect crossing
                crossing = detect_crossing(
                    df,
                    upper_level=levels['upper_level'],
                    lower_level=levels['lower_level']
                )
                
                if crossing['is_crossing']:
                    crossing['symbol'] = symbol
                    crossing['adr'] = levels['adr']
                    crossings.append(crossing)
                    
                    logger.info(
                        f"✅ {symbol}: {crossing['crossing_type'].upper()} crossing detected "
                        f"at {current_price:.2f}"
                    )
            
            except Exception as e:
                logger.error(f"Error scanning {symbol}: {e}")
                continue
        
        return crossings
    
    def get_adr_levels(self, symbol):
        """Get current ADR levels for a symbol"""
        try:
            # Get historical data
            response = self.client.get_historical_data(symbol, resolution='D')
            if 'error' in response:
                raise Exception(f"Failed to get history: {response['error']}")
            
            # Parse and calculate
            candles = response['candles']
            df = parse_candle_data(candles)
            df = calculate_adr(df)
            
            levels = calculate_adr_levels(df)
            
            return {
                'symbol': symbol,
                'current_price': levels['current_price'],
                'adr': levels['adr'],
                'upper_level': levels['upper_level'],
                'lower_level': levels['lower_level']
            }
        
        except Exception as e:
            logger.error(f"Failed to get ADR levels for {symbol}: {e}")
            return None


# Usage Example
if __name__ == "__main__":
    
    # Initialize scanner
    scanner = LiveADRScanner()
    
    # Add symbols to monitor
    symbols = [
        "NSE:SBIN-EQ",
        "NSE:INFY-EQ",
        "NSE:TCS-EQ",
        "NSE:RELIANCE-EQ",
    ]
    
    for symbol in symbols:
        scanner.add_symbol(symbol)
    
    # Check market status
    if is_market_open():
        print("Market is OPEN. Starting ADR scan...")
        
        # Scan for crossings
        crossings = scanner.scan_adr_crossings()
        
        print(f"\n✅ Found {len(crossings)} ADR crossings:")
        for crossing in crossings:
            print(f"  - {crossing['symbol']}: {crossing['crossing_type'].upper()} at {crossing['current_price']:.2f}")
    
    else:
        time_info = get_time_to_market_open()
        print(f"Market is CLOSED. Next open: {time_info['next_open']}")
        
        # Still get ADR levels for analysis
        for symbol in symbols:
            levels = scanner.get_adr_levels(symbol)
            if levels:
                print(f"\n{symbol}:")
                print(f"  Current: {levels['current_price']:.2f}")
                print(f"  ADR: {levels['adr']:.2f}")
                print(f"  Upper: {levels['upper_level']:.2f}")
                print(f"  Lower: {levels['lower_level']:.2f}")
```

## 🔄 Transitioning from Mock to Live API

### Phase 1: Parallel Running
Run both mock and live APIs simultaneously to compare results:

```python
from fyers_client import get_fyers_client
# import mock_api  # Keep for comparison

client = get_fyers_client()

# Compare live vs mock
live_data = client.get_live_quotes(['NSE:SBIN-EQ'])
# mock_data = mock_api.get_quotes(['NSE:SBIN-EQ'])

print(f"Live: {live_data}")
# print(f"Mock: {mock_data}")
```

### Phase 2: Gradual Migration
Replace mock calls one endpoint at a time:

1. ✅ Replace live quotes endpoint first
2. ✅ Replace historical data endpoint
3. ✅ Remove mock API code
4. ✅ Delete mock data files

### Phase 3: Validation
Validate ADR calculations match expected behavior:

```python
# Test with known data
result = scanner.get_adr_levels('NSE:SBIN-EQ')

# Verify:
# - ADR values are reasonable (not 0, not null)
# - Upper/Lower levels are properly calculated
# - Live prices are updating
# - Crossings are detected correctly
```

## ⚠️ Error Handling

Add proper error handling for live API:

```python
def safe_get_quotes(symbols):
    """Get quotes with error handling"""
    try:
        response = client.get_live_quotes(symbols)
        
        if 'error' in response:
            logger.error(f"API Error: {response['error']}")
            # Fall back to cache or mock data
            return get_cached_quotes(symbols)
        
        return response['d']['v']
    
    except Exception as e:
        logger.error(f"Exception: {e}")
        # Implement fallback logic
        return None
```

## 📊 Monitoring and Logging

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('adr_scanner.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Log important events
logger.info("ADR Scanner started")
logger.info(f"Scanning {len(symbols)} symbols")
logger.error(f"Failed to get quotes for {symbol}")
logger.warning(f"Market will close in {time_remaining} minutes")
```

## 🧪 Testing Integration

After integrating, test thoroughly:

```bash
# 1. Test with single symbol
python -c "
from live_adr_scanner import LiveADRScanner
scanner = LiveADRScanner()
scanner.add_symbol('NSE:SBIN-EQ')
result = scanner.get_adr_levels('NSE:SBIN-EQ')
print(result)
"

# 2. Test with multiple symbols
# 3. Test crossing detection
# 4. Test error handling
# 5. Test market hours checking
```

## 📋 Checklist

Before deploying live:

- [ ] All test suite tests pass
- [ ] `fyers_client.py` copied to ADR Scanner
- [ ] `utils.py` copied to ADR Scanner
- [ ] `.env` configured with Fyers credentials
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Code updated to use `get_fyers_client()`
- [ ] Error handling implemented
- [ ] Logging configured
- [ ] Tested with single symbol
- [ ] Tested with multiple symbols
- [ ] ADR calculations validated
- [ ] Market hours checking implemented
- [ ] No sensitive data in code
- [ ] `.env` added to `.gitignore`

## 🚀 Deployment

After verification:

```bash
# 1. Create feature branch
git checkout -b feature/live-fyers-api

# 2. Commit changes
git add fyers_client.py utils.py .env.example .gitignore
git commit -m "feat: integrate live Fyers API"

# 3. Push and create PR
git push -u origin feature/live-fyers-api
gh pr create --title "Integrate live Fyers API" --body "..."

# 4. After approval, merge to main
git checkout main
git pull
git merge feature/live-fyers-api
git push
```

## 📞 Troubleshooting

**Issue: "No quote data received"**
- Market may be closed
- Check `is_market_open()` function
- Try fetching during market hours

**Issue: "ADR values are null"**
- Not enough historical data (need at least 14 days)
- Database query may be failing
- Check candle data structure

**Issue: "Credentials not found"**
- `.env` file missing or misconfigured
- Restart Python after creating `.env`
- Check environment variable names

## 📚 Reference

- [Fyers API Docs](https://docs.fyers.in/)
- [Test Suite README](./README.md)
- [Quick Start Guide](./QUICKSTART.md)

## ✅ Next Steps

1. ✅ Run full test suite
2. ✅ Copy validated code
3. ✅ Integrate into ADR Scanner
4. ✅ Test with live data
5. ✅ Deploy to production
6. ✅ Monitor performance
7. ✅ Iterate on ADR calculations
