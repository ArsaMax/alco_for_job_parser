BOT_NAME = "tekaalko"

SPIDER_MODULES = ["tekaalko.spiders"]
NEWSPIDER_MODULE = "tekaalko.spiders"

ADDONS = {}


ROBOTSTXT_OBEY = True

CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1

FEEDS = {
    "result.json": {
        "format": "json",
        "overwrite": True,  # Перезапись файла при каждом запуске
    },
}

FEED_EXPORT_ENCODING = "utf-8"

ITEM_PIPELINES = {
    'tekaalko.pipelines.TekaalkoPipeline': 300,
}
