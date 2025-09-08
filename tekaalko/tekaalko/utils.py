import requests


def fetch_all_cities():
    url = "https://alkoteka.com/web-api/v1/city"
    page = 1
    per_page = 25
    all_cities = []

    while True:
        response = requests.get(url, params={'page': page, 'per_page': per_page})
        response.raise_for_status()
        data = response.json()
        
        results = data.get("results", [])
        if not results:
            break
            
        # Проверяем формат данных
        if isinstance(results, list) and len(results) > 0:
            if isinstance(results[0], dict):
                # Формат: список словарей
                all_cities.extend(results)
            elif isinstance(results[0], str):
                # Формат: список строк (UUID)
                for uuid in results:
                    all_cities.append({'uuid': uuid, 'name': uuid})
  
        meta = data.get("meta", {})
        if not meta.get("has_more_pages", False):
            break
        
        page += 1

    return all_cities


def select_city(cities):
    print("Выберите город:")
    for idx, city in enumerate(cities, start=1):
        # Обрабатываем разные форматы
        if isinstance(city, dict):
            name = city.get('name', city.get('uuid', 'Unknown'))
        else:
            name = str(city)
        print(f"{idx}. {name}")

    choice = int(input("Введите номер города: ")) - 1
    selected_city = cities[choice]

    # Возвращаем UUID
    if isinstance(selected_city, dict):
        return selected_city.get('uuid', selected_city.get('name', ''))
    else:
        return str(selected_city)
