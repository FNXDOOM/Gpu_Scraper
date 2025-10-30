import json
import scrapy
from urllib.parse import urljoin
import re

class AmazonSearchProductSpider(scrapy.Spider):
    name = "amazon_search_product"
    
    def extract_memory_size(self, response):
        """Extract GPU memory size from product page"""
        #  memory size in the product title
        title = response.css("#productTitle::text").get("").strip()
        memory_patterns = [
            r'(\d+)\s*GB', 
            r'(\d+)\s*G\b',
            r'(\d+)\s*GIG\b'
        ]
        
        for pattern in memory_patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                return f"{match.group(1)}GB"
        
        # find in feature bullets
        bullets = ' '.join([bullet.strip() for bullet in response.css("#feature-bullets li ::text").getall() if bullet.strip()])
        for pattern in memory_patterns:
            match = re.search(pattern, bullets, re.IGNORECASE)
            if match:
                return f"{match.group(1)}GB"
        
        return ""
    
    def extract_gpu_model(self, response):
        """Extract GPU model from product page"""
        title = response.css("#productTitle::text").get("").strip()
        
        # Common GPU model patterns
        nvidia_patterns = [
            r'(GTX\s*\d+\s*(?:Ti|SUPER|XT)?)',
            r'(RTX\s*\d+\s*(?:Ti|SUPER|XT)?)',
            r'(RTX\s*\d+\s*(?:Ti|SUPER|XT)?\s*[A-Za-z]*)',
            r'(GeForce\s*(?:GTX|RTX)\s*\d+\s*(?:Ti|SUPER|XT)?)',
        ]
        
        amd_patterns = [
            r'(RX\s*\d+\s*(?:XT|XTX)?)',
            r'(Radeon\s*(?:RX)?\s*\d+\s*(?:XT|XTX)?)',
            r'(AMD\s*(?:Radeon)?\s*(?:RX)?\s*\d+\s*(?:XT|XTX)?)',
        ]
        
        # Try NVIDIA patterns
        for pattern in nvidia_patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # Try AMD patterns
        for pattern in amd_patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return ""

    def start_requests(self):
        # Keywords 
        keyword_list = ['graphics card', 'gpu', 'nvidia rtx', 'amd radeon', 'gaming graphics card']
        
        for keyword in keyword_list:
            # Amazon India URL
            amazon_search_url = f'https://www.amazon.in/s?k={keyword}&page=1'
            
            yield scrapy.Request(
                url=amazon_search_url, 
                callback=self.discover_product_urls, 
                meta={
                    'keyword': keyword, 
                    'page': 1,
                }
            )

    def discover_product_urls(self, response):
        page = response.meta['page']
        keyword = response.meta['keyword'] 

        # --- Discover Product URLs ---
        # XPath to find all links that lead to product detail pages
        product_links = response.xpath('//a[contains(@href, "/dp/") or contains(@href, "/gp/product/")]/@href').getall()
        
        # Filter and normalize URLs for amazon.in
        for relative_url in product_links:
            # Clean the URL to get the product's base link
            product_url = urljoin('https://www.amazon.in/', relative_url).split("?")[0]
            
            # Request the product detail page
            yield scrapy.Request(
                url=product_url, 
                callback=self.parse_product_data, 
                meta={
                    'keyword': keyword, 
                    'page': page,
                }
            )
            
        # --- Handle Pagination ---
        if page == 1:
            # Finds all visible page numbers in the pagination footer
            available_pages = response.xpath(
                '//*[contains(@class, "s-pagination-item")][not(has-class("s-pagination-separator"))]/text()'
            ).getall()

            # Filters non-numeric entries and finds the highest page number
            numeric_pages = [int(p) for p in available_pages if p.isdigit()]
            last_page = max(numeric_pages) if numeric_pages else 1 
            
            # Limit to first 5 pages 
            last_page = min(last_page, 5)
            
            # Loop through subsequent pages
            for page_num in range(2, int(last_page) + 1):
                amazon_search_url = f'https://www.amazon.in/s?k={keyword}&page={page_num}'
                
                yield scrapy.Request(
                    url=amazon_search_url, 
                    callback=self.discover_product_urls,
                    meta={
                        'keyword': keyword, 
                        'page': page_num,
                    }
                )

    def parse_product_data(self, response):
        # 1. Feature Bullets (GPU Specifications)
        feature_bullets = [bullet.strip() for bullet in response.css("#feature-bullets li ::text").getall() if bullet.strip()]
        
        # 2. Price - Indian pricing format
        price = response.css('.a-price .a-offscreen::text').get() 
        if not price:
            # Fallback to other price selectors
            price = response.css('#priceblock_ourprice::text').get() or \
                    response.css('#corePrice_feature_div span.a-offscreen::text').get() or \
                    response.css('.a-price-whole::text').get() or ""
        
        # 3. Extract Technical Details Table
        tech_details = {}
        
        #  technical details table
        tech_detail_rows = response.css('#productDetails_techSpec_section_1 tr')
        if tech_detail_rows:
            for row in tech_detail_rows:
                key = row.css('th::text').get('').strip()
                value = row.css('td::text').get('').strip()
                if key and value:
                    tech_details[key] = value
        
        #  product information section
        info_rows = response.css('#productDetails_detailBullets_sections1 tr')
        if info_rows:
            for row in info_rows:
                key = row.css('th::text').get('').strip()
                value = row.css('td::text').get('').strip()
                if key and value:
                    tech_details[key] = value
        
        # 4. Extract specifications as a formatted string
        specs_str = "; ".join([f"{k}: {v}" for k, v in tech_details.items()])
        
        # 5. Format feature bullets as a single string
        bullets_str = "; ".join(feature_bullets)
        
        # 6. Final Data Dictionary
        product_data = {
            "product_name": response.css("#productTitle::text").get("").strip(),
            "price": price.strip() if price else "",
            "user_rating": response.css("i[data-hook=average-star-rating] ::text").get("").strip(),
            "rating_count": response.css("div[data-hook=total-review-count] ::text").get("").strip(),
            "memory_size": self.extract_memory_size(response),
            "gpu_model": self.extract_gpu_model(response),
            "specifications": specs_str,
            "feature_bullets": bullets_str,
            "product_url": response.url,
            "keyword": response.meta.get('keyword', ''),
        }
    
        yield product_data

