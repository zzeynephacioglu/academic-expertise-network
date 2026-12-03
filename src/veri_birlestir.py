import csv
import json
from collections import Counter
from pathlib import Path

# Dosya yolları 
BASE_DIR = Path(__file__).resolve().parent.parent #calistirildiginda dogru dosya yolunu bulur
WEB_DOSYASI = BASE_DIR / "data" / "web_scraped_zengin.json" #webten cekilen veri dosyasi 
OPENALEX_DOSYASI = BASE_DIR / "data" / "openalex_verisi.json" #openalex'ten gelen veri dosyasi
CIKTI_JSON = BASE_DIR / "data" / "academics.json" #birlestirilmis veri dosyasi (json formati)
CIKTI_CSV = BASE_DIR / "data" / "academics.csv" #birlestirilmis veri dosyasi (csv formati)

# 39 üniversitenin İngilizce -> Türkçe karşılıkları
UNIVERSITE_TR = {
    "Akdeniz University": "Akdeniz Üniversitesi",
    "Anadolu University": "Anadolu Üniversitesi",
    "Ankara University": "Ankara Üniversitesi",
    "Ataturk University": "Atatürk Üniversitesi",
    "Atilim University": "Atılım Üniversitesi",
    "Bahcesehir University": "Bahçeşehir Üniversitesi",
    "Baskent University": "Başkent Üniversitesi",
    "Bilkent University": "Bilkent Üniversitesi",
    "Bogazici University": "Boğaziçi Üniversitesi",
    "Bursa Technical University": "Bursa Teknik Üniversitesi",
    "Bursa Uludag University": "Bursa Uludağ Üniversitesi",
    "Cankaya University": "Çankaya Üniversitesi",
    "Cukurova University": "Çukurova Üniversitesi",
    "Dokuz Eylul University": "Dokuz Eylül Üniversitesi",
    "Ege University": "Ege Üniversitesi",
    "Erciyes University": "Erciyes Üniversitesi",
    "Eskisehir Osmangazi University": "Eskişehir Osmangazi Üniversitesi",
    "Firat University": "Fırat Üniversitesi",
    "Gazi University": "Gazi Üniversitesi",
    "Gebze Technical University": "Gebze Teknik Üniversitesi",
    "Hacettepe University": "Hacettepe Üniversitesi",
    "Inonu University": "İnönü Üniversitesi",
    "Istanbul Technical University": "İstanbul Teknik Üniversitesi",
    "Izmir Institute of Technology": "İzmir Yüksek Teknoloji Enstitüsü",
    "Kadir Has University": "Kadir Has Üniversitesi",
    "Karadeniz Technical University": "Karadeniz Teknik Üniversitesi",
    "Koc University": "Koç Üniversitesi",
    "Kocaeli University": "Kocaeli Üniversitesi",
    "Marmara University": "Marmara Üniversitesi",
    "Middle East Technical University": "Orta Doğu Teknik Üniversitesi",
    "Mugla Sitki Kocman University": "Muğla Sıtkı Koçman Üniversitesi",
    "Ozyegin University": "Özyeğin Üniversitesi",
    "Pamukkale University": "Pamukkale Üniversitesi",
    "Sabanci University": "Sabancı Üniversitesi",
    "Sakarya University": "Sakarya Üniversitesi",
    "Selcuk University": "Selçuk Üniversitesi",
    "TOBB University of Economics and Technology": "TOBB Ekonomi ve Teknoloji Üniversitesi",
    "Trakya University": "Trakya Üniversitesi",
    "Yeditepe University": "Yeditepe Üniversitesi",
    "Yildiz Technical University": "Yıldız Teknik Üniversitesi",
}

# Türkçe çalışma alanları -> İngilizce ortak standart karşılıkları
KONU_TR_TO_EN = {
    "3b görme": "3D Computer Vision",
    "akıllı sistemler": "Intelligent Systems",
    "algoritma tasarımı ve analizi": "Algorithm Design and Analysis",
    "algoritmik oyun teorisi": "Algorithmic Game Theory",
    "anlamsal web ve bağlantılı veri": "Semantic Web",
    "araç ağları": "Vehicular Networks",
    "açıklanabilir yapay zekâ": "Explainable AI",
    "açıklanabilir yapay zeka": "Explainable AI",
    "ağ bilimi": "Network Science",
    "ağ oyunları": "Network Games",
    "ağ tasarımı": "Network Design",
    "ağ ve haberleşme güvenliği": "Network Security",
    "bilgisayar ağları": "Computer Networks",
    "bilgisayar grafikleri": "Computer Graphics",
    "bilgisayar görüşü": "Computer Vision",
    "bilgisayarla görü": "Computer Vision",
    "bilgisayarlı görme": "Computer Vision",
    "bilgisayarlı görü": "Computer Vision",
    "bilgisayar güvenliği": "Computer Security",
    "bilgisayar güvenliği ve risk yönetimi": "Computer Security",
    "güvenlik": "Computer Security",
    "bilgisayar mimarisi": "Computer Architecture",
    "yüksek başarımlı bilgisayar mimarileri": "Computer Architecture",
    "bilgisayar oyunlarında yapay zeka": "Game AI",
    "bilişsel hesaplama": "Cognitive Computing",
    "biometrik tanıma uygulamaları": "Biometrics",
    "biyometrik ve multimedya güvenliği": "Biometrics",
    "biyoinformatik": "Bioinformatics",
    "biyomedikal": "Biomedical Engineering",
    "biyomedikal teknolojileri ve tele-tıp": "Biomedical Engineering",
    "tıbbi aletler": "Biomedical Engineering",
    "biyomedikal sinyal işleme": "Biomedical Signal Processing",
    "biçimsel doğrulama": "Formal Verification",
    "blok şifreler": "Cryptography",
    "kaotik şifreleme": "Cryptography",
    "kriptografi": "Cryptography",
    "bulut bilişim": "Cloud Computing",
    "bulut güvenliği": "Cloud Security",
    "büyük dil modelleri": "Large Language Models",
    "büyük dil modelleri & otonom ajanlar": "Large Language Models",
    "büyük dil modelleri ve rag tabanlı sistemler": "Large Language Models",
    "büyük dil modelleri ve rag sistemleri": "Large Language Models",
    "büyük veri analitiği": "Big Data Analytics",
    "dayanıklılık ve güvenilirlilik": "Fault Tolerance and Reliability",
    "dağıtık hesaplama": "Parallel and Distributed Computing",
    "paralel dağıtık hesaplama": "Parallel and Distributed Computing",
    "dağıtık makine öğrenmesi": "Distributed Machine Learning",
    "derin öğrenme": "Deep Learning",
    "derin öğrenme ve görüntü işleme": "Deep Learning",
    "derin öğrenme ve makine öğrenmesi": "Deep Learning",
    "dijital sağlık": "Health Informatics",
    "sağlık bilişimi": "Health Informatics",
    "tıp bilişimi": "Health Informatics",
    "tıpta yapay zekâ": "Health Informatics",
    "klinik karar sistemleri": "Health Informatics",
    "donanım güvenliği": "Hardware Security",
    "donanım hızlandırma": "Hardware Acceleration",
    "hızlandırılmış hesaplama": "Hardware Acceleration",
    "doğal dil işleme": "Natural Language Processing",
    "durum makineleri": "Automata and State Machines",
    "ekonomik tasarım": "Mechanism Design",
    "endüstri 4.0": "Industry 4.0",
    "endüstriyel kontrol ve otomasyon": "Industry 4.0",
    "federe öğrenme": "Federated Learning",
    "finansal sistemler": "Financial AI",
    "finansal tahmin": "Financial AI",
    "finansal yapay zeka": "Financial AI",
    "finansta yapay zeka": "Financial AI",
    "gerçek zamanlı hesaplama": "Real-Time Computing",
    "geçici ağlar": "Ad Hoc Networks",
    "giyilebilir blişim": "Wearable Computing",
    "giyilebilir bilişim": "Wearable Computing",
    "gömülü sistemler": "Embedded Systems",
    "görüntü işleme": "Image Processing",
    "görüntü ve grafik sıkıştırma": "Image Processing",
    "sinyal/görüntü işleme": "Image Processing",
    "yüz görüntüsü işleme": "Image Processing",
    "güven": "Trust Management",
    "sanal ağlarda güven": "Trust Management",
    "güvenlik-kritik yazılım sistemleri": "Safety-Critical Systems",
    "güç tasarrufu": "Low-Power Computing",
    "hesaplamalı geometri": "Computational Geometry",
    "kablosuz coğrafi konum belirleme": "Wireless Communications",
    "kablosuz iletişim": "Wireless Communications",
    "konuşma tanıma": "Speech Recognition",
    "kooperatif oyun teorisi": "Game Theory",
    "oyun teorisi": "Game Theory",
    "makine öğrenme": "Machine Learning",
    "makine öğrenmesi": "Machine Learning",
    "uygulamalı makine öğrenmesi": "Machine Learning",
    "yapay öğrenme": "Machine Learning",
    "medikal görüntü analizi": "Medical Image Analysis",
    "tıbbi görüntü analizi": "Medical Image Analysis",
    "tıbbi görüntü işleme": "Medical Image Analysis",
    "mikroişlemciler": "Computer Hardware and VLSI",
    "çip üzerinde sistem": "Computer Hardware and VLSI",
    "tümleşik devre tasarımı": "Computer Hardware and VLSI",
    "nesnelerin interneti": "Internet of Things",
    "nesneye yönelik yazılım tasarımı": "Software Engineering",
    "yazılım mühendisliği": "Software Engineering",
    "yazılım sistem mühendisliği": "Software Engineering",
    "yazılım ve sistem tasarımı": "Software Engineering",
    "insan-merkezli yazılım sistem tasarımı": "Software Engineering",
    "optik ağlar": "Optical Networks",
    "optimizasyon algoritmaları": "Optimization Algorithms",
    "yakınsama algoritmaları": "Optimization Algorithms",
    "paralel hesaplama": "Parallel Computing",
    "pekistirmeli ögrenme": "Reinforcement Learning",
    "pekiştirmeli öğrenme": "Reinforcement Learning",
    "prosedürel üretim": "Procedural Generation",
    "robotik": "Robotics",
    "sensör ağları": "Sensor Networks",
    "siber güvenlik": "Cyber Security",
    "yapay zekâ sistemleri için siber güvenlik tasarımı": "Cyber Security",
    "sinyal işleme": "Signal Processing",
    "sosyal seçim kuramı": "Social Choice Theory",
    "tahminleme": "Predictive Modeling",
    "tarım bilişimi": "Agricultural Informatics",
    "uydu ağları": "Satellite Networks",
    "uç hesaplama": "Edge Computing",
    "uçta yapay zeka": "Edge Computing",
    "veri analizi": "Data Science",
    "veri bilimi": "Data Science",
    "veri mühendisliği": "Data Science",
    "veri yönetimi": "Data Science",
    "veri madenciliği": "Data Mining",
    "yazılım depolarının madenciliği": "Data Mining",
    "yapay sinir ağları": "Neural Networks",
    "yapay us": "Artificial Intelligence",
    "yapay zeka": "Artificial Intelligence",
    "yapay zekâ": "Artificial Intelligence",
    "yapay zeka destekli veri analizi ve modelleme": "Artificial Intelligence",
    "yapay zeka için yazılım mühendisliği": "Artificial Intelligence",
    "yazılım mühendisliği için yapay zeka": "Artificial Intelligence",
    "yaygın hesaplama": "Ubiquitous Computing",
    "yazılım kalitesinin ölçülmesi ve değerlendirilmesi": "Software Testing and Quality",
    "yazılım ürün teminatı": "Software Testing and Quality",
    "yazılım testi": "Software Testing and Quality",
    "yazılım testi ve doğrulama": "Software Testing and Quality",
    "yazılım tanımlı ağlar": "Software-Defined Networking",
    "zaman serileri": "Time Series Analysis",
    "zaman serisi analizi": "Time Series Analysis",
    "zaman serisi ve kestirimci bakım": "Time Series Analysis",
    "çizge sinir ağları": "Graph Neural Networks",
    "çizge teorisi": "Graph Theory",
    "çoklu güvenli hesaplama": "Secure Multi-Party Computation",
    "öneri sistemleri": "Recommender Systems",
    "örgü oluşturma": "Mesh Generation",
    "örüntü tanıma": "Pattern Recognition",
    "örüntü tanıma ve görüntü işleme": "Pattern Recognition",
    "üretici modeller": "Generative Models",
    "iha ağları": "UAV Networks",
    "insan bilgisayar etkileşimi": "Human-Computer Interaction",
}

#konulari turkce buyuk/kucuk harfi ingilizce standarda çevirir
def konu_normalize(konu: str) -> str:
    temiz = " ".join(konu.split())
    kucuk = temiz.replace("İ", "i").replace("I", "ı").lower()
    return KONU_TR_TO_EN.get(kucuk, temiz)

#verilen JSON dosyalarini okuyup listeye donusturmek icin
def json_oku(dosya_yolu: Path) -> list:
    with open(dosya_yolu, "r", encoding="utf-8") as f:
        return json.load(f)

    """
    Web ve OpenAlex verilerini birleştirir.
    Konusu boş olan kayıtları ve aynı (isim, üniversite) tekrarlarını eler.
    """
def verileri_birlestir(web_verisi: list, openalex_verisi: list) -> tuple[list, dict]:

    birlesik = []
    gorulenler = set()

    #gelen verilerin istatistigini tutar
    istatistik = {
        "web_giris": len(web_verisi),
        "openalex_giris": len(openalex_verisi),
        "konusuz_elenen": 0,
        "tekrar_elenen": 0,
    }

    # Once web verisini ceker cakisma olursa gercek unvanin korunmasi icin
    for kayit in web_verisi + openalex_verisi:
        isim = " ".join(kayit.get("name", "").split())
        unvan = " ".join(kayit.get("title", "").split()) or "Dr."
        universite = " ".join(kayit.get("university", "").split())
        universite = UNIVERSITE_TR.get(universite, universite)
        bolum = " ".join(kayit.get("department", "").split()) or "Bilgisayar Mühendisliği"

        # Bos konulari ve ayni hocadaki konu tekrarlarini temizle
        ham_konular = kayit.get("topics", [])
        konular = list(dict.fromkeys(konu_normalize(k) for k in ham_konular if isinstance(k, str) and k.strip()))

         # 1) Ad, üniversite veya konu eksikse ele
        if not isim or not universite or not konular:
            istatistik["konusuz_elenen"] += 1
            continue

        # 2) Tekrar (duplicate) kontrolü
        anahtar = (isim.lower(), universite.lower())
        if anahtar in gorulenler:
            istatistik["tekrar_elenen"] += 1
            continue
        gorulenler.add(anahtar)

        #birlestirilenler
        birlesik.append({
            "name": isim,
            "title": unvan,
            "university": universite,
            "department": bolum,
            "topics": konular,
        })

    return birlesik, istatistik

#birlesen verileri json formatinda kaydeder
def json_kaydet(veriler: list, dosya_yolu: Path):
    with open(dosya_yolu, "w", encoding="utf-8") as f:
        json.dump(veriler, f, ensure_ascii=False, indent=2)

#birlesen verileri csv formatinda kaydeder
def csv_kaydet(veriler: list, dosya_yolu: Path):
    alanlar = ["name", "title", "university", "department", "topics"]
    with open(dosya_yolu, "w", encoding="utf-8", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=alanlar) #fieldnames=alanlar -> CSV dosyasının sütun başlıkları
        yazici.writeheader() #sutun basliklarini yazar
        for hoca in veriler:
            yazici.writerow({ #her hoca icin bir satir yazar
                "name": hoca["name"],
                "title": hoca["title"],
                "university": hoca["university"],
                "department": hoca["department"],
                "topics": ";".join(hoca["topics"]),
            })

#birlestirme sonrasi olusan verilerin detayli ozetini yazdirir
def ozet_yazdir(veriler: list, istatistik: dict):
    universiteler = set(h["university"] for h in veriler) #universiteleri set'e ekler
    konu_sayaci = Counter(k for h in veriler for k in h["topics"]) #konulari sayar

    print("\n" + "=" * 55)
    print(" --- VERİ BİRLEŞTİRME ÖZETİ ---")
    print("=" * 55)
    print(f"Web scraping girişi       : {istatistik['web_giris']}")
    print(f"OpenAlex girişi           : {istatistik['openalex_giris']}")
    print(f"Konusuz/eksik elenen      : {istatistik['konusuz_elenen']}")
    print(f"Tekrar (duplicate) elenen : {istatistik['tekrar_elenen']}")
    print("-" * 55)
    print(f"FINAL Akademisyen Sayısı  : {len(veriler)}")
    print(f"FINAL Üniversite Sayısı   : {len(universiteler)}")
    print(f"Benzersiz Konu Sayısı     : {len(konu_sayaci)}")
    print("\n--- En Sık Geçen 20 Konu ---")
    for konu, sayi in konu_sayaci.most_common(20):
        print(f"  {sayi:3d}x  {konu}")

def main():
    web_verisi = json_oku(WEB_DOSYASI) #web'ten cekilenleri okur
    openalex_verisi = json_oku(OPENALEX_DOSYASI) #openalex'ten ceklenleri okur

    birlesik, istatistik = verileri_birlestir(web_verisi, openalex_verisi)

    json_kaydet(birlesik, CIKTI_JSON) #birlesen verileri json formatinda kaydeder
    csv_kaydet(birlesik, CIKTI_CSV) #birlesen verileri csv formatinde kaydeder
    ozet_yazdir(birlesik, istatistik) #birlesim sonrasi verilerin detayli ozetini yazdirir

    print(f"\n[✓] Kaydedildi: {CIKTI_JSON}")
    print(f"[✓] Kaydedildi: {CIKTI_CSV}")

#calistirildiginda main fonksiyonunu cagirir
if __name__ == "__main__":
    main()