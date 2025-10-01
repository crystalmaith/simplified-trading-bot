import os
import logging
from datetime import datetime
from typing import Dict, Optional, Union
from binance import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BasicBot:
    """A basic trading bot for Binance Futures Testnet."""
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        """Initialize the trading bot.
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
            testnet: Whether to use testnet (default: True)
        """
        self.testnet = testnet
        self.base_url = 'https://testnet.binancefuture.com' if testnet else 'https://fapi.binance.com'
        
        # Initialize the client
        self.client = Client(
            api_key=api_key,
            api_secret=api_secret,
            testnet=testnet,
            tld='com',
            requests_params={'timeout': 10}
        )
        
        # Set the base URL for testnet
        if testnet:
            self.client.FUTURES_URL = 'https://testnet.binancefuture.com/fapi'
        
        logger.info(f"Trading bot initialized in {'TESTNET' if testnet else 'LIVE'} mode")
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str = 'MARKET',
        quantity: float = None,
        price: float = None,
        time_in_force: str = 'GTC',
        **kwargs
    ) -> Dict:
        """Place an order on Binance Futures.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            order_type: 'MARKET', 'LIMIT', 'STOP', etc.
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
            time_in_force: 'GTC', 'IOC', 'FOK', 'GTX'
            **kwargs: Additional order parameters
            
        Returns:
            dict: Order response from Binance
        """
        try:
            # Validate inputs
            side = side.upper()
            order_type = order_type.upper()
            
            if side not in ['BUY', 'SELL']:
                raise ValueError("Side must be either 'BUY' or 'SELL'")
                
            if order_type == 'LIMIT' and price is None:
                raise ValueError("Price is required for LIMIT orders")
                
            if quantity is None or quantity <= 0:
                raise ValueError("Quantity must be a positive number")
            
            # Prepare order parameters
            params = {
                'symbol': symbol.upper(),
                'side': side,
                'type': order_type,
                'quantity': quantity,
                'timestamp': int(datetime.now().timestamp() * 1000)
            }
            
            # Add optional parameters
            if order_type == 'LIMIT':
                params['timeInForce'] = time_in_force
                params['price'] = price
            
            # Add any additional parameters
            params.update(kwargs)
            
            # Place the order
            logger.info(f"Placing order: {params}")
            
            # Use futures_create_order for futures trading
            response = self.client.futures_create_order(**params)
            
            logger.info(f"Order placed successfully: {response}")
            return response
            
        except BinanceAPIException as e:
            logger.error(f"Binance API error: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Error placing order: {str(e)}")
            raise
    
    def get_account_balance(self, asset: str = 'USDT') -> Dict:
        """Get account balance for a specific asset."""
        try:
            account = self.client.futures_account_balance()
            for balance in account:
                if balance['asset'] == asset:
                    return {
                        'asset': asset,
                        'balance': float(balance['balance']),
                        'available': float(balance['availableBalance']),
                        'unrealized_pnl': float(balance.get('crossUnPnl', 0))
                    }
            raise ValueError(f"Asset {asset} not found in account")
        except Exception as e:
            logger.error(f"Error getting account balance: {str(e)}")
            raise
    
    def get_order_status(self, symbol: str, order_id: str) -> Dict:
        """Get the status of an order."""
        try:
            return self.client.futures_get_order(
                symbol=symbol.upper(),
                orderId=order_id
            )
        except Exception as e:
            logger.error(f"Error getting order status: {str(e)}")
            raise
    
    def cancel_order(self, symbol: str, order_id: str) -> Dict:
        """Cancel an open order."""
        try:
            return self.client.futures_cancel_order(
                symbol=symbol.upper(),
                orderId=order_id
            )
        except Exception as e:
            logger.error(f"Error canceling order: {str(e)}")
            raise

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
        time_in_force: str = 'GTC'
    ) -> Dict:
        """Place a stop-limit order."""
        try:
            params = {
                'symbol': symbol.upper(),
                'side': side.upper(),
                'type': 'STOP',
                'quantity': quantity,
                'price': price,
                'stopPrice': stop_price,
                'timeInForce': time_in_force,
                'timestamp': int(datetime.now().timestamp() * 1000)
            }
            
            logger.info(f"Placing stop-limit order: {params}")
            response = self.client.futures_create_order(**params)
            logger.info(f"Stop-limit order placed: {response}")
            return response
            
        except Exception as e:
            logger.error(f"Error placing stop-limit order: {str(e)}")
            raise
