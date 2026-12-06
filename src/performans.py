"""
performans.py
Akademisyen benzerlik hesabini iki yontemle yapip surelerini karsilastirir.
  (a) Brute force      : tum akademisyen ciftlerini karsilastirir
  (b) Inverted index   : sadece en az bir ortak alani olan ciftleri karsilastirir
"""
import random
import time
from itertools import combinations
from types import SimpleNamespace

from graf_olusturucu import jaccard

# Brute Force ile Benzerlik Ölçme 

def benzerlik_brute_force(akademikler: list):
    alan_kumeleri = {a.ad: set(a.konular) for a in akademikler}
    sonuc = {}  # sonuc: {(ad1, ad2): jaccard}
    karsilastirma_sayisi = 0
    # Ortak alan olsun olmasın her çifte bakar
    for ad1, ad2 in combinations(sorted(alan_kumeleri), 2): # Tüm ikili çiftleri üretir.
        karsilastirma_sayisi += 1
        skor = jaccard(alan_kumeleri[ad1], alan_kumeleri[ad2])
        if skor > 0:
            sonuc[(ad1, ad2)] = skor
    return sonuc, karsilastirma_sayisi

# Inverted Index ile Benzerlik Ölçme

def benzerlik_inverted_index(akademikler: list):
    """
    Once {alan: [akademisyenler]} indeksi kurar, sonra sadece ayni alanda
    bulunan ciftleri karsilastirir.
    ({(ad1, ad2): jaccard}, karsilastirma_sayisi) doner.
    """
    alan_kumeleri = {a.ad: set(a.konular) for a in akademikler}

    # inverted index
    indeks = {}
    for akademisyen in akademikler:
        for alan in akademisyen.konular:
            indeks.setdefault(alan, []).append(akademisyen.ad)

    # en az bir ortak alani olan ciftler (set: ayni cift tekrar sayilmasin)
    aday_ciftler = set()
    for isimler in indeks.values():
        for cift in combinations(sorted(isimler), 2): # Brute force ile aynı 
            aday_ciftler.add(cift)

    sonuc = {}
    for ad1, ad2 in aday_ciftler:
        sonuc[(ad1, ad2)] = jaccard(alan_kumeleri[ad1], alan_kumeleri[ad2]) # Sadece aday çiftlerin jaccardını hesaplar.
    return sonuc, len(aday_ciftler)
# Aradaki fark: Brute force önce karşılaştırır sonra eler, Inverted Index önce eler sonra karşılaştırır.

# Sure Ölçümü 

def sure_olc(fonksiyon, akademikler: list, tekrar: int = 5):
    # İlk parametre bir fonksiyon hem bruteforce hem de index inverted da çalışabilmesi için
    baslangic = time.perf_counter() # Süre ölçmek için hassas bir fonksiyon
    for _ in range(tekrar):
        sonuc, karsilastirma_sayisi = fonksiyon(akademikler)
    gecen = (time.perf_counter() - baslangic) / tekrar # Ortalama hesabı 
    return gecen, sonuc, karsilastirma_sayisi 

# Sentetik Veri
def sentetik_akademikler(adet: int, alan_havuzu: list, tohum: int = 42) -> list:
    rastgele = random.Random(tohum)
# Gerçek veri 116 kişi. Yöntemlerin farkını ölçmek için sahte veri üretiyoruz
    return [
        # Adet kadar nesne üretir. 
        SimpleNamespace(ad=f"Sentetik {i:05d}",  # i sayısını 5 haneye kadar sıfırla doldurur.
                        konular=rastgele.sample(alan_havuzu, 3)) # Havuzdan tekrarsız 3 alan seçer.
        for i in range(adet)
    ]

def karsilastirma_tablosu(veri_kumeleri: list) -> None:
    baslik = (f"{'Veri':<16}{'Kisi':>6}{'Brute (ms)':>13}{'Index (ms)':>13}"  # Hizalama formatları
              f"{'Brute cift':>13}{'Index cift':>13}{'Hizlanma':>10}{'Ayni?':>7}")

    print(baslik)
    print("-" * len(baslik))
# Her yöntem için süreyi, sonucu ve karşılaştırma sayısını ölçer. 
    for etiket, akademikler, tekrar in veri_kumeleri:
        t_brute, s_brute, c_brute = sure_olc(benzerlik_brute_force, akademikler, tekrar)
        t_index, s_index, c_index = sure_olc(benzerlik_inverted_index, akademikler, tekrar)
        hizlanma = t_brute / t_index if t_index > 0 else float("inf") # Hızlanma = brute/index. Süre sıfırsa hata olmasın diye float("inf") kullanıyoruz(sonsuz)
        # s_brute == s_index: İki sözlüğün anahtarları ve değerleri aynıysa True verir. İki yöntem aynı skorlarla bulduysa evet. Bu bir doğruluk testi.
        ayni_mi = "evet" if s_brute == s_index else "HAYIR" 
        # t_brute * 1000: Saniyeyi milisaniyeye çevirir.
        #:>13.2f: 13 karakter genişlikte, sağa yaslı, virgülden sonra 2 basamak.
        #{hizlanma:>9.2f}x: Sayının sonuna x ekler (2.84x).
        print(f"{etiket:<16}{len(akademikler):>6}"
        f"{t_brute * 1000:>13.2f}{t_index * 1000:>13.2f}"
        f"{c_brute:>13}{c_index:>13}{hizlanma:>9.2f}x{ayni_mi:>7}")


# Test

if __name__ == "__main__":
    from veri_yukleme import VeriYukleyici

    akademikler = VeriYukleyici().dosya_oku("data/academics.json")
    alan_havuzu = sorted({alan for a in akademikler for alan in a.konular})

    veri_kumeleri = [
        ("Gercek veri", akademikler, 20),
        ("Sentetik", sentetik_akademikler(250, alan_havuzu), 5),
        ("Sentetik", sentetik_akademikler(500, alan_havuzu), 3),
        ("Sentetik", sentetik_akademikler(1000, alan_havuzu), 3),
    ]

    print("\n--- Benzerlik hesabi: brute force ve inverted index ---\n")
    karsilastirma_tablosu(veri_kumeleri)

