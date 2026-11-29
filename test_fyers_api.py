"""
Comprehensive Test Suite for Fyers API
Tests live quotes, historical data, and market symbols
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any
import pandas as pd
from fyers_client import get_fyers_client

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FyersAPITester:
    """
    Test suite for Fyers API endpoints
    """
    
    def __init__(self):
        """Initialize tester with Fyers client"""
        try:
            self.client = get_fyers_client()
        except ValueError as e:
            logger.error(f"Failed to initialize client: {e}")
            self.client = None
    
    # ===== TEST SYMBOLS =====
    # Using popular Indian stocks for testing
    TEST_SYMBOLS = [
        "NSE:SBIN-EQ",      # State Bank of India
        "NSE:INFY-EQ",      # Infosys
        "NSE:TCS-EQ",       # Tata Consultancy Services
        "NSE:RELIANCE-EQ",  # Reliance Industries
        "NSE:HDFC-EQ",      # HDFC Bank
        "NSE:ITC-EQ",       # ITC Limited
        "NSE:LT-EQ",        # Larsen & Toubro
        "NSE:MARUTI-EQ",    # Maruti Suzuki
    ]
    
    def print_section(self, title: str):
        """Print formatted section header"""
        print("\n" + "="*80)
        print(f" {title}")
        print("="*80)
    
    def print_test_header(self, test_name: str):
        """Print test header"""
        print(f"\n📋 {test_name}")
        print("-" * 80)
    
    def test_connection(self) -> bool:
        """
        Test 1: Validate Fyers API connection
        """
        self.print_test_header("TEST 1: API Connection Validation")
        
        if not self.client:
            logger.error("❌ Client not initialized")
            return False
        
        is_valid = self.client.validate_connection()
        if is_valid:
            logger.info("✅ Connection test PASSED")
            return True
        else:
            logger.error("❌ Connection test FAILED")
            return False
    
    def test_live_quotes(self) -> bool:
        """
        Test 2: Get live market quotes
        """
        self.print_test_header("TEST 2: Live Market Quotes")
        
        if not self.client:
            return False
        
        try:
            logger.info(f"Fetching live quotes for {len(self.TEST_SYMBOLS)} symbols...")
            response = self.client.get_live_quotes(self.TEST_SYMBOLS)
            
            if 'error' in response:
                logger.error(f"❌ Failed to fetch quotes: {response['error']}")
                return False
            
            quotes = response.get('d', {}).get('v', [])
            
            if not quotes:
                logger.error("❌ No quote data received")
                return False
            
            # Display sample data
            print(f"\n✅ Received {len(quotes)} quotes")
            print(f"\nSample Quote Data:")
            print("-" * 80)
            
            for i, quote in enumerate(quotes[:3]):  # Show first 3
                symbol = quote.get('symbol', 'N/A')
                price = quote.get('ltp', 'N/A')
                bid = quote.get('bid', 'N/A')
                ask = quote.get('ask', 'N/A')
                volume = quote.get('volume', 'N/A')
                timestamp = quote.get('timestamp', 'N/A')
                
                print(f"\nSymbol: {symbol}")
                print(f"  Price (LTP):     {price}")
                print(f"  Bid:             {bid}")
                print(f"  Ask:             {ask}")
                print(f"  Volume:          {volume}")
                print(f"  Timestamp:       {timestamp}")
            
            # Save to file
            self._save_json(response, "live_quotes.json")
            logger.info("✅ Live quotes test PASSED")
            return True
            
        except Exception as e:
            logger.error(f"❌ Live quotes test FAILED: {e}")
            return False
    
    def test_historical_daily(self) -> bool:
        """
        Test 3: Get historical daily candle data
        """
        self.print_test_header("TEST 3: Historical Daily Data (Last 30 Days)")
        
        if not self.client:
            return False
        
        try:
            symbol = self.TEST_SYMBOLS[0]  # Test with first symbol
            logger.info(f"Fetching daily historical data for {symbol}...")
            
            response = self.client.get_historical_data(
                symbol=symbol,
                resolution="D"  # Daily
            )
            
            if 'error' in response:
                logger.error(f"❌ Failed to fetch data: {response['error']}")
                return False
            
            candles = response.get('candles', [])
            
            if not candles:
                logger.error("❌ No candle data received")
                return False
            
            print(f"\n✅ Received {len(candles)} daily candles for {symbol}")
            print(f"\nHistorical Daily Data Sample:")
            print("-" * 80)
            print(f"{'Date':<15} {'Open':<10} {'High':<10} {'Low':<10} {'Close':<10} {'Volume':<12}")
            print("-" * 80)
            
            for candle in candles[:5]:  # Show first 5
                ts = datetime.fromtimestamp(candle[0])
                date_str = ts.strftime("%Y-%m-%d")
                open_p = f"{candle[1]:.2f}"
                high = f"{candle[2]:.2f}"
                low = f"{candle[3]:.2f}"
                close = f"{candle[4]:.2f}"
                volume = f"{candle[5]:,.0f}"
                
                print(f"{date_str:<15} {open_p:<10} {high:<10} {low:<10} {close:<10} {volume:<12}")
            
            # Save to CSV
            self._save_candles_csv(candles, f"historical_daily_{symbol}.csv")
            logger.info("✅ Historical daily data test PASSED")
            return True
            
        except Exception as e:
            logger.error(f"❌ Historical daily test FAILED: {e}")
            return False
    
    def test_historical_hourly(self) -> bool:
        """
        Test 4: Get historical hourly candle data
        """
        self.print_test_header("TEST 4: Historical Hourly Data (Last 7 Days)")
        
        if not self.client:
            return False
        
        try:
            symbol = self.TEST_SYMBOLS[0]  # Test with first symbol
            
            # Set date range: last 7 days
            range_to = int(datetime.now().timestamp())
            range_from = int((datetime.now() - timedelta(days=7)).timestamp())
            
            logger.info(f"Fetching hourly historical data for {symbol} (last 7 days)...")
            
            response = self.client.get_historical_data(
                symbol=symbol,
                resolution="60",  # 1 hour
                range_from=range_from,
                range_to=range_to
            )
            
            if 'error' in response:
                logger.error(f"❌ Failed to fetch data: {response['error']}")
                return False
            
            candles = response.get('candles', [])
            
            if not candles:
                logger.error("❌ No candle data received")
                return False
            
            print(f"\n✅ Received {len(candles)} hourly candles for {symbol}")
            print(f"\nHistorical Hourly Data Sample:")
            print("-" * 80)
            print(f"{'DateTime':<20} {'Open':<10} {'High':<10} {'Low':<10} {'Close':<10}")
            print("-" * 80)
            
            for candle in candles[-5:]:  # Show last 5
                ts = datetime.fromtimestamp(candle[0])
                datetime_str = ts.strftime("%Y-%m-%d %H:%M")
                open_p = f"{candle[1]:.2f}"
                high = f"{candle[2]:.2f}"
                low = f"{candle[3]:.2f}"
                close = f"{candle[4]:.2f}"
                
                print(f"{datetime_str:<20} {open_p:<10} {high:<10} {low:<10} {close:<10}")
            
            # Save to CSV
            self._save_candles_csv(candles, f"historical_hourly_{symbol}.csv")
            logger.info("✅ Historical hourly data test PASSED")
            return True
            
        except Exception as e:
            logger.error(f"❌ Historical hourly test FAILED: {e}")
            return False
    
    def test_historical_5min(self) -> bool:
        """
        Test 5: Get historical 5-minute candle data
        """
        self.print_test_header("TEST 5: Historical 5-Minute Data (Today)")
        
        if not self.client:
            return False
        
        try:
            symbol = self.TEST_SYMBOLS[0]  # Test with first symbol
            
            # Set date range: today only
            today_start = int(datetime.combine(datetime.today(), datetime.min.time()).timestamp())
            today_end = int(datetime.now().timestamp())
            
            logger.info(f"Fetching 5-min historical data for {symbol} (today)...")
            
            response = self.client.get_historical_data(
                symbol=symbol,
                resolution="5",  # 5 minutes
                range_from=today_start,
                range_to=today_end
            )
            
            if 'error' in response:
                logger.error(f"❌ Failed to fetch data: {response['error']}")
                return False
            
            candles = response.get('candles', [])
            
            if not candles:
                logger.warning("⚠️  No candle data received (market may be closed)")
                return True
            
            print(f"\n✅ Received {len(candles)} 5-min candles for {symbol}")
            print(f"\nHistorical 5-Minute Data Sample:")
            print("-" * 80)
            print(f"{'Time':<10} {'Open':<10} {'High':<10} {'Low':<10} {'Close':<10} {'Volume':<10}")
            print("-" * 80)
            
            for candle in candles[-5:]:  # Show last 5
                ts = datetime.fromtimestamp(candle[0])
                time_str = ts.strftime("%H:%M")
                open_p = f"{candle[1]:.2f}"
                high = f"{candle[2]:.2f}"
                low = f"{candle[3]:.2f}"
                close = f"{candle[4]:.2f}"
                volume = f"{candle[5]:,.0f}"
                
                print(f"{time_str:<10} {open_p:<10} {high:<10} {low:<10} {close:<10} {volume:<10}")
            
            logger.info("✅ Historical 5-min data test PASSED")
            return True
            
        except Exception as e:
            logger.error(f"❌ Historical 5-min test FAILED: {e}")
            return False
    
    def test_market_symbols(self) -> bool:
        """
        Test 6: Get market symbols/tickers
        """
        self.print_test_header("TEST 6: Market Symbols/Tickers")
        
        if not self.client:
            return False
        
        try:
            logger.info("Fetching market symbols...")
            
            response = self.client.get_market_symbols()
            
            if 'error' in response:
                logger.error(f"❌ Failed to fetch symbols: {response['error']}")
                return False
            
            symbols_data = response.get('d', {})
            
            print(f"\n✅ Received market symbols data")
            print(f"\nAvailable Markets:")
            print("-" * 80)
            
            for market, count in symbols_data.items():
                print(f"  {market}: {count} symbols")
            
            # Save to file
            self._save_json(symbols_data, "market_symbols.json")
            logger.info("✅ Market symbols test PASSED")
            return True
            
        except Exception as e:
            logger.error(f"❌ Market symbols test FAILED: {e}")
            return False
    
    def _save_json(self, data: Dict[str, Any], filename: str):
        """Save data to JSON file"""
        filepath = f"test_results/{filename}"
        os.makedirs("test_results", exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"📁 Saved to {filepath}")
    
    def _save_candles_csv(self, candles: List[List], filename: str):
        """Save candle data to CSV"""
        filepath = f"test_results/{filename}"
        os.makedirs("test_results", exist_ok=True)
        
        data = []
        for candle in candles:
            ts = datetime.fromtimestamp(candle[0])
            data.append({
                'timestamp': ts,
                'open': candle[1],
                'high': candle[2],
                'low': candle[3],
                'close': candle[4],
                'volume': candle[5]
            })
        
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False)
        
        logger.info(f"📁 Saved to {filepath}")
    
    def run_all_tests(self) -> Dict[str, bool]:
        """
        Run all tests and return results
        """
        self.print_section("FYERS API TEST SUITE")
        
        results = {
            "Connection": self.test_connection(),
            "Live Quotes": self.test_live_quotes(),
            "Historical Daily": self.test_historical_daily(),
            "Historical Hourly": self.test_historical_hourly(),
            "Historical 5-Min": self.test_historical_5min(),
            "Market Symbols": self.test_market_symbols(),
        }
        
        # Print summary
        self.print_section("TEST RESULTS SUMMARY")
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        print(f"\n{'Test':<25} {'Status':<10}")
        print("-" * 35)
        
        for test_name, passed_test in results.items():
            status = "✅ PASS" if passed_test else "❌ FAIL"
            print(f"{test_name:<25} {status:<10}")
        
        print("-" * 35)
        print(f"{'TOTAL':<25} {passed}/{total} PASSED")
        
        if passed == total:
            logger.info("🎉 ALL TESTS PASSED!")
        else:
            logger.warning(f"⚠️  {total - passed} test(s) failed")
        
        return results


def main():
    """Main test execution"""
    tester = FyersAPITester()
    results = tester.run_all_tests()
    
    # Return exit code based on results
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    exit(main())
