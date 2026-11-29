"""
Fyers API Client Wrapper
Handles authentication and API calls for live quotes, historical data, and market tickers
Supports both OAuth2 and direct token authentication
"""

import os
import json
import logging
import hashlib
import base64
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FyersClient:
    """
    Wrapper for Fyers API v3
    Supports OAuth2 and direct token authentication
    Docs: https://docs.fyers.in/
    """
    
    def __init__(self, app_id: str, access_token: str = None, secret_id: str = None):
        """
        Initialize Fyers client with credentials
        
        Args:
            app_id: Fyers App ID (required)
            access_token: Fyers Access Token (optional, for direct auth)
            secret_id: Fyers Secret ID (optional, for OAuth2)
        """
        self.app_id = app_id
        self.access_token = access_token
        self.secret_id = secret_id
        self.base_url = "https://api-t2.fyers.in/api/v3"
        self.auth_url = "https://api-t1.fyers.in/api/v3/auth/login"
        self.session = requests.Session()
        
        if self.access_token:
            self._setup_bearer_auth(self.access_token)
            logger.info("✅ Fyers Client initialized with Bearer Token")
        else:
            logger.info("⚠️  Fyers Client initialized without token (OAuth2 mode)")
    
    def _setup_bearer_auth(self, access_token: str):
        """Setup bearer token authentication"""
        self.access_token = access_token
        self.session.headers.update({
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        })
    
    def generate_auth_url(self, redirect_url: str, nonce: str = None) -> str:
        """
        Generate OAuth2 authorization URL
        
        Args:
            redirect_url: Redirect URL configured in Fyers dashboard
            nonce: Optional nonce for security
            
        Returns:
            Authorization URL to redirect user
        """
        if not self.app_id or not self.secret_id:
            raise ValueError("App ID and Secret ID required for OAuth2")
        
        # Generate state/nonce for security
        if not nonce:
            nonce = hashlib.sha256(str(datetime.now()).encode()).hexdigest()[:10]
        
        auth_url = f"{self.auth_url}?client_id={self.app_id}&redirect_uri={redirect_url}&nonce={nonce}&response_type=code&state={nonce}"
        
        logger.info(f"Generated OAuth2 auth URL for redirect: {redirect_url}")
        return auth_url
    
    def exchange_code_for_token(self, auth_code: str, redirect_url: str) -> Dict[str, Any]:
        """
        Exchange authorization code for access token (OAuth2 flow)
        
        Args:
            auth_code: Authorization code from redirect
            redirect_url: Redirect URL used in auth request
            
        Returns:
            Response with access token
        """
        if not self.app_id or not self.secret_id:
            raise ValueError("App ID and Secret ID required for OAuth2")
        
        # Prepare request body
        payload = {
            "client_id": self.app_id,
            "client_secret": self.secret_id,
            "code": auth_code,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_url,
            "scope": "full_access"
        }
        
        try:
            response = requests.post(f"{self.auth_url}/token", json=payload)
            response.raise_for_status()
            result = response.json()
            
            if "access_token" in result:
                token = result["access_token"]
                self._setup_bearer_auth(token)
                logger.info("✅ Access token obtained successfully")
                return result
            else:
                logger.error(f"Token exchange failed: {result}")
                return {"error": result.get("message", "Unknown error")}
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Token exchange request failed: {e}")
            return {"error": str(e)}
    
    def validate_token(self) -> bool:
        """Validate if current token is still valid"""
        if not self.access_token:
            logger.warning("No token available for validation")
            return False
        
        try:
            result = self.get_market_status()
            return "error" not in result
        except Exception as e:
            logger.error(f"Token validation failed: {e}")
            return False
    
    def _make_request(self, endpoint: str, method: str = "GET", params: Optional[Dict] = None, data: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Make API request to Fyers
        
        Args:
            endpoint: API endpoint (e.g., '/quotes/')
            method: HTTP method (GET, POST)
            params: Query parameters
            data: Request body data
            
        Returns:
            Response JSON
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method == "GET":
                response = self.session.get(url, params=params)
            elif method == "POST":
                response = self.session.post(url, json=data)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            result = response.json()
            
            if result.get('code') != 200:
                logger.error(f"API Error: {result.get('message')}")
                return {"error": result.get('message'), "code": result.get('code')}
            
            logger.info(f"✓ {endpoint} - Success")
            return result
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            return {"error": str(e)}
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {e}")
            return {"error": "Invalid JSON response"}
    
    def get_live_quotes(self, symbols: List[str]) -> Dict[str, Any]:
        """
        Get live market data for symbols
        
        Args:
            symbols: List of symbols (e.g., ['NSE:SBIN-EQ', 'NSE:INFY-EQ'])
            
        Returns:
            Live quotes data
        """
        payload = {
            "symbols": symbols
        }
        
        logger.info(f"Fetching live quotes for {len(symbols)} symbols...")
        return self._make_request("/quotes/", method="POST", data=payload)
    
    def get_historical_data(
        self,
        symbol: str,
        resolution: str = "D",
        date_format: str = "1",
        range_from: Optional[int] = None,
        range_to: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get historical candle data
        
        Args:
            symbol: Symbol (e.g., 'NSE:SBIN-EQ')
            resolution: Candle resolution - '1' (1min), '5' (5min), '15' (15min), '60' (1hr), 'D' (daily), 'W' (weekly), 'M' (monthly)
            date_format: 1 for unix timestamp, 2 for string format
            range_from: Start timestamp (unix)
            range_to: End timestamp (unix)
            
        Returns:
            Historical candle data
        """
        # Set default date range (last 30 days) if not provided
        if range_to is None:
            range_to = int(datetime.now().timestamp())
        if range_from is None:
            range_from = int((datetime.now() - timedelta(days=30)).timestamp())
        
        payload = {
            "symbol": symbol,
            "resolution": resolution,
            "date_format": date_format,
            "range_from": range_from,
            "range_to": range_to
        }
        
        resolution_map = {
            '1': '1min',
            '5': '5min',
            '15': '15min',
            '60': '1hr',
            'D': 'daily',
            'W': 'weekly',
            'M': 'monthly'
        }
        
        logger.info(f"Fetching {resolution_map.get(resolution, resolution)} historical data for {symbol}...")
        return self._make_request("/history/", method="POST", data=payload)
    
    def get_market_symbols(self, group_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get list of market symbols/tickers
        
        Args:
            group_name: Optional filter (e.g., 'nse_eq', 'bse_eq')
            
        Returns:
            List of symbols
        """
        payload = {}
        if group_name:
            payload["group_name"] = group_name
        
        logger.info("Fetching market symbols...")
        return self._make_request("/master/", method="POST", data=payload)
    
    def get_market_status(self) -> Dict[str, Any]:
        """
        Get current market status
        
        Returns:
            Market status data
        """
        logger.info("Fetching market status...")
        return self._make_request("/market-status/", method="GET")
    
    def validate_connection(self) -> bool:
        """
        Validate API connection with a simple call
        
        Returns:
            True if connection successful, False otherwise
        """
        logger.info("Validating Fyers API connection...")
        result = self.get_market_status()
        
        if 'error' in result:
            logger.error(f"Connection validation failed: {result.get('error')}")
            return False
        
        logger.info("✓ Fyers API connection successful")
        return True


def get_fyers_client(app_id: str = None, access_token: str = None, secret_id: str = None) -> FyersClient:
    """
    Factory function to create Fyers client from environment variables or parameters
    
    Supports two authentication methods:
    
    1. Direct Token Authentication (Simple):
       Environment variables:
       - FYERS_APP_ID
       - FYERS_ACCESS_TOKEN
    
    2. OAuth2 Authentication (Recommended for GitHub Actions):
       Environment variables:
       - FYERS_APP_ID
       - FYERS_SECRET_ID
       - FYERS_REDIRECT_URL (for auth flow)
    
    Args:
        app_id: Optional Fyers App ID (overrides env variable)
        access_token: Optional access token (overrides env variable)
        secret_id: Optional secret ID (overrides env variable)
    
    Returns:
        FyersClient instance
        
    Raises:
        ValueError: If required credentials are missing
    """
    # Use provided values or fall back to environment variables
    app_id = app_id or os.getenv("FYERS_APP_ID")
    access_token = access_token or os.getenv("FYERS_ACCESS_TOKEN")
    secret_id = secret_id or os.getenv("FYERS_SECRET_ID")
    
    if not app_id:
        raise ValueError("Missing FYERS_APP_ID in environment variables or parameters")
    
    # Prefer access token if available (simpler flow)
    if access_token:
        logger.info("Using Bearer Token authentication")
        return FyersClient(app_id=app_id, access_token=access_token)
    
    # Fall back to OAuth2 if secret ID available
    elif secret_id:
        logger.info("Using OAuth2 authentication (token exchange required)")
        return FyersClient(app_id=app_id, secret_id=secret_id)
    
    else:
        raise ValueError(
            "Missing Fyers credentials. Provide either:\n"
            "1. FYERS_ACCESS_TOKEN (Bearer token authentication)\n"
            "2. FYERS_SECRET_ID (OAuth2 authentication)\n"
            "In environment variables or parameters"
        )
