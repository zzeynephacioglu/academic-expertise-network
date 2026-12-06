"""
graf_olusturucu.py
Akademik nesne listesinden proje dosyasindaki 4 grafi kurar:
  1) Akademisyen-Alan
  2) Akademisyen benzerlik (Jaccard)
  3) Alan-Alan (birlikte gorulme)
  4) Universite-Alan
"""

from itertools import combinations  # Bir listeden tüm ikili kombinasyonları üretir.
from graf_yapisi import Graph

# Yardımcı Fonksiyon
def jaccard(alanlar_a: set, alanlar_b: set) -> float: # Jaccard: ortak alan sayısı / toplam tekrarsız alan sayısı 
    ortak = len(alanlar_a & alanlar_b)  # kesişim
    toplam = len(alanlar_a | alanlar_b) # birleşim   
    if toplam == 0:
        return 0.0
    return ortak / toplam

# 1. Akademisyen-Alan Grafi

def akademisyen_alan_grafi(akademikler: list) -> Graph:
    graf = Graph("Akademisyen-Alan")
    for akademisyen in akademikler:
        graf.dugum_ekle(akademisyen.ad,"akademisyen")
        for alan in akademisyen.konular: #
            graf.dugum_ekle(alan, "alan")
            graf.kenar_ekle(akademisyen.ad, alan)
    return graf

# 2. Akademisyen Benzerlik Grafi (Jaccard)

def alan_akademisyen_indeksi(akademikler: list) -> dict:
    indeks = {}
    # Bu indeks ile tüm çiftleri değil aynı alandaki çiftleri buluruz. 
    for akademisyen in akademikler:
        for alan in akademisyen.konular:
            indeks.setdefault(alan, []).append(akademisyen.ad)
    return indeks

def benzerlik_grafi(akademikler: list, graf_aa: Graph) -> Graph:
    """
    En az bir ortak alani olan iki akademisyen arasina kenar koyar.
    Ortak alan sayisi Akademisyen-Alan grafindan okunur:
    bir alanin komsulari, o alanda calisan akademisyenlerdir.
    Kenar agirligi = Jaccard benzerligi.
    """
    graf = Graph("Akademisyen Benzerlik")

    # Her akademisyen graf'ta olsun (kenarsiz olanlar da)
    for akademisyen in akademikler:
        graf.dugum_ekle(akademisyen.ad, "akademisyen")

    # 1) Her alanin komsulari (akademisyenler) arasindaki her cifte +1:
    #    kenar agirligi gecici olarak "ortak alan sayisi" olur
    for alan in graf_aa.tipe_gore_dugumler("alan"):
        calisanlar = sorted(graf_aa.komsular(alan))
        for ad1, ad2 in combinations(calisanlar, 2):
            graf.agirlik_artir(ad1, ad2)

    # 2) Ortak sayisini Jaccard'a cevir:  ortak / (|A| + |B| - ortak)
    for ad1, ad2, ortak in list(graf.kenarlar()):
        toplam = graf_aa.derece(ad1) + graf_aa.derece(ad2) - ortak
        graf.kenar_ekle(ad1, ad2, ortak / toplam)

    return graf

# 3. Alan-Alan Grafi (Birlikte Görülme)

def alan_grafi(akademikler: list) -> Graph:
    graf = Graph("Alan-Alan (Birlikte Görülme)")
    for akademisyen in akademikler:
        for alan in akademisyen.konular:
            graf.dugum_ekle(alan, "alan")
        for alan1, alan2 in combinations(akademisyen.konular, 2):
            graf.agirlik_artir(alan1, alan2)
    return graf

# 4. Üniversite-Alan Grafi

def universite_alan_grafi(akademikler:list) -> Graph:
    graf = Graph("Universite-Alan")
    for akademisyen in akademikler:
        graf.dugum_ekle(akademisyen.universite, "universite")
        for alan in akademisyen.konular:
            graf.dugum_ekle(alan, "alan")
            graf.agirlik_artir(akademisyen.universite, alan)
    return graf


# Her grafi ayrı ayrı oluşturmak yerine tek bir fonksiyon ile oluşturmak için:
def tum_graflari_kur(akademikler: list) -> dict:
    graf_aa = akademisyen_alan_grafi(akademikler)
    return {
        "akademisyen_alan": graf_aa,
        "benzerlik": benzerlik_grafi(akademikler, graf_aa),
        "alan": alan_grafi(akademikler),
        "universite_alan": universite_alan_grafi(akademikler),
    }

# Test
if __name__ == "__main__":
    from veri_yukleme import VeriYukleyici
    yukleyici = VeriYukleyici()
    akademikler = yukleyici.dosya_oku("data/academics.json")
    graflar = tum_graflari_kur(akademikler)
    for graf in graflar.values():
        print(graf)