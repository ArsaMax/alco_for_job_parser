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
            labels = item.get('filter_labels', [])  # для title
            volume = labels[0].get('title', '') if labels else ''  # для title
            action_lab = item.get('action_labels', [])  # для marketing_tags
            acton_lab_title = [i.get('title', '') for i in action_lab] if action_lab else []  # для marketing_tags
            yield TekaalkoItem(
                timestamp=int(datetime.now().timestamp()),
                RPC=item.get("uuid"),
                url=item.get("product_url"),
                title=f"{item.get('name')}, {volume}".strip(),
                original=item.get("price"),
                marketing_tags=acton_lab_title,
                brand=item.get("brend", {}).get("title"),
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
