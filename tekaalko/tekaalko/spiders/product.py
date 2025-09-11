from datetime import datetime
import json
import scrapy
from urllib.parse import urlparse

from tekaalko.items import TekaalkoItem
from ..utils import fetch_all_cities, select_city
from ..start_urls import START_URLS


class ProductSpider(scrapy.Spider):
    name = "product"
    allowed_domains = ["alkoteka.com"]
    start_page = 1
    per_page = 20

    def __init__(self, city_uuid=None, *args, **kwargs):
        super(ProductSpider, self).__init__(*args, **kwargs)
        if not city_uuid:
            cities = fetch_all_cities()
            city_uuid = select_city(cities)
        self.city_uuid = city_uuid

    def start_requests(self):
        """Формируем API URL для каждой категории"""
        for category_url in START_URLS:
            # Извлекаем slug из URL (последний сегмент пути)
            path_parts = [part for part in urlparse(category_url).path.split('/') if part]
            if path_parts:
                root_category_slug = path_parts[-1]  # например, "vino" или "krepkiy-alkogol"
                
                # Формируем API URL
                api_url = (
                    f"https://alkoteka.com/web-api/v1/product?"
                    f"city_uuid={self.city_uuid}&page={self.start_page}&"
                    f"per_page={self.per_page}&"
                    f"root_category_slug={root_category_slug}"
                )
                
                yield scrapy.Request(
                    url=api_url,
                    callback=self.parse,
                    meta={
                        'root_category_slug': root_category_slug,
                        'page': self.start_page
                    }
                )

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
        meta = data.get("meta", {})
        current_page = meta.get("current_page", self.start_page)
        total_products = meta.get("total")
        last_product = meta.get("to")

        if total_products > last_product:
            next_page = current_page + 1
            # Используем исходный шаблон URL из meta запроса
            root_category_slug = response.meta['root_category_slug']
            next_url = (
                f"https://alkoteka.com/web-api/v1/product?"
                f"city_uuid={self.city_uuid}&page={next_page}&"
                f"per_page={self.per_page}&"
                f"root_category_slug={root_category_slug}"
            )
            yield scrapy.Request(
                url=next_url,
                callback=self.parse,
                meta={
                    'root_category_slug': root_category_slug,
                    'page': next_page
                }
            )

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

        volume = next(((f"{block.get('min')}{block.get('unit')}") for block in item.get("description_blocks") if block.get("code") == "obem"), None)
        brand = next(((
                block.get("values")[0].get("name")
        ) for block in item.get('description_blocks', []) if block.get("code") == "brend"), None)
        discount_percentage = round((1-item.get("price")/item.get("prev_price"))*100) if item.get("prev_price") else "0"
        main_image = item.get("image_url")
        yield TekaalkoItem(
            timestamp=int(datetime.now().timestamp()),
            RPC=item.get("uuid"),
            url=response.meta.get("product_url"),
            title=f"{item.get('name')}, {volume}".strip() if volume else item.get("name"),
            marketing_tags=response.meta.get("acton_lab_title"),
            brand=brand,
            section=[
                response.meta.get("base_item").get("category", {}).get("parent", {}).get("name"),
                response.meta.get("base_item").get("category", {}).get("name")
            ],
            price_data={
                "current": float(item.get("price")),
                "original": float(item.get("prev_price")) if item.get("prev_price") else item.get("price"),
                "sale_tag": f"Скидка {discount_percentage}%"
            },
            stock={
                "in_stock": item.get("available"),
                "count": item.get("quantity_total")
            },
            assets={
                "main_image": main_image,
                "set_images": [main_image, response.meta.get("base_item").get("image_url")],
                "view360": [],
                "video": []
            },
            metadata={
                "__description":  next(((block.get("content")) for block in item.get("text_blocks") if block.get("title") == "Описание"), None),
                "kind": next(((block.get("values")[0].get("name")) for block in item.get("description_blocks") if block.get("code") == "vid"), None),
                "manufacturer": next(((block.get("values")[0].get("name")) for block in item.get("description_blocks") if block.get("code") == "proizvoditel"), None),
                "brand": brand,
                "sugar": next(((block.get("values")[0].get("name")) for block in item.get("description_blocks") if block.get("code") == "soderzanie-saxara"), None),
                "volume": volume,
                "strength": next(((f"{block.get('min')}{block.get('unit')}") for block in item.get("description_blocks") if block.get("code") == "krepost"), None),
                "country": next(((block.get("values")[0].get("name")) for block in item.get("description_blocks") if block.get("code") == "strana"), None),
                "region": next(((block.get("values")[0].get("name")) for block in item.get("description_blocks") if block.get("code") == "region"), None),
                "weight": next(((f"{block.get('min')}{block.get('unit')}") for block in item.get("description_blocks") if block.get("code") == "ves"), None),
                "packaging": next(((block.get("values")[0].get("name")) for block in item.get("description_blocks") if block.get("code") == "vid-upakovki"), None),
            },
            variants=1
        )
