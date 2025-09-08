import scrapy


class TekaalkoItem(scrapy.Item):
    timestamp = scrapy.Field()
    RPC = scrapy.Field()
    url = scrapy.Field()
    title = scrapy.Field()
    original = scrapy.Field()
    marketing_tags = scrapy.Field()
    brand = scrapy.Field()
