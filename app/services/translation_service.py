from app import cache
import re

class TranslationService:
    """Service untuk menerjemahkan teks ke bahasa Indonesia"""
    
    # Kamus terjemahan crypto terms
    CRYPTO_DICT = {
        'bitcoin': 'Bitcoin',
        'ethereum': 'Ethereum',
        'cryptocurrency': 'mata uang kripto',
        'blockchain': 'blockchain',
        'mining': 'penambangan',
        'wallet': 'dompet',
        'exchange': 'bursa',
        'trading': 'perdagangan',
        'bull market': 'pasar bullish',
        'bear market': 'pasar bearish',
        'all-time high': 'rekor tertinggi',
        'all-time low': 'rekor terendah',
        'market cap': 'kapitalisasi pasar',
        'volume': 'volume',
        'price': 'harga',
        'surge': 'melonjak',
        'plunge': 'anjlok',
        'rally': 'rally',
        'crash': 'jatuh',
        'pump': 'naik drastis',
        'dump': 'turun drastis',
        'whale': 'whale',
        'hodl': 'hodl',
        'fomo': 'FOMO',
        'fud': 'FUD',
        'defi': 'DeFi',
        'nft': 'NFT',
        'altcoin': 'altcoin',
        'stablecoin': 'stablecoin',
        'token': 'token',
        'coin': 'koin',
        'airdrop': 'airdrop',
        'staking': 'staking',
        'yield': 'imbal hasil',
        'liquidity': 'likuiditas',
        'smart contract': 'kontrak pintar',
        'decentralized': 'terdesentralisasi',
        'centralized': 'tersentralisasi',
        'regulation': 'regulasi',
        'ban': 'larangan',
        'adoption': 'adopsi',
        'institutional': 'institusional',
        'investor': 'investor',
        'investment': 'investasi',
        'profit': 'keuntungan',
        'loss': 'kerugian',
        'bullish': 'bullish',
        'bearish': 'bearish',
        'analysis': 'analisis',
        'prediction': 'prediksi',
        'forecast': 'ramalan',
        'breakout': 'breakout',
        'resistance': 'resistensi',
        'support': 'support',
        'trend': 'tren',
        'update': 'pembaruan',
        'launch': 'peluncuran',
        'partnership': 'kemitraan',
        'announcement': 'pengumuman',
        'upgrade': 'peningkatan',
        'network': 'jaringan',
        'transaction': 'transaksi',
        'fee': 'biaya',
        'gas': 'gas',
        'layer': 'layer',
        'mainnet': 'mainnet',
        'testnet': 'testnet',
        'halving': 'halving',
        'supply': 'pasokan',
        'demand': 'permintaan',
        'market': 'pasar',
        'crypto': 'kripto',
        'digital asset': 'aset digital',
        'virtual currency': 'mata uang virtual',
    }
    
    # Kamus terjemahan umum (Inggris -> Indonesia)
    COMMON_DICT = {
        'says': 'mengatakan',
        'said': 'mengatakan',
        'according to': 'menurut',
        'report': 'laporan',
        'reports': 'melaporkan',
        'announced': 'mengumumkan',
        'announces': 'mengumumkan',
        'breaking': 'terkini',
        'news': 'berita',
        'today': 'hari ini',
        'yesterday': 'kemarin',
        'tomorrow': 'besok',
        'now': 'sekarang',
        'new': 'baru',
        'latest': 'terbaru',
        'top': 'teratas',
        'best': 'terbaik',
        'worst': 'terburuk',
        'first': 'pertama',
        'last': 'terakhir',
        'major': 'besar',
        'minor': 'kecil',
        'high': 'tinggi',
        'low': 'rendah',
        'up': 'naik',
        'down': 'turun',
        'rise': 'naik',
        'fall': 'turun',
        'increase': 'meningkat',
        'decrease': 'menurun',
        'growth': 'pertumbuhan',
        'decline': 'penurunan',
        'hits': 'mencapai',
        'reaches': 'mencapai',
        'drops': 'turun',
        'jumps': 'melonjak',
        'soars': 'meroket',
        'plummets': 'anjlok',
        'could': 'bisa',
        'will': 'akan',
        'may': 'mungkin',
        'might': 'mungkin',
        'should': 'seharusnya',
        'must': 'harus',
        'why': 'mengapa',
        'how': 'bagaimana',
        'what': 'apa',
        'when': 'kapan',
        'where': 'dimana',
        'who': 'siapa',
        'amid': 'di tengah',
        'despite': 'meskipun',
        'after': 'setelah',
        'before': 'sebelum',
        'during': 'selama',
        'while': 'sementara',
        'as': 'sebagai',
        'for': 'untuk',
        'with': 'dengan',
        'without': 'tanpa',
        'about': 'tentang',
        'over': 'lebih dari',
        'under': 'di bawah',
        'between': 'antara',
        'million': 'juta',
        'billion': 'miliar',
        'trillion': 'triliun',
        'percent': 'persen',
        'week': 'minggu',
        'month': 'bulan',
        'year': 'tahun',
        'day': 'hari',
        'hour': 'jam',
        'minute': 'menit',
    }
    
    @staticmethod
    @cache.memoize(timeout=3600)
    def translate_to_indonesian(text):
        """Terjemahkan teks ke bahasa Indonesia"""
        if not text:
            return text
        
        result = text
        
        # Terjemahkan crypto terms
        for en, id in TranslationService.CRYPTO_DICT.items():
            pattern = re.compile(re.escape(en), re.IGNORECASE)
            result = pattern.sub(id, result)
        
        # Terjemahkan kata umum
        for en, id in TranslationService.COMMON_DICT.items():
            pattern = re.compile(r'\b' + re.escape(en) + r'\b', re.IGNORECASE)
            result = pattern.sub(id, result)
        
        return result
    
    @staticmethod
    def translate_with_api(text, target='id'):
        """Terjemahkan menggunakan API (fallback)"""
        try:
            from googletrans import Translator
            translator = Translator()
            result = translator.translate(text, dest=target)
            return result.text
        except Exception as e:
            print(f"Translation API error: {e}")
            return TranslationService.translate_to_indonesian(text)
