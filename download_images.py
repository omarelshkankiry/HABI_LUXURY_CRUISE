"""Download the real cruise/cabin photographs used by the demo UI.
Run: python download_images.py
Some source websites may block automated downloads; the app has remote fallbacks.
"""
from pathlib import Path
import requests

IMAGE_DIR = Path(__file__).parent / "images"
IMAGE_DIR.mkdir(exist_ok=True)
SOURCES = {
    "hero_cruise.webp": "https://www.cruise-stay.com/storage/696961/conversions/luxury-cruise-booking-usa-elevate-your-sea-journeys-with-premium-experiences-og.webp",
    "standard_cabin.jpg": "https://static.wixstatic.com/media/c11265_98719a44494a45ee8a88b0cbd69f0865~mv2.jpeg/v1/fill/w_1450%2Ch_967%2Cq_90/c11265_98719a44494a45ee8a88b0cbd69f0865~mv2.jpeg",
    "vip_cabin.jpg": "https://www.cruisemapper.com/images/cabins/pictures/2235C-6098-72c3f4f.jpg",
    "deluxe_cabin.jpg": "https://explorajourneys.com/content/dam/explora/dm/explora-iii/EXIII_05.jpg.transform/1920x1300/img.jpg",
    "suite_cabin.jpg": "https://www.cruiseandtravel.co.uk/_gatsby/file/bbd2b8052ae334552c88062a1a028794/RYMIA-Concierge-Suite-835-Bdrm.jpg",
    "pool_deck.jpg": "https://le-de.cdn-website.com/3befc0046fe84a21a2aed512bcd53a09/dms3rep/multi/opt/Pool%2BDeck%2Bon%2BSeabourn%2BEncore-1920w.jpg",
    "restaurant.jpg": "https://runway-media-production.global.ssl.fastly.net/us/originals/2021/08/20210809_Silver-Seas-Silver-Moon_MLieberman-23.jpg",
}

for filename, url in SOURCES.items():
    target = IMAGE_DIR / filename
    if target.exists() and target.stat().st_size > 10_000:
        print(f"Already present: {filename}")
        continue
    try:
        response = requests.get(url, timeout=25, headers={"User-Agent": "Mozilla/5.0 HapiCruiseDemo/1.0"})
        response.raise_for_status()
        if not response.headers.get("content-type", "").startswith("image/") or len(response.content) < 10_000:
            raise ValueError("The source did not return a usable image.")
        target.write_bytes(response.content)
        print(f"Downloaded: {filename}")
    except Exception as exc:
        print(f"Could not download {filename}: {exc}")

print("\nImages are stored in the images/ folder. If a source is unavailable, the app uses its online fallback.")
