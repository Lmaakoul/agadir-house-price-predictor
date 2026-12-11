import os
import re
import csv
import time
import urllib.request

os.makedirs('data/raw', exist_ok=True)
OUTPUT_FILE = 'data/raw/agadir_real.csv'

def normalize_neighborhood(text):
    if not text:
        return None
    t = text.lower()
    mapping = {
        'agadir bay': 'Agadir Bay',
        'haut founty': 'Haut Founty',
        'founty': 'Founty',
        'cité suisse': 'Cité Suisse',
        'cite suisse': 'Cité Suisse',
        'charaf': 'Charaf',
        'talborjt': 'Talborjt',
        'dakhla': 'Dakhla',
        'bensergao': 'Bensergao',
        'ben sergao': 'Bensergao',
        'wifaq': 'Al Wifaq',
        'mohammadi': 'Hay Mohammadi',
        'tilila': 'Tilila',
        'anza': 'Anza'
    }
    for key, val in mapping.items():
        if key in t:
            return val
    return None

def detect_property_type(text):
    t = (text or '').lower()
    if 'villa' in t or 'فيلا' in t:
        return 'Villa'
    if 'maison' in t or 'riad' in t or 'دار' in t or 'منزل' in t:
        return 'House'
    return 'Apartment'

def fetch_html(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8'
    }
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode('utf-8', errors='ignore')

def scrape_mubawab(pages=8):
    records = []
    for page in range(1, pages + 1):
        url = "https://www.mubawab.ma/fr/ct/agadir/immobilier-a-vendre" if page == 1 else f"https://www.mubawab.ma/fr/ct/agadir/immobilier-a-vendre:p:{page}"
        print(f"🔎 جاري تحليل الصفحة {page}...")
        try:
            html = fetch_html(url)
        except Exception as e:
            print(f"⚠️ خطأ في الصفحة {page}: {e}")
            break

        # تقسيم الصفحة إلى بطاقات الإعلانات
        cards = re.split(r'<li[^>]*class=["\'][^"\']*listingBox[^"\']*["\']', html)
        if len(cards) <= 1:
            cards = re.split(r'<div[^>]*class=["\'][^"\']*contentBox[^"\']*["\']', html)

        for card in cards[1:]:
            chunk = card[:4500]
            clean_text = re.sub(r'<[^>]+>', ' ', chunk)
            clean_text = re.sub(r'\s+', ' ', clean_text).strip()

            # استخراج الثمن بالدرهم (DH / MAD)
            m_price = re.search(r'(\d[\d\s\xa0\.]{3,12})\s*(?:DH|MAD)', clean_text, re.IGNORECASE)
            # استخراج المساحة بالمتر المربع
            m_surf = re.search(r'(\d{2,4})\s*(?:m²|m2)', clean_text, re.IGNORECASE)
            # استخراج عدد الغرف
            m_bed = re.search(r'(\d+)\s*(?:chambre|pièce|ch\b)', clean_text, re.IGNORECASE)

            neighborhood = normalize_neighborhood(clean_text)

            if m_price and m_surf and neighborhood:
                raw_price = re.sub(r'[^\d]', '', m_price.group(1))
                if not raw_price:
                    continue
                price_val = float(raw_price)
                surface = float(m_surf.group(1))
                bedrooms = int(m_bed.group(1)) if m_bed else 2

                if 150000 <= price_val <= 30000000 and 25 <= surface <= 2000:
                    low = clean_text.lower()
                    records.append({
                        'neighborhood': neighborhood,
                        'property_type': detect_property_type(clean_text),
                        'surface_m2': surface,
                        'bedrooms': bedrooms,
                        'bathrooms': max(1, bedrooms - 1),
                        'floor': 0 if 'villa' in low else 2,
                        'condition': 'New' if ('neuf' in low or 'nouveau' in low) else 'Good',
                        'garage': 1 if ('garage' in low or 'parking' in low) else 0,
                        'elevator': 1 if 'ascenseur' in low else 0,
                        'furnished': 1 if 'meublé' in low else 0,
                        'terrace': 1 if ('terrasse' in low or 'balcon' in low) else 0,
                        'price_mad': price_val
                    })
        time.sleep(1.2)
    return records

if __name__ == '__main__':
    print("="*55)
    print("🕷️ استخراج الإعلانات العقارية الحقيقية من أكادير...")
    print("="*55)
    rows = scrape_mubawab(pages=8)

    if rows:
        fieldnames = [
            'neighborhood', 'property_type', 'surface_m2', 'bedrooms',
            'bathrooms', 'floor', 'condition', 'garage', 'elevator',
            'furnished', 'terrace', 'price_mad'
        ]
        with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print(f"\n✅ تم حفظ {len(rows)} إعلان عقاري حقيقي في: {OUTPUT_FILE}")
    else:
        print("\n⚠️ لم يتم العثور على إعلانات مطابقة. صيفط ليا شنو طبع CMD باش نشوفو بنية HTML.")