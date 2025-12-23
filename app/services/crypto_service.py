import requests
from flask import current_app
from datetime import datetime
import json

class CryptoService:
    """Service untuk mengambil data cryptocurrency"""
    
    COINGECKO_BASE = 'https://api.coingecko.com/api/v3'
    CACHE = {}
    CACHE_TIMEOUT = 60  # seconds
    
    @staticmethod
    def _get_cached(key):
        """Get from cache if valid"""
        if key in CryptoService.CACHE:
            data, timestamp = CryptoService.CACHE[key]
            if (datetime.now() - timestamp).seconds < CryptoService.CACHE_TIMEOUT:
                return data
        return None
    
    @staticmethod
    def _set_cache(key, data):
        """Set cache"""
        CryptoService.CACHE[key] = (data, datetime.now())
    
    @staticmethod
    def get_top_coins(limit=10, currency='idr'):
        """Ambil top cryptocurrency berdasarkan market cap"""
        cache_key = f'top_coins_{limit}_{currency}'
        cached = CryptoService._get_cached(cache_key)
        if cached:
            return cached
        
        try:
            url = f"{CryptoService.COINGECKO_BASE}/coins/markets"
            params = {
                'vs_currency': currency,
                'order': 'market_cap_desc',
                'per_page': limit,
                'page': 1,
                'sparkline': True,
                'price_change_percentage': '1h,24h,7d'
            }
            
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            coins = response.json()
            CryptoService._set_cache(cache_key, coins)
            
            # Log success
            try:
                from app.models.settings import APIConfig
                from app import db
                api_config = APIConfig.get_config('coingecko')
                if api_config:
                    api_config.log_success()
            except:
                pass
            
            return coins
        except Exception as e:
            print(f"CoinGecko API Error: {e}")
            # Return cached even if expired
            if cache_key in CryptoService.CACHE:
                return CryptoService.CACHE[cache_key][0]
            return []
    
    @staticmethod
    def get_coin_detail(coin_id):
        """Ambil detail cryptocurrency"""
        cache_key = f'coin_{coin_id}'
        cached = CryptoService._get_cached(cache_key)
        if cached:
            return cached
        
        try:
            url = f"{CryptoService.COINGECKO_BASE}/coins/{coin_id}"
            params = {
                'localization': 'false',
                'tickers': False,
                'market_data': True,
                'community_data': True,
                'developer_data': False,
                'sparkline': True
            }
            
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            CryptoService._set_cache(cache_key, data)
            return data
        except Exception as e:
            print(f"Coin detail error: {e}")
            return None
    
    @staticmethod
    def get_global_stats():
        """Ambil statistik global market"""
        cache_key = 'global_stats'
        cached = CryptoService._get_cached(cache_key)
        if cached:
            return cached
        
        try:
            url = f"{CryptoService.COINGECKO_BASE}/global"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json().get('data', {})
            CryptoService._set_cache(cache_key, data)
            return data
        except Exception as e:
            print(f"Global stats error: {e}")
            return {}
    
    @staticmethod
    def get_trending_coins():
        """Ambil trending cryptocurrency"""
        cache_key = 'trending'
        cached = CryptoService._get_cached(cache_key)
        if cached:
            return cached
        
        try:
            url = f"{CryptoService.COINGECKO_BASE}/search/trending"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            coins = data.get('coins', [])
            CryptoService._set_cache(cache_key, coins)
            return coins
        except Exception as e:
            print(f"Trending error: {e}")
            return []
    
    @staticmethod
    def get_coin_chart(coin_id, days=7, currency='idr'):
        """Ambil data chart cryptocurrency"""
        cache_key = f'chart_{coin_id}_{days}_{currency}'
        cached = CryptoService._get_cached(cache_key)
        if cached:
            return cached
        
        try:
            url = f"{CryptoService.COINGECKO_BASE}/coins/{coin_id}/market_chart"
            params = {
                'vs_currency': currency,
                'days': days
            }
            
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            CryptoService._set_cache(cache_key, data)
            return data
        except Exception as e:
            print(f"Chart error: {e}")
            return {'prices': [], 'market_caps': [], 'total_volumes': []}
    
    @staticmethod
    def search_coins(query):
        """Cari cryptocurrency"""
        try:
            url = f"{CryptoService.COINGECKO_BASE}/search"
            params = {'query': query}
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get('coins', [])[:10]
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    @staticmethod
    def get_fear_greed_index():
        """Ambil Fear & Greed Index"""
        cache_key = 'fear_greed'
        cached = CryptoService._get_cached(cache_key)
        if cached:
            return cached
        
        try:
            url = "https://api.alternative.me/fng/?limit=1"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            if data.get('data'):
                result = data['data'][0]
                CryptoService._set_cache(cache_key, result)
                return result
            return None
        except Exception as e:
            print(f"Fear greed error: {e}")
            return None
