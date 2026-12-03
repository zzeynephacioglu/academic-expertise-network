import requests
from bs4 import BeautifulSoup
import time
import json
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import re
from selenium.webdriver.chrome.options import Options

# Tarayici gibi gorunmek icin header (bazı siteler bot istegi reddeder)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

UNVAN_HARITASI = {
    "Profesör": "Prof. Dr.",
    "Doçent": "Doç. Dr.",
    "Doktor Öğretim Üyesi": "Dr. Öğr. Üyesi",
    "Doktor": "Dr.",
}

#unvanlarin normalizasyonu icin 
def unvan_temizle(ham_unvan: str) -> str:
    """
    'Dr. (Softtech)' -> 'Dr.'
    '(Eteration)'    -> 'Dr.'
    'Profesör'       -> 'Prof. Dr.'
    """
    temiz = re.sub(r"\(.*?\)", "", ham_unvan or "").strip() #gereksiz parantez ici temizlemek icin
    temiz = " ".join(temiz.split())  # cift boşluk ve \xa0 temizle
    temiz = UNVAN_HARITASI.get(temiz, temiz)
    return temiz if temiz else "Dr."

#unvan ve isim ayiklama fonksiyonu
def unvan_ve_isim_ayir(tam_metin: str):
    """
    'Prof. Dr. Ahmet Oğuz Akyüz' -> ('Prof. Dr.', 'Ahmet Oğuz Akyüz')
    """
    metin = re.sub(r"\(.*?\)", "", tam_metin or "")
    metin = " ".join(metin.split())

    unvanlar = [
        "Prof. Dr.",
        "Doç. Dr.",
        "Dr. Öğr. Üyesi",
        "Yrd. Doç. Dr.",
        "Arş. Gör. Dr.",
        "Arş. Gör.",
        "Öğr. Gör. Dr.",
        "Öğr. Gör.",
        "Dr.",
    ]
    for unvan in unvanlar: #unvanlari kontrol etmek icin
        if metin.startswith(unvan): 
            isim = metin[len(unvan):].strip()
            return unvan, isim
    return "Dr.", metin

#BeautifulSoup ile ODTU web sitesinden veri cekme
def odtu_scrape() -> list:
    print(" -> ODTÜ taranıyor...")
    url = "https://ceng.metu.edu.tr/tr/ogretim-uyeleri-ve-gorevlileri"
    hocalar = []

    try:
        cevap = requests.get(url, headers=HEADERS, timeout=45) #siteden web sayfasi verilerini ceker
        if cevap.status_code != 200: #veri gelmezse hata verir
            print(f"    [!] ODTÜ: Sayfa açılamadı (HTTP {cevap.status_code})")
            return []

        soup = BeautifulSoup(cevap.text, "html.parser") #html yapisini okur

        # Her kisi kartı: <div class="col col-md-4">
        kartlar = soup.find_all("div", class_="col col-md-4")

        for kart in kartlar:
            # Isim + unvan: <h5> tagı içinde
            h5 = kart.find("h5")
            if not h5:
                continue

            tam_metin = h5.get_text(strip=True)
            if not tam_metin:
                continue

            unvan, isim = unvan_ve_isim_ayir(tam_metin)

            #gelen verileri liste icine ekler
            hocalar.append({
                "name": isim,
                "title": unvan,
                "university": "Middle East Technical University",
                "department": "Bilgisayar Mühendisliği",
                "topics": []   # konular web sayfasında yoksa boş bırak
            })

        print(f"    [✓] ODTÜ: {len(hocalar)} akademisyen bulundu")

    except Exception as e:
        print(f"    [!] ODTÜ hatası: {e}")

    time.sleep(1)
    return hocalar

#Selenium ile ITU web sitesinden veri cekme
def itu_scrape() -> list:
    print(" -> İTÜ taranıyor (Selenium ile)...")
    url = "https://bm.itu.edu.tr/personel/ogretim-uyeleri"
    hocalar = []
    driver = None

    try:
        options = Options()
        options.add_argument("--headless=new")  # Pencere açmadan arka planda çalışır
        driver = webdriver.Chrome(options=options) #chrome acilmasini saglar
        driver.get(url) #url'ye gider

        # JavaScript'in "arastirmaci" kartlarını yüklemesini bekle (en fazla 30 sn)
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CLASS_NAME, "arastirmaci"))
        )

        soup = BeautifulSoup(driver.page_source, "html.parser") #html yapisini okur
        kartlar = soup.find_all("div", class_="arastirmaci") #arastirmaci sinifina sahip div etiketlerini bulur

        for kart in kartlar:
            unvan_el = kart.find("span", class_="title") #unvan sinifina sahip span etiketlerini bulur
            isim_el = kart.find("span", class_="name") #isim sinifina sahip span etiketlerini bulur
            if not isim_el:
                continue

            # Arastirma alanlari <div style="height: 110px;"> içindeki <p> etiketinde
            konular = []
            alan_div = kart.find("div", style=lambda s: s and "110px" in s)
            if alan_div:
                p_el = alan_div.find("p") #p etiketlerini bulur
                if p_el:
                    metin = p_el.get_text(" ", strip=True)
                    # Hem virgul (,) hem noktali virgul (;) ile bol
                    konular = [k.strip() for k in re.split(r"[,;]", metin) if k.strip()]

            hocalar.append({
                "name": isim_el.get_text(strip=True),
                "title": unvan_temizle(unvan_el.get_text(strip=True) if unvan_el else ""),
                "university": "Istanbul Technical University",
                "department": "Bilgisayar Mühendisliği",
                "topics": konular
            })

        print(f"    [✓] İTÜ: {len(hocalar)} akademisyen bulundu")

    except Exception as e:
        print(f"    [!] İTÜ hatası: {e}")

    finally:
        if driver:
            driver.quit()

    return hocalar

#BeautifulSoup ile Bogazici web sitesinden veri cekme
def bogazici_scrape() -> list:
    print(" -> Boğaziçi taranıyor...")
    url = "https://cmpe.bogazici.edu.tr/tr/people/faculty/" 
    hocalar = []

    cevap = requests.get(url, headers=HEADERS, timeout=15) #web sayfasindan verileri ceker
    soup = BeautifulSoup(cevap.text, "html.parser") #html yapisini okur

    kartlar = soup.find_all("div", class_="boun-person") #boun-person sinifina sahip div etiketlerini bulur
    for kart in kartlar:
        isim_el = kart.find("p", class_="boun-person-name") #isim sinifina sahip p etiketlerini bulur
        unvan_el = kart.find("p", class_="boun-person-role") #unvan sinifina sahip p etiketlerini bulur
        if not isim_el:
            continue

        ham_unvan = unvan_el.get_text(strip=True) if unvan_el else "" #unvan yoksa bos string atar
        unvan = unvan_temizle(ham_unvan) #unvan_temizle fonksionu ile unvanlari duzeltir

        hocalar.append({
            "name": isim_el.get_text(strip=True), #isim sinifina sahip p etiketlerini bulur
            "title": unvan,
            "university": "Bogazici University",
            "department": "Bilgisayar Mühendisliği",
            "topics": [] #konular web sayfasinda yoksa birak
        })
    print(f"    [✓] Boğaziçi: {len(hocalar)} akademisyen bulundu")
    return hocalar

#BeautifulSoup ile BTU web sitesinden veri cekme
def btu_scrape() -> list:
    print(" -> BTÜ taranıyor...")
    url = "https://mdbf.btu.edu.tr/tr/bilgisayar/sayfa/akademikkadro"
    hocalar = []

    try:
        cevap = requests.get(url, headers=HEADERS, timeout=45) #web sayfasindan verileri ceker
        if cevap.status_code != 200: #veri gelmezse hata verir
            print(f"    [!] BTÜ: Sayfa açılamadı (HTTP {cevap.status_code})")
            return []

        soup = BeautifulSoup(cevap.text, "html.parser") #html yapisini okur

        # Her hoca bir <div class="row"> icinde ve sayfam.btu.edu.tr linki tasıyor
        for link in soup.find_all("a", href=True): #a etiketlerini bulur
            if "sayfam.btu.edu.tr" not in link["href"]: #sayfam.btu.edu.tr icermeyen linkleri atlar
                continue

            tam_metin = link.get_text(" ", strip=True) #link icindeki metinleri ceker
            unvan, isim = unvan_ve_isim_ayir(tam_metin) #unvan ve isim ayirir

            # Arastirma alanlari ayni satirdaki <div class="col-md-4"> icindeki <small> etiketlerinde
            konular = []
            satir = link.find_parent("div", class_="row") #satir sinifina sahip div etiketlerini bulur
            if satir:
                alan_kutusu = satir.find("div", class_="col-md-4") #col-md sinifina ait div etiketlerini bulur
                if alan_kutusu:
                    konular = [
                        s.get_text(strip=True) #small etiket icindeki metinleri ceker
                        for s in alan_kutusu.find_all("small") #small etiketlerini bulur
                        if s.get_text(strip=True) #metin varsa konular listesine ekler
                    ]

            hocalar.append({
                "name": isim,
                "title": unvan,
                "university": "Bursa Technical University",
                "department": "Bilgisayar Mühendisliği",
                "topics": konular
            })

        print(f"    [✓] BTÜ: {len(hocalar)} akademisyen bulundu")

    except Exception as e:
        print(f"    [!] BTÜ hatası: {e}")

    time.sleep(1)
    return hocalar

#BeautifulSoup ile Uludag web sitesinden veri cekme
def uludag_scrape() -> list:
    print(" -> Bursa Uludağ taranıyor...")
    url = "https://uludag.edu.tr/bm/akademik-kadro-10087"
    hocalar = []

    try:
        cevap = requests.get(url, headers=HEADERS, timeout=60) #web sayfasindan verileri ceker
        if cevap.status_code != 200: #veri gelmezse hata verir
            print(f"    [!] Uludağ: Sayfa açılamadı (HTTP {cevap.status_code})")
            return []

        soup = BeautifulSoup(cevap.text, "html.parser") #html yapisini okur

        # Isimler inline style icinde: font-size:18px ve font-weight:bold
        isim_kutulari = soup.find_all(
            "div",
            style=lambda s: s and "font-size:18px" in s and "font-weight:bold" in s #style icindeki metinleri ceker
        )

        for kutu in isim_kutulari: #isim kutularini bulur
            tam_metin = kutu.get_text(" ", strip=True) #isim kutusu icindeki metinleri ceker
            if not tam_metin: #metin yoksa bos string atar
                continue

            unvan, isim = unvan_ve_isim_ayir(tam_metin)

            hocalar.append({
                "name": isim,
                "title": unvan,
                "university": "Bursa Uludag University",
                "department": "Bilgisayar Mühendisliği",
                "topics": []
            })

        print(f"    [✓] Bursa Uludağ: {len(hocalar)} akademisyen bulundu")

    except Exception as e:
        print(f"    [!] Bursa Uludağ hatası: {e}")

    time.sleep(1)
    return hocalar

#BeautifulSoup ile Marmara web sitesinden veri cekme
def marmara_scrape() -> list:
    print(" -> Marmara taranıyor...")
    url = "https://eng.marmara.edu.tr/akademik/akademik-kadro/ogretim-uyeleri"
    hocalar = []

    try:
        cevap = requests.get(url, headers=HEADERS, timeout=60) #web sayfasindan verileri ceker
        if cevap.status_code != 200: #veri gelmezse hata verir
            print(f"    [!] Marmara: Sayfa açılamadı (HTTP {cevap.status_code})")
            return []

        soup = BeautifulSoup(cevap.text, "html.parser") #html yapisini okur

        for tr in soup.find_all("tr"): #tr etiketlerini bulur
            tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")] #td etiketlerini bulur
            # Sadece son sutununda "Bilgisayar Mühendisliği" geçen satırları al
            if len(tds) < 2 or "Bilgisayar Mühendisliği" not in tds[-1]: #td sayisi 2 den azsa veya "Bilgisayar Mühendisliği" icermiyorsa atlar
                continue

            # "Soyad, Ad" formatini "Ad Soyad" yap
            ham_isim = tds[0]
            if "," in ham_isim:
                soyad, ad = ham_isim.split(",", 1)
                isim = f"{ad.strip()} {soyad.strip()}"
            else:
                isim = ham_isim

            # Orn: "Doç. Dr. (Dr. Öğr. Üyesi)" -> "Doç. Dr."
            unvan = tds[1].split("(")[0].strip() or "Dr."

            hocalar.append({
                "name": isim,
                "title": unvan,
                "university": "Marmara University",
                "department": "Bilgisayar Mühendisliği",
                "topics": []
            })

        print(f"    [✓] Marmara: {len(hocalar)} akademisyen bulundu")

    except Exception as e:
        print(f"    [!] Marmara hatası: {e}")

    time.sleep(1)
    return hocalar

#BeautifulSoup ile TOBB ETU web sitesinden veri cekme
def tobb_etu_scrape() -> list:
    print(" -> TOBB ETÜ taranıyor...")
    url = "https://www.etu.edu.tr/tr/bolum/bilgisayar-muhendisligi/akademik-kadro"
    hocalar = []

    try:
        cevap = requests.get(url, headers=HEADERS, timeout=45) #web sayfasindan verileri ceker
        if cevap.status_code != 200: #veri gelmezse hata verir
            print(f"    [!] TOBB ETÜ: Sayfa açılamadı (HTTP {cevap.status_code})")
            return []

        soup = BeautifulSoup(cevap.text, "html.parser") #html yapisini okur
        for kart in soup.find_all("article", class_="user-list__item"): #article etiketlerini bulur
            h3 = kart.find("h3") #h3 etiketlerini bulur
            if not h3:
                continue

            # <h3><strong>Ahmet Murat Özbayoğlu</strong>, Prof. Dr.</h3>
            strong = h3.find("strong")
            isim = strong.get_text(" ", strip=True) if strong else "" #metin varsa isim degiskene atar
            tum_h3 = h3.get_text(" ", strip=True)
            ham_unvan = tum_h3.split(",", 1)[1].strip() if "," in tum_h3 else "Dr." #unvanı degiskene atar

            # Arastirma Alanlari <div class="user-list__detail__info__arastirma"> -> <li>
            konular = []
            arastirma = kart.find("div", class_="user-list__detail__info__arastirma") #arastirma alanlarini bulur
            if arastirma:
                for li in arastirma.find_all("li"): #li etiketlerini bulur
                    for parca in re.split(r"[,;]", li.get_text(" ", strip=True)): #regex ile metinleri ayirir
                        if parca.strip():
                            konular.append(parca.strip())

            if isim:
                hocalar.append({
                    "name": isim,
                    "title": unvan_temizle(ham_unvan),
                    "university": "TOBB University of Economics and Technology",
                    "department": "Bilgisayar Mühendisliği",
                    "topics": konular
                })

        print(f"    [✓] TOBB ETÜ: {len(hocalar)} akademisyen bulundu")
    except Exception as e:
        print(f"    [!] TOBB ETÜ hatası: {e}")

    time.sleep(1)
    return hocalar

#Selenium ile Gebze Teknik web sitesinden veri cekme
def gtu_scrape() -> list:
    print(" -> GTÜ taranıyor (Selenium ile)...")
    url = "https://www.gtu.edu.tr/kategori/98/12/display.aspx"
    hocalar = []
    driver = None

    try:
        options = Options()
        options.add_argument("--headless=new") # Pencere açmadan arka planda çalışır
        driver = webdriver.Chrome(options=options) #chrome tarayiciyi acar
        driver.get(url) #belirtilen url'yi acar

        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CLASS_NAME, "details")) #details etikete sahip elemani bekler
        )

        soup = BeautifulSoup(driver.page_source, "html.parser") #html yapisini okur
        for detay in soup.find_all("div", class_="details"): #details etiketlerini bulur
            isim_el = detay.find("div", class_="name") #name etketelerini bulur
            if not isim_el:
                continue

            unvan, isim = unvan_ve_isim_ayir(isim_el.get_text(" ", strip=True)) #unvan ve isim ayirir
            if isim:
                hocalar.append({
                    "name": isim,
                    "title": unvan_temizle(unvan),
                    "university": "Gebze Technical University",
                    "department": "Bilgisayar Mühendisliği",
                    "topics": []
                })

        print(f"    [✓] GTÜ: {len(hocalar)} akademisyen bulundu")
    except Exception as e:
        print(f"    [!] GTÜ hatası: {e}")
    finally:
        if driver:
            driver.quit()

    return hocalar

#Selenium ile Yıldız Teknik web sitesinden veri cekme
def ytu_scrape() -> list:
    print(" -> YTÜ taranıyor (Selenium ile)...")
    url = "https://ce.yildiz.edu.tr/genel-sayfa/tr/6101bdc16e7d0a23894f3bf2/akademik-personel"
    hocalar = []
    driver = None

    try:
        options = Options()
        options.add_argument("--headless=new") # Pencere açmadan arka planda çalışır
        driver = webdriver.Chrome(options=options) #chrome tarayiciyi acar
        driver.get(url) #belirtilen url'yi acar

        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CLASS_NAME, "article-content")) #article-content etiketine sahip elemani bekler
        )

        soup = BeautifulSoup(driver.page_source, "html.parser") #html yapisini okur
        for bolum in soup.find_all("section", class_="article-content"): #article-content etiketlerini bulur
            span = bolum.find("span", style=lambda s: s and "20px" in s) #span etiketlerini bulur
            if not span:
                continue

            unvan, isim = unvan_ve_isim_ayir(span.get_text(" ", strip=True)) #unvan ve isim ayirir
            if isim:
                hocalar.append({
                    "name": isim,
                    "title": unvan_temizle(unvan),
                    "university": "Yildiz Technical University",
                    "department": "Bilgisayar Mühendisliği",
                    "topics": []
                })

        print(f"    [✓] YTÜ: {len(hocalar)} akademisyen bulundu")
    except Exception as e:
        print(f"    [!] YTÜ hatası: {e}")
    finally:
        if driver:
            driver.quit()

    return hocalar

def tum_verileri_cek() -> list:
    #Tüm universitelerin scraping fonksiyonlarını cagirir, sonuclari birlestirip doner.

    print("[*] Web scraping başlatıldı...\n")
    tum_hocalar = []

    tum_hocalar += odtu_scrape()
    tum_hocalar += itu_scrape()
    tum_hocalar += bogazici_scrape()
    tum_hocalar += btu_scrape()
    tum_hocalar += uludag_scrape()
    tum_hocalar += marmara_scrape()
    tum_hocalar += tobb_etu_scrape()
    tum_hocalar += gtu_scrape()
    tum_hocalar += ytu_scrape()

    print(f"\n[✓] Toplam {len(tum_hocalar)} akademisyen çekildi.")
    return tum_hocalar


def json_kaydet(veri: list, dosya_yolu: str = "data/web_scraped.json"): #cekilen veriler json olarak kaydedilir
    os.makedirs("data", exist_ok=True)
    with open(dosya_yolu, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
    print(f"[✓] Kaydedildi: {dosya_yolu}")


if __name__ == "__main__":
    veri = tum_verileri_cek()
    json_kaydet(veri)

    # İlk 3 sonucu ekrana yazdır (kontrol için)
    print("\n--- Örnek Kayıtlar ---")
    for h in veri[:3]:
        print(f"  {h['title']} {h['name']} | {h['university']}")
