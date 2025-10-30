
BOT_NAME = "gpu_scraper"

SPIDER_MODULES = ["gpu_scraper.spiders"]
NEWSPIDER_MODULE = "gpu_scraper.spiders"

# Obey robots.txt rules 
ROBOTSTXT_OBEY = False

# CRITICAL FOR Amazon: Use a realistic User-Agent
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

# Concurrency and throttling settings (Conservative for Amazon India)
CONCURRENT_REQUESTS = 2
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 3  # 3 seconds between requests

# Optional: retries and timeout
RETRY_TIMES = 5
DOWNLOAD_TIMEOUT = 30

DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-IN,en-US;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'DNT': '1',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

# CSV OUTPUT - Amazon India
FEED_EXPORT_ENCODING = "utf-8"
FEEDS = {
    r'C:\Users\gudiy\Desktop\WebScraper\output\amazon_india_gpu_prices.csv': {
        'format': 'csv',
        'overwrite': True,
        'fields': [
            'product_name',
            'price',
            'gpu_model',
            'memory_size',
            'user_rating',
            'rating_count',
            'specifications',
            'feature_bullets',
            'product_url',
            'keyword'
        ]
    },
}

# Logging
LOG_LEVEL = 'INFO'

# AutoThrottle 
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 3
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0