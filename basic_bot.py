import logging
import argparse
import sys
import requests
import hmac
import hashlib
import time
import json
from binance import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

# Enhanced logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log', mode='a', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('TradingBot')

class BasicBotREST:
    """Alternative implementation using raw REST API calls"""
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = "https://testnet.binancefuture.com"
        self.logger = logging.getLogger('TradingBotREST')
        
    def _generate_signature(self, params: dict) -> str:
        """Generate HMAC SHA256 signature"""
        query_string = '&'.join([f"{key}={value}" for key, value in params.items()])
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
    
    def _api_request(self, method: str, endpoint: str, params: dict = None, signed: bool = False) -> dict:
        """Make REST API request"""
        url = f"{self.base_url}{endpoint}"
        headers = {'X-MBX-APIKEY': self.api_key}
        
        if params is None:
            params = {}
            
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params['signature'] = self._generate_signature(params)
        
        try:
            self.logger.info(f"🔵 REST API REQUEST: {method} {url}")
            self.logger.info(f"   Parameters: {params}")
            
            if method.upper() == 'GET':
                response = requests.get(url, params=params, headers=headers, timeout=10)
            elif method.upper() == 'POST':
                response = requests.post(url, params=params, headers=headers, timeout=10)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, params=params, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            self.logger.info(f"🟢 REST API RESPONSE: {response.status_code}")
            self.logger.info(f"   Body: {response.text}")
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"🔴 REST API ERROR: {e}")
            raise
    
    def place_market_order_rest(self, symbol: str, side: str, quantity: float) -> dict:
        """Place market order using REST API"""
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'MARKET',
            'quantity': quantity
        }
        
        return self._api_request('POST', '/fapi/v1/order', params, signed=True)
    
    def get_account_balance_rest(self) -> dict:
        """Get account balance using REST API"""
        return self._api_request('GET', '/fapi/v2/account', signed=True)

class BasicBot:
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        try:
            if testnet:
                self.client = Client(api_key, api_secret, testnet=True)
                self.client.FUTURES_URL = 'https://testnet.binancefuture.com'
            else:
                self.client = Client(api_key, api_secret)
            
            # REST support only (no WebSocket for now)
            self.rest_client = BasicBotREST(api_key, api_secret, testnet)
            
            logger.info("✅ Trading bot initialized successfully with REST API support")
        except Exception as e:
            logger.error(f"❌ Failed to initialize trading bot: {e}")
            raise
    
    def validate_symbol(self, symbol: str) -> bool:
        """Validate if trading symbol exists"""
        try:
            exchange_info = self.client.futures_exchange_info()
            valid_symbols = [s['symbol'] for s in exchange_info['symbols']]
            return symbol.upper() in valid_symbols
        except Exception as e:
            logger.error(f"Error validating symbol {symbol}: {e}")
            return False
    
    def place_market_order(self, symbol: str, side: str, quantity: float):
        """Place market order using Python-Binance SDK"""
        try:
            logger.info(f"📈 Placing MARKET order: {symbol} {side} {quantity}")
            
            if not self.validate_symbol(symbol):
                raise ValueError(f"Invalid symbol: {symbol}")
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type=Client.FUTURE_ORDER_TYPE_MARKET,
                quantity=quantity
            )
            
            logger.info(f"✅ Market order placed successfully: {order}")
            return order
            
        except BinanceAPIException as e:
            logger.error(f"🔴 Binance API error: {e}")
            raise
        except Exception as e:
            logger.error(f"🔴 Unexpected error: {e}")
            raise
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float):
        """Place limit order using Python-Binance SDK"""
        try:
            logger.info(f"📈 Placing LIMIT order: {symbol} {side} {quantity} @ {price}")
            
            if not self.validate_symbol(symbol):
                raise ValueError(f"Invalid symbol: {symbol}")
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type=Client.FUTURE_ORDER_TYPE_LIMIT,
                quantity=quantity,
                price=price,
                timeInForce=Client.TIME_IN_FORCE_GTC
            )
            
            logger.info(f"✅ Limit order placed successfully: {order}")
            return order
            
        except BinanceAPIException as e:
            logger.error(f"🔴 Binance API error: {e}")
            raise
        except Exception as e:
            logger.error(f"🔴 Unexpected error: {e}")
            raise
    
    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float):
        """Place stop-limit order (Bonus feature)"""
        try:
            logger.info(f"📈 Placing STOP-LIMIT order: {symbol} {side} {quantity} @ {price} (stop: {stop_price})")
            
            if not self.validate_symbol(symbol):
                raise ValueError(f"Invalid symbol: {symbol}")
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type=Client.FUTURE_ORDER_TYPE_STOP,
                quantity=quantity,
                price=price,
                stopPrice=stop_price,
                timeInForce=Client.TIME_IN_FORCE_GTC
            )
            
            logger.info(f"✅ Stop-limit order placed successfully: {order}")
            return order
            
        except BinanceAPIException as e:
            logger.error(f"🔴 Binance API error: {e}")
            raise
        except Exception as e:
            logger.error(f"🔴 Unexpected error: {e}")
            raise
    
    def place_order_with_rest(self, symbol: str, side: str, quantity: float, order_type: str = 'MARKET'):
        """Place order using REST API alternative"""
        logger.info(f"🔄 Using REST API for {order_type} order: {symbol} {side} {quantity}")
        
        if order_type == 'MARKET':
            result = self.rest_client.place_market_order_rest(symbol, side, quantity)
            return result
        else:
            raise ValueError(f"REST API not implemented for {order_type} orders")
    
    def get_account_balance(self):
        """Get account balance"""
        try:
            account = self.client.futures_account()
            logger.info("✅ Account balance retrieved successfully")
            return account
        except Exception as e:
            logger.error(f"Error getting account balance: {e}")
            raise

def main():
    parser = argparse.ArgumentParser(description='Binance Futures Trading Bot - Complete Implementation')
    
    # Required arguments
    parser.add_argument('--api-key', required=True, help='Binance API Key')
    parser.add_argument('--api-secret', required=True, help='Binance API Secret')
    parser.add_argument('--symbol', required=True, help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('--side', required=True, choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('--quantity', required=True, type=float, help='Order quantity')
    
    # Order type arguments
    parser.add_argument('--order-type', required=True, 
                       choices=['MARKET', 'LIMIT', 'STOP_LIMIT'], 
                       help='Order type')
    parser.add_argument('--price', type=float, help='Limit price (required for LIMIT and STOP_LIMIT orders)')
    parser.add_argument('--stop-price', type=float, help='Stop price (required for STOP_LIMIT orders)')
    
    # New features
    parser.add_argument('--api-method', choices=['sdk', 'rest'], default='sdk', 
                       help='API method to use: sdk (python-binance) or rest (raw API)')
    parser.add_argument('--check-balance', action='store_true', 
                       help='Check account balance before trading')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = BasicBot(args.api_key, args.api_secret, testnet=True)
        
        # Check account balance if requested
        if args.check_balance:
            print("\n💰 Checking account balance...")
            balance = bot.get_account_balance()
            print("Account Balances:")
            for asset in balance['assets']:
                if float(asset['walletBalance']) > 0:
                    print(f"  {asset['asset']}: {asset['walletBalance']}")
        
        # Validate order parameters
        if args.order_type in ['LIMIT', 'STOP_LIMIT'] and args.price is None:
            parser.error(f"--price is required for {args.order_type} orders")
        
        if args.order_type == 'STOP_LIMIT' and args.stop_price is None:
            parser.error("--stop-price is required for STOP_LIMIT orders")
        
        # Place order based on API method and type
        if args.api_method == 'rest':
            logger.info("🔄 Using REST API method")
            if args.order_type == 'MARKET':
                result = bot.place_order_with_rest(args.symbol, args.side, args.quantity, 'MARKET')
            else:
                print("❌ REST API only supports MARKET orders in this implementation")
                return
        else:
            # Use SDK method
            if args.order_type == 'MARKET':
                result = bot.place_market_order(args.symbol, args.side, args.quantity)
            elif args.order_type == 'LIMIT':
                result = bot.place_limit_order(args.symbol, args.side, args.quantity, args.price)
            elif args.order_type == 'STOP_LIMIT':
                result = bot.place_stop_limit_order(args.symbol, args.side, args.quantity, args.price, args.stop_price)
        
        # Display order result
        print("\n" + "="*60)
        print("🎯 ORDER EXECUTION RESULT")
        print("="*60)
        print(f"Symbol: {result['symbol']}")
        print(f"Order ID: {result['orderId']}")
        print(f"Side: {result['side']}")
        print(f"Type: {result['type']}")
        print(f"Quantity: {result['origQty']}")
        
        if 'price' in result and result['price'] != '0.00':
            print(f"Price: {result['price']}")
        if 'stopPrice' in result and result['stopPrice'] != '0.00':
            print(f"Stop Price: {result['stopPrice']}")
        
        print(f"Status: {result['status']}")
        print(f"Time: {result['updateTime']}")
        print("="*60)
        
    except Exception as e:
        logger.error(f"🔴 Application error: {e}")
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()