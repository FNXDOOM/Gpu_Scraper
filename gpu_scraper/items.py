import scrapy

class GpuItem(scrapy.Item):
    name = scrapy.Field()
    price = scrapy.Field()
    url = scrapy.Field()
    website = scrapy.Field()
