import re #metinlerin içinden \b ile kavram aramak için kullanılır

from veri_yukleme import VeriYukleyici, normalize_konu #Akademisyenin veya konu adını standart bir hale çevirmek için çağırılıyor

HIYERARSI = {
    #Çalışma alanlarının üst-alt ilişkisini tutan sabit
    "Artificial Intelligence": [
        "Machine Learning", "Computer Vision", "Natural Language Processing",
        "Robotics", "Explainable AI", "Intelligent Systems", "Game AI",
        "AI-based Problem Solving and Planning", "Robot Manipulation and Learning",
    ],
    "Machine Learning": [
        "Deep Learning", "Data Mining", "Reinforcement Learning",
        "Federated Learning", "Pattern Recognition", "Distributed Machine Learning",
        "Topic Modeling",
    ],
    "Deep Learning": [
        "Computer Vision", "Natural Language Processing", "Large Language Models",
        "Graph Neural Networks", "Neural Networks", "Generative Models",
    ],
    "Computer Vision": [
        "Image Processing", "3D Computer Vision", "Medical Image Analysis",
        "Pattern Recognition", "Image Enhancement", "Video Analysis",
    ],
    "Data Science": [
        "Machine Learning", "Data Mining", "Big Data Analytics",
        "Recommender Systems", "Information Retrieval", "Sentiment Analysis",
        "Database Systems",
    ],
    "Cyber Security": [
        "Computer Security", "Network Security", "Cryptography",
        "Cloud Security", "Hardware Security",
    ],
    "Computer Networks": [
        "Internet of Things", "Cloud Computing", "Edge Computing",
        "Wireless Communications", "Software-Defined Networking",
        "Wireless Sensor Networks", "Sensor Networks", "Mobile Ad Hoc Networks",
    ],
    "Software Engineering": [
        "Software Testing and Quality", "Formal Verification",
        "Human-Computer Interaction", "Service-Oriented Architecture",
    ],
    "Algorithms and Optimization": [
        "Optimization Algorithms", "Parallel Computing", "Embedded Systems",
        "Matrix Theory and Algorithms", "Data Compression",
    ],
}


def tr_kucuk(metin: str) -> str:
    # metnin baş ve sondaki boşlukları siler, Türkçe karakterleri bozmadan (İ,ı) küçük harfe çevirir.
    return metin.strip().replace("İ", "i").replace("I", "ı").lower()


HIYERARSI_KUCUK = {tr_kucuk(ust): altlar for ust, altlar in HIYERARSI.items()} #HIYERARSI ve tr_kucuk'u eşleyen dictionary
GERCEK_ADLAR = {tr_kucuk(ust): ust for ust in HIYERARSI} # Eski haline döndürür.
for _altlar in HIYERARSI.values():
    #_altlar: her üst alanın alt konu listesi, _alt: tek bir alt konu adıdır
    for _alt in _altlar:
        GERCEK_ADLAR[tr_kucuk(_alt)] = _alt


def iliskili_alanlari_bul(alan: str, kardes_konular_dahil: bool = False) -> set:
    # verilen bir alan için hiyerarşideki ilişki alanları
    alan_norm = normalize_konu(alan) #normalize edilmiş konu
    alan_kucuk = tr_kucuk(alan_norm) # alan_norm'un tr_kucuk hali
    bulunan = {GERCEK_ADLAR.get(alan_kucuk, alan_norm)} #ilişkide bulunan alanların toplandığı kümedir.

    # Alt alanlar
    if alan_kucuk in HIYERARSI_KUCUK:
        #alan_kucuk keyse 1.seviye alt alanları bulunan kümesine ekler,o alt alan da dictionaryde keyse 2.seviye alt alanlarını topluca bulunana ekler.
        for birinci_seviye_altlar in HIYERARSI_KUCUK[alan_kucuk]:
            bulunan.add(birinci_seviye_altlar)
            alt_kucuk = tr_kucuk(birinci_seviye_altlar)
            if alt_kucuk in HIYERARSI_KUCUK:
                ikinci_seviye_altlar = HIYERARSI_KUCUK[alt_kucuk]
                bulunan.update(ikinci_seviye_altlar)

    # Üst alanlar
    birinci_ustler = [] #alan_kucuk içeren doğrudan üst alanları
    for ust, altlar in HIYERARSI.items():
        # HIYERARSI içindeki tüm üst-alt çiftlerini dolaşıp alan_kucuk içerenlerin üst alanlarını bulur
        if any(tr_kucuk(alt) == alan_kucuk for alt in altlar):
            #altlar listesindeki elemanlardan en az biri alan_kucuk ile eşleşecek mi
            bulunan.add(ust)
            birinci_ustler.append(tr_kucuk(ust))
            if kardes_konular_dahil:
                # kardes_konular_dahil true'ysa üst alanın alt alanlarını da ekler.
                bulunan.update(altlar)

    for ust_kucuk in birinci_ustler:
        # birinci_ustlerdeki her ust_kucuk için HIYERARSI'yi tekrar kontrol eder ve alt alan olarak içeren daha üst(üst2) alanları bulunana ekler.
        for ust2, altlar2 in HIYERARSI.items():
            if any(tr_kucuk(alt) == ust_kucuk for alt in altlar2):
                bulunan.add(ust2)

    return bulunan

def _kavram_geciyor_mu(kavram: str, uzun_konu: str) -> bool:
    #Modüle özgü dahili bir yardımcıdır.
    #Kısa bir kavramın daha uzun bir kavramın içinde geçip geçmediğini kontrol eder.
    if len(kavram) < 4:
        return kavram == uzun_konu
    return re.search(rf"\b{re.escape(kavram)}\b", uzun_konu) is not None
    '''re, düzenli ifadeler modülünün foonksiyonudur.
    re.search, verilen değeri metin içinde baştan sona tarar, ilk eşleşeni bulur.
    re.escape, bir metin içindeki tüm özel regex karakterlerinin önüne eğik çizgi ekleyerek onları anlamı olmayan karakterlere dönüştürür'''

def danisman_oner(akademisyenler: list, ilgi_alanlari: list, universite: str = "") -> list:
    '''
    Öğrencinin ilgi_alanlari'na bağlı akademisyenleri listeler
    tam eşleşme: +1.0
    kavram içerme: +0.75
    üst-alt hiyerarşisi: +0.5
    kardeş alan: +0.25
    değerlerine göre sıralayıp en yüksek puanlı ilk 10 akademisyeni sıralar.
    '''
    hedef_alanlar = {tr_kucuk(normalize_konu(i)) for i in ilgi_alanlari if i.strip()}
    ust_alt_alanlar = set()
    kardes_alanlar = set()

    for i in hedef_alanlar:
        ust_alt_alanlar.update(tr_kucuk(j) for j in iliskili_alanlari_bul(i, kardes_konular_dahil=False))
        kardes_alanlar.update(tr_kucuk(j) for j in iliskili_alanlari_bul(i, kardes_konular_dahil=True))

    ust_alt_alanlar -= hedef_alanlar
    kardes_alanlar -= (hedef_alanlar | ust_alt_alanlar)

    uni_filtre = tr_kucuk(universite) if universite else ""
    oneriler = [] #puanları 0 olmayan akademisyen nesnesi

    for ak_nesnesi in akademisyenler:
        if uni_filtre and uni_filtre not in tr_kucuk(ak_nesnesi.universite):
            continue

        tam_eslesen = []
        hiy_eslesen = []
        puan = 0.0

        for konu in ak_nesnesi.konular:
            konu_kucuk = tr_kucuk(konu)
            if not konu_kucuk:
                continue

            if konu_kucuk in hedef_alanlar:
                tam_eslesen.append(konu)
                puan += 1.0
            elif any(_kavram_geciyor_mu(k, konu_kucuk) for k in hedef_alanlar):
                hiy_eslesen.append(f"{konu} (içeriyor)")
                puan += 0.75
            elif konu_kucuk in ust_alt_alanlar or any(_kavram_geciyor_mu(m, konu_kucuk) for m in ust_alt_alanlar):
                hiy_eslesen.append(konu)
                puan += 0.5
            elif konu_kucuk in kardes_alanlar or any(_kavram_geciyor_mu(n, konu_kucuk) for n in kardes_alanlar):
                hiy_eslesen.append(f"{konu} (kardeş)")
                puan += 0.25

        if puan > 0:
            oneriler.append((
                round(puan, 2), # ondalık kaymaların temizlemek için 2 basamağa yuvarladık
                f"{ak_nesnesi.baslik} {ak_nesnesi.ad}",
                ak_nesnesi.universite,
                sorted(set(tam_eslesen)),
                sorted(set(hiy_eslesen)),
            ))

    oneriler.sort(key=lambda x: (-x[0], x[1])) #puana göre büyükten küçüğe azalan sırayla sıralar
    return oneriler[:10]

if __name__ == "__main__":
    # TEST
    print("\nİlişkili alanlar kümesi (ml):", sorted(iliskili_alanlari_bul("ml")))

    hocalar = VeriYukleyici().dosya_oku("../data/academics.json")
    oneriler = danisman_oner(hocalar, ["Machine Learning"])
    print("\n       Danışman Önerileri (Machine Learning)\n")
    for puan, ad, uni, tam, hiy in oneriler[:5]:
        print(f"-> {ad} ({uni}), Puan: {puan}, Doğrudan eşleşen konular: {tam}, İlişkili/kardeş konular: {hiy}")
        print("\n")