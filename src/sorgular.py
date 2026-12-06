"""
sorgular_universite.py
Algoritmalar 2. bolum: sorgu 6-10
  6. Universitelerin guclu oldugu alanlar
  7.Benzer universiteler
  8.Universiteler arasi isbirligi onerisi
  9.Nadir alanlar
 10.Danisman onerisi
"""

from itertools import combinations
from algoritmalar import isim_bul
from graf_olusturucu import jaccard

# 6. Üniversitelerin güçlü olduğu alanlar

# Kullanıcının yazdığı üniversite adını grafta bulur.
def universitelerin_guclu_alanlari(graf_ua, universite:str, adet: int = 5):
    gercek_ad= isim_bul(graf_ua, universite,"universite")
    if gercek_ad is None:
        return None
    alanlar = list(graf_ua.komsular(gercek_ad).items()) # Üniversitenin alanları komşularıdır
                                                        # ve kenar ağırlığı o alanda çalışan akademisyen sayısıdır.
    alanlar.sort(key=lambda cift: (-cift[1],cift[0]))
    return alanlar[:adet]
# Tek bir üniversite yerine hepsi için aynı hesabı yapar.
def tum_universitelerin_guclu_alanlari(graf_ua, adet: int = 5) -> dict:
    sonuc = {}
    for universite in sorted(graf_ua.tipe_gore_dugumler("universite")):
        # tipe_gore_dugumler("universite") ile sadece üniversite düğümlerini alır (alanları değil), alfabetik dolaşır.
        sonuc[universite] = universitelerin_guclu_alanlari(graf_ua, universite, adet)
    return sonuc

# 7. Benzer üniversiteler

# Her üniversitenin alan profilini çıkarır. O üniversitedeki alanlar.
def benzer_universiteler(graf_ua, adet: int = 5) -> list:
    profiller = {}
    for universite in graf_ua.tipe_gore_dugumler("universite"):
        profiller[universite] = set(graf_ua.komsular(universite)) # set anahtarları yani sadece alan adlarını kümeye çevirir.

    ciftler = []
    for uni1, uni2 in combinations(sorted(profiller), 2): # Tüm üniversite çiftlerini üretir.
        skor = jaccard(profiller[uni1], profiller[uni2])  # Her çift için jaccard benzerliği
        if skor > 0:
            ciftler.append((uni1, uni2, skor))

    ciftler.sort(key=lambda c: (-c[2], c[0], c[1])) # En yüksek skor başta olacak şekilde sıralar 
    return ciftler[:adet]

# 8. İşbirliği Önerisi 

def isbirligi_onerileri(graf_benzerlik, akademikler: list, adet: int = 10) -> list:
    # {"Ahmet Kaya": "Bursa Teknik Üniversitesi", ...} gibi bir "akademisyen → üniversite" tablosu kurar. 
    universite_of = {a.ad: a.universite for a in akademikler}

    oneriler = []
    for ad1, ad2, skor in graf_benzerlik.kenarlar(): # Her kenarı bir kez (akademisyen1, akademisyen2, jaccard) şeklinde verir.
        if ad1 > ad2:                                # ayni cift hep ayni sirada gelsin
            ad1, ad2 = ad2, ad1
        if universite_of[ad1] != universite_of[ad2]: # Sadece farklı üniversitelerde çalışanları alır.
            oneriler.append((ad1, universite_of[ad1],
                             ad2, universite_of[ad2], skor))

    oneriler.sort(key=lambda o: (-o[4], o[0], o[2]))
    # o[4] skor (büyükten küçüğe), eşitlikte o[0] ve o[2] akademisyen adları.
    return oneriler[:adet]

# 9. Nadir alanlar
def nadir_alanlar(graf_ua, en_fazla_universite: int = 2) -> list:
  # Üniversite alan grafında bir alanın komşuları o alanda çalışan üniversitelerdir.
  # Komşu sayısı alanın kaç üniversite tarafından çalışıldığı
    sonuc = []
    for alan in graf_ua.tipe_gore_dugumler("alan"):
        universiteler = sorted(graf_ua.komsular(alan))
        if len(universiteler) <= en_fazla_universite:
            sonuc.append((alan, universiteler))
    sonuc.sort(key=lambda c: (len(c[1]), c[0])) # Önce nadir olanlar(1)
    return sonuc


def danisman_oner(akademikler: list, graf_aa, ilgi_alanlari: list,
                  universite: str = None, adet: int = 5):
    # ilgi_alanlari: Kullanıcının yazdığı alanlar
    taninan_alanlar = set()
    taninmayan_alanlar = []
    # Kullanıcının yazdığı her alanı grafta arar. 
    for girilen in ilgi_alanlari:  
        if not girilen.strip(): # Boş girişleri atlar.
            continue
        gercek_ad = isim_bul(graf_aa, girilen, "alan")
        # Bulunanlar gerçek yazımıyla taninan_alanlar kümesine, bulunamayanlar taninmayan_alanlar listesine girer.
        if gercek_ad is None:
            taninmayan_alanlar.append(girilen)
        else:
            taninan_alanlar.add(gercek_ad)

    if not taninan_alanlar: # Hiç alan tanınmadıysa.
        return [], taninmayan_alanlar
    # Üniversite verilmişse küçük harfli halini verilmemişse None
    aranan_uni = universite.strip().casefold() if universite else None 

    sonuclar = []
    # Üniversite filtresi
    for akademisyen in akademikler:
        if aranan_uni and akademisyen.universite.casefold() != aranan_uni: # Filtre var ve akademisyen bu üniversitede yoksa atlar
            continue
        # Kullanıcının ilgi alanları kümesi ile akademisyenin alan kümesi arasındaki Jaccard'ı hesaplar.
        skor = jaccard(taninan_alanlar, set(akademisyen.konular)) 
        if skor > 0:
            sonuclar.append((akademisyen.ad, akademisyen.universite, skor)) # Listeye ekler
   
    sonuclar.sort(key=lambda s: (-s[2], s[0])) # -s[2] skorun eksilisi s[0] ad. İlkinde eşitlik varsa isme göre sıralar.
    return sonuclar[:adet], taninmayan_alanlar  # En yüksek skor başta olmak üzere iki değer birden döndürüyor
    # En iyi eşleşen akadmeisyenler ve kullanıcının yazdığı ama veride olmayan alanlar



 # Test 
if __name__ == "__main__":
    from veri_yukleme import VeriYukleyici
    from graf_olusturucu import tum_graflari_kur

    akademikler = VeriYukleyici().dosya_oku("data/academics.json")
    graflar = tum_graflari_kur(akademikler)
    g_aa = graflar["akademisyen_alan"]
    g_benzerlik = graflar["benzerlik"]
    g_ua = graflar["universite_alan"]

    ornek_uni = akademikler[0].universite

    print(f"\n--- 6) {ornek_uni} guclu alanlari ---")
    print(universitelerin_guclu_alanlari(g_ua, ornek_uni))
    print("Olmayan universite:", universitelerin_guclu_alanlari(g_ua, "Yok Universitesi"))

    print("\n--- 7) Benzer universiteler ---")
    for u1, u2, skor in benzer_universiteler(g_ua):
        print(f"  {u1} <-> {u2}: {skor:.2f}")

    print("\n--- 8) Isbirligi onerileri ---")
    for ad1, u1, ad2, u2, skor in isbirligi_onerileri(g_benzerlik, akademikler, 5):
        print(f"  {ad1} ({u1}) <-> {ad2} ({u2}): {skor:.2f}")

    print("\n--- 9) Nadir alanlar ---")
    for alan, unis in nadir_alanlar(g_ua)[:5]:
        print(f"  {alan}: {unis}")

    print("\n--- 10) Danisman onerisi ---")
    sonuc, bilinmeyen = danisman_oner(
        akademikler, g_aa, ["machine learning", "computer vision", "uzay bilimi"])
    for ad, uni, skor in sonuc:
        print(f"  {ad} ({uni}): {skor:.2f}")
    print("Taninmayan alanlar:", bilinmeyen)
