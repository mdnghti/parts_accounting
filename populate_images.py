"""Скрипт завантаження фотографій для моделей авто в resources/car_images та базу даних."""
import json
import re
import sqlite3
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "resources" / "car_images"
DB_PATH = BASE_DIR / "parts_accounting.db"

# Список моделей та пошукові запити на Wikimedia
CAR_QUERIES = {
    "Corolla": "Toyota Corolla (E170)",
    "Camry": "Toyota Camry (XV70)",
    "RAV4": "Toyota RAV4 (XA40)",
    "Golf VII": "Volkswagen Golf Mk7",
    "Passat B7": "Volkswagen Passat (B7)",
    "Tiguan": "Volkswagen Tiguan",
    "Megane III": "Renault Mégane III",
    "Duster": "Dacia Duster",
    "Logan II": "Dacia Logan",
    "3 Series (F30)": "BMW 3 Series (F30)",
    "5 Series (F10)": "BMW 5 Series (F10)",
    "X5 (F15)": "BMW X5 (F15)",
    "Focus III": "Ford Focus (third generation)",
    "Mondeo V": "Ford Mondeo (fifth generation)",
    "Kuga II": "Ford Kuga",
}

# Прямі перевірені URL Wikimedia Commons
DIRECT_URLS = {
    "Corolla": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5a/2014_Toyota_Corolla_%28ZRE172R%29_Ascent_sedan_%282015-07-03%29_01.jpg/640px-2014_Toyota_Corolla_%28ZRE172R%29_Ascent_sedan_%282015-07-03%29_01.jpg",
    "Camry": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ac/2018_Toyota_Camry_%28ASV70R%29_Ascent_sedan_%282018-08-27%29_01.jpg/640px-2018_Toyota_Camry_%28ASV70R%29_Ascent_sedan_%282018-08-27%29_01.jpg",
    "RAV4": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6a/2016_Toyota_RAV4_%28ALA49R%29_GXL_wagon_%282018-10-22%29_01.jpg/640px-2016_Toyota_RAV4_%28ALA49R%29_GXL_wagon_%282018-10-22%29_01.jpg",
    "Golf VII": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8c/VW_Golf_VII_2.0_TDI_Highline_%E2%80%93_Frontansicht%2C_30._August_2013%2C_W%C3%BClfrath.jpg/640px-VW_Golf_VII_2.0_TDI_Highline_%E2%80%93_Frontansicht%2C_30._August_2013%2C_W%C3%BClfrath.jpg",
    "Passat B7": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7f/VW_Passat_B7_Limousine_2.0_TDI_Highline_Deep_Black.JPG/640px-VW_Passat_B7_Limousine_2.0_TDI_Highline_Deep_Black.JPG",
    "Tiguan": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/22/2018_Volkswagen_Tiguan_SE_Nav_TDi_4Motion_2.0_Front.jpg/640px-2018_Volkswagen_Tiguan_SE_Nav_TDi_4Motion_2.0_Front.jpg",
    "Megane III": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Renault_Megane_III_Phase_I_front_20100417.jpg/640px-Renault_Megane_III_Phase_I_front_20100417.jpg",
    "Duster": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5a/2013_Renault_Duster_1.6_Dynamique_%2812328578644%29.jpg/640px-2013_Renault_Duster_1.6_Dynamique_%2812328578644%29.jpg",
    "Logan II": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/61/Dacia_Logan_II_front_20140406.jpg/640px-Dacia_Logan_II_front_20140406.jpg",
    "3 Series (F30)": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f0/BMW_328i_Luxury_Line_%28F30%29_%E2%80%93_Frontansicht%2C_18._Februar_2012%2C_D%C3%BCsseldorf.jpg/640px-BMW_328i_Luxury_Line_%28F30%29_%E2%80%93_Frontansicht%2C_18._Februar_2012%2C_D%C3%BCsseldorf.jpg",
    "5 Series (F10)": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/23/BMW_535i_%28F10%29_%E2%80%93_Frontansicht%2C_17._April_2011%2C_D%C3%BCsseldorf.jpg/640px-BMW_535i_%28F10%29_%E2%80%93_Frontansicht%2C_17._April_2011%2C_D%C3%BCsseldorf.jpg",
    "X5 (F15)": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/69/2014_BMW_X5_xDrive30d_%28F15%29_wagon_%282015-06-18%29_01.jpg/640px-2014_BMW_X5_xDrive30d_%28F15%29_wagon_%282015-06-18%29_01.jpg",
    "Focus III": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/2012_Ford_Focus_Titanium_5-door_hatchback_--_07-07-2011.jpg/640px-2012_Ford_Focus_Titanium_5-door_hatchback_--_07-07-2011.jpg",
    "Mondeo V": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/fe/Ford_Mondeo_Titanium_2.0_TDCi_%28V%29_%E2%80%93_Frontansicht%2C_28._Februar_2015%2C_D%C3%BCsseldorf.jpg/640px-Ford_Mondeo_Titanium_2.0_TDCi_%28V%29_%E2%80%93_Frontansicht%2C_28._Februar_2015%2C_D%C3%BCsseldorf.jpg",
    "Kuga II": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Ford_Kuga_2.0_TDCi_2x4_Titanium_%28II%29_%E2%80%93_Frontansicht%2C_22._Juni_2013%2C_W%C3%BClfrath.jpg/640px-Ford_Kuga_2.0_TDCi_2x4_Titanium_%28II%29_%E2%80%93_Frontansicht%2C_22._Juni_2013%2C_W%C3%BClfrath.jpg",
}

USER_AGENT = "PartsAccountingBot/1.0 (Coursework project; contact: student@edu.ua)"


def to_slug(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", name).strip("_").lower()


def fetch_bytes(url: str) -> bytes | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read()
    except Exception as e:
        print(f"    Помилка завантаження {url}: {e}")
        return None


def fetch_wikipedia_thumb(title: str) -> bytes | None:
    try:
        encoded = urllib.parse.quote(title)
        api_url = (
            f"https://en.wikipedia.org/w/api.php?action=query&titles={encoded}"
            f"&prop=pageimages&format=json&pithumbsize=640"
        )
        req = urllib.request.Request(api_url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            pages = data.get("query", {}).get("pages", {})
            for page in pages.values():
                thumb_url = page.get("thumbnail", {}).get("source")
                if thumb_url:
                    return fetch_bytes(thumb_url)
    except Exception as e:
        print(f"    API помилка для {title}: {e}")
    return None


def run():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Папка зображень: {IMAGES_DIR}")

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("ALTER TABLE car_models ADD COLUMN image_data BLOB;")
        conn.commit()
    except sqlite3.OperationalError:
        pass

    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM car_models")
    models = cursor.fetchall()

    for m in models:
        m_id = m["id"]
        m_name = m["name"]
        slug = to_slug(m_name)
        img_path = IMAGES_DIR / f"{slug}.jpg"

        img_bytes = None
        if img_path.exists() and img_path.stat().st_size > 0:
            print(f"[{m_name}] Знайдено локальний файл: {img_path.name}")
            img_bytes = img_path.read_bytes()
        else:
            print(f"[{m_name}] Завантаження з мережі...")
            if m_name in DIRECT_URLS:
                img_bytes = fetch_bytes(DIRECT_URLS[m_name])
            if not img_bytes and m_name in CAR_QUERIES:
                img_bytes = fetch_wikipedia_thumb(CAR_QUERIES[m_name])

            if img_bytes:
                img_path.write_bytes(img_bytes)
                print(f"  ✓ Збережено {img_path.name} ({len(img_bytes)} байт)")

        if img_bytes:
            conn.execute("UPDATE car_models SET image_data = ? WHERE id = ?", (img_bytes, m_id))
            conn.commit()
            print(f"  ✓ Записано в БД (ID: {m_id})")
        else:
            print(f"  ✗ Не вдалося отримати фото для {m_name}")

    conn.close()
    print("\nГотово!")


if __name__ == "__main__":
    run()
