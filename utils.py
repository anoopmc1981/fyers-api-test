"""
Utility functions for Fyers API data processing
Helper functions for ADR Scanner integration
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple
import json


def parse_candle_data(candles: List[List]) -> pd.DataFrame:
    """
    Convert Fyers candle data to pandas DataFrame
    
    Args:
        candles: List of [timestamp, open, high, low, close, volume]
        
    Returns:
        DataFrame with OHLCV data
    """
    data = []
    for candle in candles:
        data.append({
            'timestamp': datetime.fromtimestamp(candle[0]),
            'open': candle[1],
            'high': candle[2],
            'low': candle[3],
            'close': candle[4],
            'volume': candle[5]
        })
    
    df = pd.DataFrame(data)
    df.set_index('timestamp', inplace=True)
    return df


def calculate_adr(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """
    Calculate Average Daily Range (ADR)
    
    Args:
        df: DataFrame with OHLCV data
        period: Number of days for average (default 14)
        
    Returns:
        DataFrame with ADR calculated
    """
    df['daily_range'] = df['high'] - df['low']
    df['adr'] = df['daily_range'].rolling(window=period).mean()
    return df


def calculate_adr_levels(df: pd.DataFrame, adr_multiplier: float = 1.0) -> Dict[str, float]:
    """
    Calculate ADR upper and lower levels
    
    Args:
        df: DataFrame with OHLCV data and ADR
        adr_multiplier: Multiplier for ADR (default 1.0 = 100%)
        
    Returns:
        Dict with current_price, upper_level, lower_level
    """
    if 'adr' not in df.columns:
        df = calculate_adr(df)
    
    current_price = df['close'].iloc[-1]
    current_adr = df['adr'].iloc[-1]
    
    if pd.isna(current_adr):
        return {
            'current_price': current_price,
            'adr': None,
            'upper_level': None,
            'lower_level': None,
            'error': 'Insufficient data to calculate ADR'
        }
    
    adr_value = current_adr * adr_multiplier
    
    return {
        'current_price': current_price,
        'adr': current_adr,
        'upper_level': current_price + adr_value,
        'lower_level': current_price - adr_value,
        'adr_multiplier': adr_multiplier
    }


def detect_crossing(df: pd.DataFrame, upper_level: float, lower_level: float) -> Dict[str, Any]:
    """
    Detect if price crossed ADR levels
    
    Args:
        df: DataFrame with OHLCV data
        upper_level: ADR upper level
        lower_level: ADR lower level
        
    Returns:
        Dict with crossing information
    """
    current_price = df['close'].iloc[-1]
    previous_price = df['close'].iloc[-2] if len(df) > 1 else current_price
    current_high = df['high'].iloc[-1]
    current_low = df['low'].iloc[-1]
    
    crossing_type = 'none'
    crossing_time = None
    
    # Check for upper level crossing
    if previous_price <= upper_level < current_high:
        crossing_type = 'upper'
        crossing_time = df.index[-1]
    # Check for lower level crossing
    elif previous_price >= lower_level > current_low:
        crossing_type = 'lower'
        crossing_time = df.index[-1]
    
    return {
        'crossing_type': crossing_type,
        'crossing_time': crossing_time,
        'current_price': current_price,
        'upper_level': upper_level,
        'lower_level': lower_level,
        'is_crossing': crossing_type != 'none'
    }


def filter_crossings(crossings: List[Dict], crossing_type: str = 'all') -> List[Dict]:
    """
    Filter crossings by type
    
    Args:
        crossings: List of crossing data
        crossing_type: 'upper', 'lower', or 'all'
        
    Returns:
        Filtered list of crossings
    """
    if crossing_type == 'all':
        return crossings
    
    return [c for c in crossings if c['crossing_type'] == crossing_type]


def format_crossing_report(crossings: List[Dict]) -> str:
    """
    Format crossings as readable report
    
    Args:
        crossings: List of crossing data
        
    Returns:
        Formatted string report
    """
    report = []
    report.append("=" * 80)
    report.append(f"ADR Crossing Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("=" * 80)
    
    upper_crossings = [c for c in crossings if c['crossing_type'] == 'upper']
    lower_crossings = [c for c in crossings if c['crossing_type'] == 'lower']
    
    report.append(f"\nUpper ADR Crossings: {len(upper_crossings)}")
    report.append("-" * 80)
    for crossing in upper_crossings:
        report.append(f"  Symbol: {crossing.get('symbol', 'N/A')}")
        report.append(f"  Current Price: {crossing.get('current_price', 'N/A')}")
        report.append(f"  Upper Level: {crossing.get('upper_level', 'N/A')}")
        report.append(f"  Time: {crossing.get('crossing_time', 'N/A')}")
        report.append("")
    
    report.append(f"\nLower ADR Crossings: {len(lower_crossings)}")
    report.append("-" * 80)
    for crossing in lower_crossings:
        report.append(f"  Symbol: {crossing.get('symbol', 'N/A')}")
        report.append(f"  Current Price: {crossing.get('current_price', 'N/A')}")
        report.append(f"  Lower Level: {crossing.get('lower_level', 'N/A')}")
        report.append(f"  Time: {crossing.get('crossing_time', 'N/A')}")
        report.append("")
    
    report.append("=" * 80)
    
    return "\n".join(report)


def export_to_csv(crossings: List[Dict], filename: str = "crossings.csv"):
    """
    Export crossings to CSV
    
    Args:
        crossings: List of crossing data
        filename: Output filename
    """
    df = pd.DataFrame(crossings)
    df.to_csv(filename, index=False)
    print(f"✅ Exported {len(crossings)} crossings to {filename}")


def export_to_json(crossings: List[Dict], filename: str = "crossings.json"):
    """
    Export crossings to JSON
    
    Args:
        crossings: List of crossing data
        filename: Output filename
    """
    with open(filename, 'w') as f:
        json.dump(crossings, f, indent=2, default=str)
    print(f"✅ Exported {len(crossings)} crossings to {filename}")


def get_market_hours() -> Tuple[str, str]:
    """
    Get Indian stock market trading hours
    
    Returns:
        Tuple of (opening_time, closing_time)
    """
    return ("09:15", "15:30")


def is_market_open() -> bool:
    """
    Check if Indian stock market is currently open
    
    Returns:
        True if market is open, False otherwise
    """
    now = datetime.now()
    
    # Market closed on weekends (5=Saturday, 6=Sunday)
    if now.weekday() >= 5:
        return False
    
    # Market hours: 9:15 AM - 3:30 PM IST
    market_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
    market_close = now.replace(hour=15, minute=30, second=0, microsecond=0)
    
    return market_open <= now <= market_close


def get_time_to_market_open() -> Dict[str, int]:
    """
    Get time remaining until market opens
    
    Returns:
        Dict with days, hours, minutes
    """
    now = datetime.now()
    
    if is_market_open():
        return {'status': 'open', 'seconds': 0}
    
    # Calculate next market open
    next_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
    
    # If past market close today, market opens tomorrow
    if now > next_open.replace(hour=15, minute=30):
        next_open += timedelta(days=1)
    
    # If weekend, move to Monday
    if next_open.weekday() >= 5:
        days_until_monday = 7 - next_open.weekday()
        next_open += timedelta(days=days_until_monday)
    
    delta = next_open - now
    
    return {
        'status': 'closed',
        'seconds': int(delta.total_seconds()),
        'hours': delta.seconds // 3600,
        'minutes': (delta.seconds % 3600) // 60,
        'next_open': next_open.isoformat()
    }


# Example Usage
if __name__ == "__main__":
    
    # Example: Parse candle data
    sample_candles = [
        [1699564800, 550.00, 552.50, 549.75, 551.50, 2500000],
        [1699651200, 551.50, 553.00, 551.00, 552.00, 2300000],
    ]
    
    df = parse_candle_data(sample_candles)
    print("Parsed Candle Data:")
    print(df)
    print()
    
    # Calculate ADR
    df = calculate_adr(df)
    print("With ADR:")
    print(df)
    print()
    
    # Get ADR levels
    levels = calculate_adr_levels(df)
    print("ADR Levels:")
    print(json.dumps(levels, indent=2, default=str))
    print()
    
    # Check market status
    print(f"Market Status: {'Open' if is_market_open() else 'Closed'}")
    print(f"Time to Market Open: {get_time_to_market_open()}")
