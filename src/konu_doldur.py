import json
import requests
import time
import os
from pathlib import Path

# Dosya yollarini belirleme
BASE_DIR = Path(__file__).resolve().parent.parent

GIRIS_DOSYASI = BASE_DIR / "data" / "web_scraped.json" #okunacak dosya
CIKIS_DOSYASI = BASE_DIR / "data" / "web_scraped_zengin.json" #yazilacak dosya

# OpenAlex API adresi
URL = "https://api.openalex.org/authors"

HEADERS = {
    "User-Agent": "AkademikGraf/1.0 (mailto:23360859087@ogr.btu.edu.tr)"
}

API_KEY = os.getenv("OPENALEX_API_KEY")

#grafa eklenmeyecek konular
ELENECEK = {
    "computer science",
    "mathematics",
    "engineering",
    "physics",
    "psychology",
    "philosophy",
    "geography"
}


# OpenAlex uzerinden hocanin konularini bulma
def konu_bul(hoca_adi):

    params = { #openalex uzerinden hoca arama parametreleri
        "search": hoca_adi, #openalexte hoca arama
        "per-page": 3 #en fazla 3 hoca getirir
    }

    if API_KEY: #API key varsa ekler
        params["api_key"] = API_KEY

    try: 
        response = requests.get( #openalex uzerinden hoca arama
            URL,
            params=params,
            headers=HEADERS,
            timeout=30
        )

        # Istek sinirina ulasilmasi durumunda
        if response.status_code == 429:
            print("Istek sinirina ulasildi. 60 saniye bekleniyor.")
            time.sleep(60) #60 saniye bekle

            response = requests.get( #tekrar istek atar
                URL,
                params=params,
                headers=HEADERS,
                timeout=30
            )

        response.raise_for_status() #hatali istek olursa hata verir

        veriler = response.json() #json formatina cevirme
        sonuclar = veriler.get("results", []) #sonuclari alir

        # Hoca bulunamazsa bos liste dondur
        if not sonuclar:
            return []

        # Gelen ilk akademisyeni al
        yazar = sonuclar[0]

        # Akademisyen konularini filtreleme
        # Seviyesi 1 veya 2 olan ilk 5 konuyu al
        konular = [
            c["display_name"] #konu adini al
            for c in yazar.get("x_concepts", []) #yazarin konularini al
            if 1 <= c.get("level", 0) <= 2 #konu seviyesi 1 veya 2 ise al
            and c.get("display_name", "").lower() not in ELENECEK #elenecek genel konulari haric tutar
        ][:5] #ilk 5 konuyu al

        # Eski x_concepts alani yoksa guncel topics alanini kullan
        if not konular:
            konular = [
                c["display_name"] #konu adini al
                for c in yazar.get("topics", []) #yazarin konularini al
                if c.get("display_name") #konu adi varsa al
                and c["display_name"].lower() not in ELENECEK #elenecek genel konulari haric tutar
            ][:5] #ilk 5 konuyu al

        return konular

    except requests.exceptions.RequestException: #API istegi basarisiz olursa
        print(f"{hoca_adi} icin API istegi basarisiz.")
        return []

    finally: #API isteklerini sinirlandirmak icin
        time.sleep(0.25)


# Ana program
def main():

    # JSON dosyasini oku
    with open(GIRIS_DOSYASI, "r", encoding="utf-8") as dosya:
        hocalar = json.load(dosya)

    zaten_dolu = 0
    yeni_dolan = 0
    bos_kalan = 0

    print(f"Toplam hoca sayisi: {len(hocalar)}")
    print("-" * 50)

    # Tum hocalari sirayla kontrol et
    for hoca in hocalar:

        # Konusu zaten varsa dokunma
        if hoca.get("topics"):
            zaten_dolu += 1
            continue

        print(f"Arastiriliyor: {hoca['name']}")

        # Konusu bos olan hocalar icin OpenAlex'e sor
        konular = konu_bul(hoca["name"])

        if konular: #konu bulunursa
            hoca["topics"] = konular
            yeni_dolan += 1

            print(f"Bulunan konular: {konular}")

        else: #konu bulunamazsa
            hoca["topics"] = [] #bos liste atar
            bos_kalan += 1

            print("Konu bulunamadi.")

    # Zenginlestirilmis verileri yeni JSON dosyasina yaz
    with open(CIKIS_DOSYASI, "w", encoding="utf-8") as dosya:
        json.dump(
            hocalar,
            dosya,
            ensure_ascii=False, # Turkce karakterleri korumak icin
            indent=4 #JSON dosyasinin okunabilirliği icin 4 satşr bosluk birakir
        )

    # Islem sonu ozeti
    print("\n" + "=" * 50)
    print("KONU ZENGINLESTIRME ISLEMI TAMAMLANDI")
    print("=" * 50)

    print(f"Toplam hoca sayisi   : {len(hocalar)}")
    print(f"Zaten konusu olan    : {zaten_dolu}")
    print(f"Yeni konusu bulunan  : {yeni_dolan}")
    print(f"Toplam konusu dolu   : {zaten_dolu + yeni_dolan}")
    print(f"Hala konusu bos olan : {bos_kalan}")

    print(f"\nDosya kaydedildi: {CIKIS_DOSYASI}")


if __name__ == "__main__":
    main()