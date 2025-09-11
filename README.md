# Парсер товаров с alkoteka.com

Парсер предназначен для сбора информации о товарах с сайта alkoteka.com. Использует фреймворк Scrapy для извлечения данных.

## Возможности

- Сбор данных по городам (выбор при запуске)
- Парсинг товаров по категориям
- Извлечение полной информации о товарах
- Сохранение в формате JSON

## Установка

```bash
git clone git@github.com:ArsaMax/alco_for_job_parser.git
cd alco_for_job_parser
pip install -r requirements.txt
```

## Добавление ссылок для парсинга

Для работы парсера необходимо добавить ссылки на категории товаров в файл start_urls.py. Файл находится в папке alco_for_job_parser/tekaalco/tekaalko.

Примеры ссылок:
- https://alkoteka.com/catalog/vino
- https://alkoteka.com/catalog/slaboalkogolnye-napitki-2
- https://alkoteka.com/catalog/produkty-1

## Запуск
Надо перейти в папку alco_for_job_parser/tekaalco/:
```
cd alco_for_job_parser/tekaalco
```
```bash
scrapy crawl product -o result.json
```

## Структура проекта

- spiders/product.py - основной паук для парсинга
- utils.py - вспомогательные функции (выбор города)
- start_urls.py - список стартовых категорий
- items.py - описание структуры данных товаров


## Результаты сохраняются в result.json с полями:

- timestamp - время сбора
- RPC - уникальный идентификатор
- url - ссылка на товар
- title - название
- price_data - цены
- stock - наличие
- metadata - дополнительная информация

## Стек технологий

- Python 3.11
- Scrapy 2.13.3

### Автор:

[Максим Арсаев](https://github.com/ArsaMax "GitHub аккаунт")