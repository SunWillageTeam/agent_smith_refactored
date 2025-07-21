
# app/ui/dealership_map.py
import json
from nicegui import ui
from app.core import config # Импортируем наш единый конфиг

# ---> НАЧАЛО ЗАМЕНЫ: ПОЛНЫЙ СЛОВАРЬ ДАННЫХ <---
DEALERSHIPS_DATA = {
    # Ростов-на-Дону
    'rnd_taganrogskaya_130a': {'coords': [47.2882, 39.6753], 'name': 'Автолига', 'address': 'ул. Таганрогская, 130А/19'},
    'rnd_dovatora_169': {'coords': [47.2539, 39.6281], 'name': 'ЕвроКар', 'address': 'ул. Доватора, 169/6'},
    'rnd_malinovskogo_172a': {'coords': [47.2698, 39.6375], 'name': 'Дельта Моторс', 'address': 'ул. Малиновского, 172/3а'},
    'rnd_malinovskogo_17': {'coords': [47.2655, 39.6288], 'name': 'Стекло', 'address': 'ул. Малиновского, 17, корпус В'},
    'rnd_sholokhova_231': {'coords': [47.2635, 39.8001], 'name': 'Гамма', 'address': 'пр-кт Шолохова, 231'},
    'rnd_sholokhova_235': {'coords': [47.2642, 39.8025], 'name': 'Автосейл', 'address': 'пр-кт Шолохова, 235'},
    'rnd_poymennaya_1g': {'coords': [47.2181, 39.7595], 'name': 'Пойменная', 'address': 'ул. Пойменная, 1г'},
    'rnd_poymennaya_1d': {'coords': [47.2177, 39.7589], 'name': 'М-сервис', 'address': 'ул. Пойменная, 1д'},
    
    # Трасса М4
    'm4_rassvet_1047km': {'coords': [47.4333, 39.8833], 'name': 'Рассвет', 'address': 'Автомагистраль "Дон" 1047 км + 300 м'},

    # Таганрог
    'tgn_galitskogo_8': {'coords': [47.2345, 38.8665], 'name': 'Галицкого', 'address': 'ул. Галицкого, 8'},
    'tgn_rostovskoe_10': {'coords': [47.2650, 38.9000], 'name': 'Таганрог Чанган', 'address': 'Ростовское шоссе, 10'},

    # Шахты
    'shk_dachnaya_290': {'coords': [47.7215, 40.2450], 'name': 'Олимп Моторс', 'address': 'ул. Дачная, 290'},
    'shk_dachnaya_272b': {'coords': [47.7190, 40.2400], 'name': 'Шахты Чанган', 'address': 'ул. Дачная, 272 "б"'},
    'shk_dachnaya_272': {'coords': [47.7188, 40.2395], 'name': 'Шахты Рено', 'address': 'ул. Дачная, 272'},
    'shk_mayakovskogo_232a': {'coords': [47.7126, 40.2315], 'name': 'Шахты Джили', 'address': 'ул. Маяковского, 232а'},

    # Волгодонск
    'vlg_kurchatova_50b': {'coords': [47.5338, 42.2030], 'name': 'Волгодонск Автосеть', 'address': 'пр-кт Курчатова, 50б'},
    'vlg_kurchatova_50v': {'coords': [47.5340, 42.2034], 'name': 'Волгодонск Чанган', 'address': 'пр-кт Курчатова, 50в'},
    'vlg_kurchatova_50g': {'coords': [47.5342, 42.2038], 'name': 'Волгодонск Лада', 'address': 'пр-кт Курчатова, 50г'},
    'vlg_kurchatova_50d': {'coords': [47.5344, 42.2042], 'name': 'Волгодонск Джили', 'address': 'пр-кт Курчатова, 50д'},
}
# ---> КОНЕЦ ЗАМЕНЫ <---

@ui.page('/map')
def build_dealerships_map_page():
    """Витрина с картой дилерских центров."""
    ui.label('Карта дилерских центров Холдинга').classes('text-h4 text-grey-8 q-mb-md')

    API_KEY = config.YANDEX_MAPS_API_KEY
    if not API_KEY:
        ui.label('Ключ API для Яндекс.Карт не найден в .env файле.').classes('text-negative font-bold')
        return

    ui.html('<div id="map" style="width: 100%; height: 75vh;"></div>').classes('w-full shadow-2 rounded-borders')
    
    dealers_json_string = json.dumps(DEALERSHIPS_DATA)

    init_script = f"""
    <script src="https://api-maps.yandex.ru/2.1/?apikey={API_KEY}&lang=ru_RU" type="text/javascript"></script>
    <script type="text/javascript">
        setTimeout(() => {{ ymaps.ready(init); }}, 100);
        function init() {{
            var myMap = new ymaps.Map("map", {{ center: [47.45, 39.95], zoom: 8.5 }});
            const dealers = {dealers_json_string};
            for (const dealerId in dealers) {{
                const dealer = dealers[dealerId];
                const placemark = new ymaps.Placemark(dealer.coords, {{
                    iconCaption: dealer.name,
                    balloonContent: `<b>${{dealer.name}}</b><br>${{dealer.address}}`
                }}, {{ preset: 'islands#blueAutoWithCaptionIcon' }});
                placemark.events.add('click', () => {{ window.location.href = `/dealership/${{dealerId}}`; }});
                myMap.geoObjects.add(placemark);
            }}
        }}
    </script>
    """
    ui.add_body_html(init_script)

@ui.page('/dealership/{dealer_id}')
def build_dealership_page_placeholder(dealer_id: str):
    dealer_info = DEALERSHIPS_DATA.get(dealer_id, {})
    name = dealer_info.get('name', 'Неизвестный ДЦ')
    ui.label(f"Страница для ДЦ: {name} (ID: {dealer_id})").classes('text-h4')
    ui.button('Назад на карту', on_click=lambda: ui.navigate.to('/map'))
