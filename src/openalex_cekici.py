import os
import json
import requests
import time

#Projede istenilen en az 30 univeriste tarama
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
    "Selcuk University ",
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

def openalex_veri_cek():
    print("[*] OpenAlex API üzerinden akademisyten verileri toplanıyor...")
    tum_akademisyenler = []

    #OpenAlex API adresi
    url = "https://api.openalex.org/authors"
    
    #OpenAlex API kimlik dogrulama
    headers = {
    "User-Agent": "BTU-Akademik-Graf/1.0 (mailto:23360859087@btu.edu.tr)"
}


    for universite in HEDEF_UNİVERSİTELER:
        print(f" -> {universite} taranıyor...")
        parametreler = {
            "filter": f"affiliations.institution.display_name.search:{universite}",
            "per-page": 10} #basta her unıveristeden 10 hoca cekmek ıcın
        
        try:
            cevap = requests.get(url, params=parametreler, headers=headers, timeout=10)
            if cevap.status_code == 200:
                veri = cevap.json()
                for yazar in veri.get("results", []):
                    isim = yazar.get("display_name", "").strip()
                    
                    # OpenAlex'teki x_concepts yazarın araştırma konularını verir (level 0 ve 1 temel alanlar)
                    ham_konular = [c.get("display_name") for c in yazar.get("x_concepts", []) if c.get("level", 0) <= 2]
                    
                    # En fazla 5 anahtar kelime alalım ve boş olanları eleyelim
                    temiz_konular = [k for k in ham_konular if k][:5]
                    
                    if isim and temiz_konular:
                        tum_akademisyenler.append({
                            "name": isim,
                            "title": "Dr.",
                            "university": universite,
                            "topics": temiz_konular
                        })
            else:
                print(f"    [!] {universite} için sonuç bulunamadı.")   
            # API'yi yormamak için kısa bir bekleme
            time.sleep(0.3)

        except Exception as e:
            print(f"    [!] {universite} çekilirken bağlantı hatası oluştu: {e}")
    
    # data klasörünü otomatik oluştur
    os.makedirs("data", exist_ok=True)
    cikti_yolu = os.path.join("data", "academics.json")
    
    # JSON dosyasına yazma
    with open(cikti_yolu, "w", encoding="utf-8") as f:
        json.dump(tum_akademisyenler, f, ensure_ascii=False, indent=2)
    print(f"\n[✓] İŞLEM TAMAMLANDI! Toplam {len(tum_akademisyenler)} akademisyen verisi '{cikti_yolu}' dosyasına kaydedildi.")
    return tum_akademisyenler

if __name__ == "__main__":
    openalex_veri_cek()