from datetime import datetime
import json
import scrapy

from tekaalko.items import TekaalkoItem
from ..utils import fetch_all_cities, select_city


class ProductSpider(scrapy.Spider):
    name = "product"
    allowed_domains = ["alkoteka.com"]
    start_page = 1
    per_page = 20
    root_category_slug = "krepkiy-alkogol"

    def __init__(self, city_uuid=None, *args, **kwargs):
        super(ProductSpider, self).__init__(*args, **kwargs)
        if not city_uuid:
            cities = fetch_all_cities()
            city_uuid = select_city(cities)
        self.city_uuid = city_uuid
        self.url_template = (
            "https://alkoteka.com/web-api/v1/product?"
            f"city_uuid={self.city_uuid}&page={{}}&per_page={self.per_page}&"
            f"root_category_slug={self.root_category_slug}"
        )
        self.start_urls = [self.url_template.format(self.start_page)]

    def parse(self, response):
        try:
            data = json.loads(response.text)
        except json.JSONDecodeError:
            self.logger.error("Failed to decode JSON from %s", response.url)
            return

        items = data.get("results", [])
        if not items:
            self.logger.info("No items found on page: %s", response.url)
            return

        for item in items:
            slug_product = item.get("slug")
            product_url = item.get("product_url")
            action_lab = item.get('action_labels', [])
            acton_lab_title = [i.get('title', '') for i in action_lab] if action_lab else []
            if slug_product:
                # Формируем URL для получения полной информации о товаре
                product_api_url = f"https://alkoteka.com/web-api/v1/product/{slug_product}?city_uuid={self.city_uuid}"
                yield scrapy.Request(
                    url=product_api_url,
                    callback=self.parse_product,
                    meta={
                        'base_item': item,
                        'product_url': product_url,
                        'acton_lab_title': acton_lab_title,
                    }  # Передаем базовые данные
                )

        # Пагинация
#        meta = data.get("meta", {})
#        current_page = meta.get("current_page", self.start_page)
#        total_products = meta.get("total")
#        last_product = meta.get("to")
#
#        if total_products > last_product:
#            next_page = current_page + 1
#            next_url = self.url_template.format(next_page)
#            yield scrapy.Request(next_url, callback=self.parse)

    def parse_product(self, response):
        try:
            product_response = json.loads(response.text)
            item = product_response.get("results", {})
            if not item:
                self.logger.info("No product data found on page: %s", response.url)
                return
        except json.JSONDecodeError:
            self.logger.error("Failed to decode product JSON from %s", response.url)
            return

        labels = item.get('filter_labels', [])
        volume = labels[0].get('title', '') if labels else ''
        for_brand = item.get('description_blocks', [])
        yield TekaalkoItem(
            timestamp=int(datetime.now().timestamp()),
            RPC=item.get("uuid"),
            url=response.meta.get("product_url"),
            title=f"{item.get('name')}, {volume}".strip(),
            marketing_tags=response.meta.get("acton_lab_title"),
            brand=next(((
                block.get("values")[0].get("name")
            ) for block in for_brand if block.get("code") == "brend"), None),
            original=item.get("price"),
        )
