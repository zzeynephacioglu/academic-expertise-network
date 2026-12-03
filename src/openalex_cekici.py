import os
import json
import requests
import time

def guvenli_istek(url: str, params: dict, headers: dict, max_deneme: int = 5) -> dict | None:
    #429 rate limit gelince otomatik bekleyip tekrar denemesi icin
    #max_deneme kez başarısız olursa None döner.
    
    for deneme in range(1, max_deneme + 1):
        cevap = requests.get(url, params=params, headers=headers, timeout=15) #istek atar, 15sn gelmezse hata verir
        if cevap.status_code == 200: #basarili yanit 
            return cevap.json()
        elif cevap.status_code == 429: #limit asimi
            bekleme = 10 * deneme  # cok fazla istek atildiginda bekleme suresi 10s, 20s, 30s... şeklinde artar
            print(f"    [~] Rate limit (429). {bekleme}s bekleniyor... ({deneme}/{max_deneme})")
            time.sleep(bekleme)
        else: #diger hatalarda hatayi dondurur
            print(f"    [!] API hatası: {cevap.status_code}")
            return None
    print(f"    [✗] {max_deneme} denemeden sonra başarısız olundu, geçiliyor.") 
    return None

#Projede istenilen taranacak universiteler
HEDEF_UNİVERSİTELER = [
    "Middle East Technical University",
    "Bilkent University",
    "Istanbul Technical University",
    "Bogazici University",
    "Hacettepe University",
    "Koc University",
    "Sabanci University",
    "Ege University",
    "Dokuz Eylul University",
    "Gazi University",
    "Yildiz Technical University",
    "Marmara University",
    "Bursa Technical University",
    "Sakarya University",
    "Ataturk University",
    "Selcuk University",
    "Izmir Institute of Technology",
    "Gebze Technical University",
    "Ozyegin University",
    "TOBB University of Economics and Technology",
    "Atilim University",
    "Baskent University",
    "Cankaya University",
    "Karadeniz Technical University",
    "Erciyes University",
    "Pamukkale University",
    "Akdeniz University",
    "Firat University",
    "Inonu University",
    "Kocaeli University",
    "Trakya University",
    "Eskisehir Osmangazi University",
    "Anadolu University",
    "Cukurova University",
    "Yeditepe University",
    "Bahcesehir University",
    "Kadir Has University",
    "Ankara University",
    "Mugla Sitki Kocman University",
    "Bursa Uludag University",
]

#Web'den cekilen universiteler
WEB_CEKILENLER = {
    "Middle East Technical University",
    "Istanbul Technical University",
    "Bogazici University",
    "Yildiz Technical University",
    "Marmara University",
    "Bursa Technical University",
    "Gebze Technical University",
    "TOBB University of Economics and Technology",
    "Bursa Uludag University",
}

def unvan_cikar(yazar: dict) -> str:
    #OpenAlex yazar verisinden 'hint' alanı ve isim içindeki kısaltmalar kullanılarak uygun akademik unvanı çıkarır.

    hint = yazar.get("hint", "") or ""
    isim = yazar.get("display_name", "") or ""
    metin = (hint + " " + isim).lower()

    #Metin icindeki unvanları kontrol icin
    if "prof" in metin:
        return "Prof. Dr."
    if "assoc" in metin or "doç" in metin:
        return "Doç. Dr."
    if "asst" in metin or "yrd" in metin or "assist" in metin:
        return "Yrd. Doç. Dr."
    if "dr" in metin:
        return "Dr."
    
    # ipucu yoksa yazar sayısına bakarak tahmin et
    yayin_sayisi = yazar.get("works_count", 0) 
    if yayin_sayisi >= 50: #50 yayından fazla ise profesör
        return "Prof. Dr."
    if yayin_sayisi >= 20: #20 yayından fazla ise doçent
        return "Doç. Dr."
    return "Dr."

#CS ile ilgili olmayan alanlar(konu basliklari icin)
ELENECEK = {
    "computer science", "mathematics", "engineering",
    "physics", "psychology", "philosophy", "geography"
}

#Universite adından Turkiye'deki OpenAlex kurum ID'sini bulmak icin.
def kurum_id_bul(universite: str, headers: dict) -> str | None:
    
    url = "https://api.openalex.org/institutions"
    params = {
        "search": universite,
        "filter": "country_code:TR",
        "per-page": 1
    }
    veri = guvenli_istek(url, params, headers) #api istegi
    if veri and veri.get("results"): #veriyi kontrol et
        return veri["results"][0]["id"].split("/")[-1] #id'yi al
    return None

#cekilen verilerin dogrulugu amaci ile yapilan kontrol
def gercek_kurum_uyesi_mi(yazar: dict, kurum_id: str) -> bool:
    """
    Yazarın bu üniversitede en az 3 farklı yılda ve 2020 veya sonrasında yayını var mı kontrol eder.
    Tek seferlik misafir/ortak yazarları eler.
    """
    for aff in yazar.get("affiliations", []): #yazarin kurum blgilerini alır
        if aff.get("institution", {}).get("id", "").endswith(kurum_id): #kurum id'si kontrol edilir
            yillar = aff.get("years", []) #yazarin yayin yillarini alır
            if len(yillar) >= 3 and max(yillar) >= 2020: #yazarin 3 yildan fazla ve 2020 sonrasi yayini var mi diye kontrol eder
                return True
    return False

#CS disi alanlari belirtir(akademisyenler icin)
CS_DISI_KELIMELER = {
    "education", "educational", "e-learning", "online learning", "tutoring",
    "pedagogy", "classroom", "teaching", "psychiatry", "psychology",
    "mental health", "neuroscience", "medicine", "medical", "clinical",
    "nursing", "hospital", "tourism", "marketing", "accounting",
    "finance", "economics", "agriculture", "dentistry", "pharmacy",
}

#cekilen verilerin dogrulugu amaci ile yapilan kontrol
def cs_mi(yazar: dict) -> bool:
    """
    İlk 3 konudan en az 2'si Computer Science alanında olmalı
    VE hiçbirinde CS dışı (Eğitim/Psikoloji/Tıp vb.) ifade geçmemeli.
    """
    ilk_konular = yazar.get("topics", [])[:3] #yazarin en fazla ilk 3 konusunu alir
    if not ilk_konular:
        return False

    # listedeki herhangi bir kelime geçiyorsa ele 
    for t in ilk_konular:
        ad = t.get("display_name", "").lower() #konunun adini alir
        if any(yasak in ad for yasak in CS_DISI_KELIMELER): #konu listede varsa
            return False #ele

    #CS ile ilgili konularin sayisini alir
    cs_sayisi = sum(
        1 for t in ilk_konular
        if t.get("field", {}).get("display_name") == "Computer Science"
    )
    return cs_sayisi >= 2

#Yazarın Computer Science alanındaki en fazla 5 konusunu çeker.
def konulari_cek(yazar: dict) -> list:
    konular = [
        t["display_name"] #konu adini alir
        for t in yazar.get("topics", []) #yazarin konularini alir
        if t.get("display_name") #konu adini kontrol eder
        and t.get("field", {}).get("display_name") == "Computer Science" #konu CS konularından ise alir
        and t["display_name"].lower() not in ELENECEK #konu CS disi alan ise eler
    ][:5] #en fazla 5 konuyu alir

    # Yedek: eğer topics boşsa eski x_concepts alanına bak
    if not konular:
        konular = [
            c["display_name"]
            for c in yazar.get("x_concepts", [])
            if 1 <= c.get("level", 0) <= 2
            and c.get("display_name", "").lower() not in ELENECEK
        ][:5]
    return konular

#OpenAlex'ten kalan universite verilerini ceker
def openalex_veri_cek():
    print("[*] OpenAlex API üzerinden kalan üniversitelerin CS akademisyenleri toplanıyor...")
    tum_akademisyenler = []

    url = "https://api.openalex.org/authors"
    headers = { #istek kimliklendirme
        "User-Agent": "BTU-Akademik-Graf/1.0 (mailto:23360859087@btu.edu.tr)"
    }

    for universite in HEDEF_UNİVERSİTELER:
        universite = universite.strip()

        # Web ile çekilen 9 üniversiteyi döngü icinde atliyoruz
        if universite in WEB_CEKILENLER:
            continue

        print(f" -> {universite} taranıyor...")

        # 1. Adım: Üniversitenin OpenAlex ID'sini bul
        kurum_id = kurum_id_bul(universite, headers)
        if not kurum_id:
            print(f"    [!] {universite} için kurum ID bulunamadı.")
            continue

        # 2. Adım: Bu kurumdaki Computer Science (field.id:17) akademisyenlerini çek
        parametreler = {
            "filter": f"last_known_institutions.id:{kurum_id},topics.field.id:17", #kurum id'sine gore filtrele
            "per-page": 25,  # Elemeden sonra ~8-10 saf CS hocası kalması için
            "sort": "works_count:desc" #yayin sayisina gore buyukten kucuge siralama
        }

        try:
            veri = guvenli_istek(url, parametreler, headers) #api istegi
            if veri is not None:
                bulunan = 0
                for yazar in veri.get("results", []):
                    isim = yazar.get("display_name", "").strip()

                    if not gercek_kurum_uyesi_mi(yazar, kurum_id):
                        continue

                    if not cs_mi(yazar):
                        continue

                    temiz_konular = konulari_cek(yazar)
                    unvan = unvan_cikar(yazar)

                    if isim and temiz_konular: #isim ve konu var ise eklenecek
                        tum_akademisyenler.append({
                            "name": isim,
                            "title": unvan,
                            "university": universite,
                            "department": "Bilgisayar Mühendisliği",
                            "topics": temiz_konular
                        })
                        bulunan += 1

                if bulunan == 0:
                    print(f"    [!] {universite} için CS akademisyeni bulunamadı.")
                else:
                    print(f"    [✓] {bulunan} CS akademisyeni eklendi.")

            time.sleep(0.5) #api istegi icin bekleme suresi

        except Exception as e:
            print(f"    [!] {universite} çekilirken bağlantı hatası oluştu: {e}")

    os.makedirs("data", exist_ok=True) #veri klasoru yoksa olusturur
    cikti_yolu = os.path.join("data", "openalex_verisi.json") #veri dosyasinin yolunu belirler

    with open(cikti_yolu, "w", encoding="utf-8") as f: #veri dosyasini yazar
        json.dump(tum_akademisyenler, f, ensure_ascii=False, indent=2) #json formatlarina uygun olarak yazmak icin

    print(f"\n[✓] İŞLEM TAMAMLANDI! Toplam {len(tum_akademisyenler)} akademisyen '{cikti_yolu}' dosyasına kaydedildi.")
    return tum_akademisyenler

if __name__ == "__main__": #program baslatildiginda calismasi icin
    openalex_veri_cek()