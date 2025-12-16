"""
Linear Hash Indexing for Stock Search
Provides O(1) average case lookup for stock ticker searches
"""

from typing import List, Dict, Set
import hashlib


class LinearHashIndex:
    """
    Linear hash index for fast stock ticker and name lookups.
    Supports dynamic growth and collision resolution.
    """
    
    def __init__(self, initial_buckets: int = 16):
        """Initialize the hash index with dynamic growth capacity"""
        self.buckets: List[List[Dict]] = [[] for _ in range(initial_buckets)]
        self.bucket_count = initial_buckets
        self.size = 0
        self.load_factor_threshold = 0.75
        
        # Index for prefix/substring searches
        self.prefix_index: Dict[str, Set[str]] = {}
    
    def _hash(self, key: str) -> int:
        """Compute hash value for key using linear hashing"""
        hash_value = int(hashlib.md5(key.encode()).hexdigest(), 16)
        return hash_value % self.bucket_count
    
    def _expand(self):
        """Expand hash table when load factor exceeds threshold"""
        old_buckets = self.buckets
        self.bucket_count *= 2
        self.buckets = [[] for _ in range(self.bucket_count)]
        self.size = 0
        
        # Re-hash all entries
        for bucket in old_buckets:
            for item in bucket:
                self._insert_into_bucket(item)
    
    def _insert_into_bucket(self, item: Dict):
        """Insert item into appropriate bucket"""
        key = item.get('ticker', '').upper()
        bucket_index = self._hash(key)
        self.buckets[bucket_index].append(item)
        self.size += 1
    
    def add(self, ticker: str, name: str, sector: str = "", **kwargs):
        """Add stock to index"""
        ticker = ticker.upper()
        item = {
            'ticker': ticker,
            'name': name,
            'sector': sector,
            **kwargs
        }
        
        self._insert_into_bucket(item)
        
        # Build prefix index for substring search
        for i in range(1, len(ticker) + 1):
            prefix = ticker[:i]
            if prefix not in self.prefix_index:
                self.prefix_index[prefix] = set()
            self.prefix_index[prefix].add(ticker)
        
        # Check load factor and expand if needed
        if self.size / self.bucket_count > self.load_factor_threshold:
            self._expand()
    
    def search_exact(self, ticker: str) -> Dict:
        """O(1) exact lookup for ticker"""
        ticker = ticker.upper()
        bucket_index = self._hash(ticker)
        
        for item in self.buckets[bucket_index]:
            if item['ticker'] == ticker:
                return item
        return None
    
    def search_prefix(self, query: str, limit: int = 10) -> List[Dict]:
        """Fast prefix search using index"""
        query = query.upper()
        
        # Use prefix index for fast results
        if query in self.prefix_index:
            matching_tickers = list(self.prefix_index[query])[:limit]
            results = []
            
            for ticker in matching_tickers:
                bucket_index = self._hash(ticker)
                for item in self.buckets[bucket_index]:
                    if item['ticker'] == ticker:
                        results.append(item)
                        break
            
            return results
        
        return []
    
    def search_substring(self, query: str, limit: int = 10) -> List[Dict]:
        """Search by substring across ticker and name"""
        query = query.upper()
        results = []
        seen = set()
        
        # First try prefix search (faster)
        prefix_results = self.search_prefix(query, limit)
        for item in prefix_results:
            if item['ticker'] not in seen:
                results.append(item)
                seen.add(item['ticker'])
        
        # If we need more results, search in names
        if len(results) < limit:
            for bucket in self.buckets:
                for item in bucket:
                    if item['ticker'] not in seen:
                        if query in item['ticker'] or query in item['name'].upper():
                            results.append(item)
                            seen.add(item['ticker'])
                            if len(results) >= limit:
                                return results
        
        return results[:limit]
    
    def get_all(self) -> List[Dict]:
        """Get all items in index"""
        all_items = []
        for bucket in self.buckets:
            all_items.extend(bucket)
        return all_items
    
    def stats(self) -> Dict:
        """Get index statistics"""
        return {
            'total_items': self.size,
            'bucket_count': self.bucket_count,
            'load_factor': self.size / self.bucket_count,
            'avg_items_per_bucket': self.size / self.bucket_count if self.bucket_count > 0 else 0
        }


class StockSearchIndexManager:
    """
    Manages the global stock search index with caching and updates
    """
    
    _instance = None
    _index = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._index = LinearHashIndex()
        return cls._instance
    
    def initialize_with_stocks(self, stocks: List[Dict]):
        """Initialize index with stock data"""
        for stock in stocks:
            self._index.add(
                ticker=stock.get('ticker'),
                name=stock.get('name', ''),
                sector=stock.get('sector', ''),
                price=stock.get('price', 0)
            )
    
    def search(self, query: str, limit: int = 10) -> List[Dict]:
        """Search stocks by ticker or name"""
        if not query:
            return []
        
        # For single character, use prefix
        if len(query) <= 2:
            return self._index.search_prefix(query, limit)
        
        # For longer queries, use substring search
        return self._index.search_substring(query, limit)
    
    def get_exact(self, ticker: str) -> Dict:
        """Get exact stock by ticker"""
        return self._index.search_exact(ticker)
    
    def add_stock(self, ticker: str, name: str, **kwargs):
        """Add stock to index"""
        self._index.add(ticker, name, **kwargs)
    
    def stats(self) -> Dict:
        """Get index statistics"""
        return self._index.stats()


# Global instance
search_index_manager = StockSearchIndexManager()
