"""
Graf uzerindeki sorgular ve algoritmalar
  1) Temel sorgular
  2) BFS ile en kisa yol
  3) Merkezi dugumler (derece)
  4) Bagli bilesenler
  5) Benzer akademisyenler
"""

from collections import deque

# Yardımcı fonksiyon : Kullanıcının yazdığı ismi grafta bulma

def isim_bul(graf,girilen:str, tip:str):
    aranan = girilen.strip().casefold() # Kullanıcının yazdığı ismi büyük küçük harfe bakmadan grafta arar.
    for dugum in graf.tipe_gore_dugumler(tip):
        if dugum.casefold() == aranan:
            return dugum
    return None

# 1. Temel Sorgular

def alandaki_akademisyenler(graf_aa,alan:str): # Önce ismi bulur
    gercek_ad = isim_bul(graf_aa,alan,"alan")
    if gercek_ad is None:
        return None
    return sorted(graf_aa.komsular(gercek_ad)) # Komşular sözlük döndürür.

def akademisyenin_alanlari(graf_aa,akademisyen:str):
    gercek_ad = isim_bul(graf_aa,akademisyen,"akademisyen")
    if gercek_ad is None:
        return None
    return sorted(graf_aa.komsular(gercek_ad))


def universitedeki_akademisyenler(akademikler:list,universite:str):
    aranan = universite.strip().casefold()
    bulunanlar = [a.ad for a in akademikler if a.universite.casefold() == aranan] 
    # Akademisyen-Alan grafinda universite bilgisi olmadigi icin
    # Akademik nesne listesinden okunur.
    if not bulunanlar:
        return None
    return sorted(bulunanlar)

# 2. BFS ile en kısa yol
def en_kisa_yol(graf, baslangic:str, hedef:str):
    if baslangic == hedef:         # Aynı kişi iki kere yazılırsa, kendisiyle olan yolunu döndürür.
        return [baslangic]
    ziyaret_edilen = {baslangic}   # Bir düğüme birden fazla kez gitmemek için ziyaret edilenleri tutar.
    ebeveyn ={}                    # Kendisine hangi düğümden gelindiğini tutar. Yolun geri izlenmesini sağlar.
    kuyruk = deque([baslangic])
    while kuyruk:
        simdiki = kuyruk.popleft() # Kuyruk boşalana kadar döner. Her turda kuyruğun başındaki düğümü alır. (FIFO)
        for komsu in graf.komsular(simdiki):
            if komsu in ziyaret_edilen:
                continue
            ziyaret_edilen.add(komsu)
            ebeveyn[komsu] = simdiki # Komşu düğümün ebeveyni simdiki düğümdür.
            if komsu == hedef:       # Yeni komşu hedef düğümse, yol bulundu demektir. Ebeveyn sözlüğünden geri izleyerek yolu oluşturur.
                return yolu_geri_olustur(ebeveyn, baslangic, hedef)
            kuyruk.append(komsu)
    return None # Hedefe ulaşamıyorsa None döner.

# Hedeften başlayıp başlangıca kadar ebeveyn sözlüğünden geri izleyerek yolu oluşturur.
def yolu_geri_olustur(ebeveyn: dict, baslangic: str, hedef: str) -> list:
    yol = [hedef]
    while yol[-1] != baslangic:
        yol.append(ebeveyn[yol[-1]])
    yol.reverse()
    return yol

# 3. Merkezi düğümler (derece)

def en_yuksek_dereceliler(graf, tip:str, adet:int=10):
    dereceler = [(d , graf.derece(d)) for d in graf.tipe_gore_dugumler(tip)] # Seçilen tipteki her düğüm için (isim, derece) ikilisi oluşturur.
    dereceler.sort(key = lambda cift: (-cift[1], cift[0])) # Dereceye göre azalan, isimlere göre artan sıralama yapar.
    return dereceler[:adet] # En yüksek derecelileri döndürür.

# 4. Bağlı bileşenler

def bagli_bilesenler(graf) -> list:
    ziyaret_edilen = set()
    bilesenler = []
    for baslangic in graf.dugumler():
        if baslangic in ziyaret_edilen:
            continue # Her düğüme bakar, eğer zaten ziyaret edilmişse atlar.
        bilesen=[]   # Aynı BFS, ama bu sefer hedef yok, ulaşılabilen her düğümü bileşene ekler.
        kuyruk = deque([baslangic])
        ziyaret_edilen.add(baslangic)
        while kuyruk:
            simdiki = kuyruk.popleft()
            bilesen.append(simdiki)
            for komsu in graf.komsular(simdiki):
                if komsu not in ziyaret_edilen:
                    ziyaret_edilen.add(komsu)
                    kuyruk.append(komsu)
        bilesenler.append(bilesen)
    bilesenler.sort(key=len, reverse=True) # Bileşenleri boyutlarına göre azalan sırada döndürür.
    return bilesenler

# 5. Benzer akademisyenler

def en_benzer_akademisyenler(graf_benzerlik, akademisyen:str, adet:int=5):
    gercek_ad = isim_bul(graf_benzerlik, akademisyen,"akademisyen")
    if gercek_ad is None:
        return None
    komsular = graf_benzerlik.komsular(gercek_ad)
    siralanmis = sorted(komsular.items(), key=lambda cift: (-cift[1], cift[0])) # Benzerlik skoruna göre azalan, isimlere göre artan sıralama yapar.
    return siralanmis[:adet]   # Benzerlik skoruna göre en yüksek olanları döndürür.

# Test 

if __name__ == "__main__":
    from veri_yukleme import VeriYukleyici
    from graf_olusturucu import tum_graflari_kur

    akademikler = VeriYukleyici().dosya_oku("data/academics.json")
    graflar = tum_graflari_kur(akademikler)
    g_aa = graflar["akademisyen_alan"]
    g_benzerlik = graflar["benzerlik"]

    ilk = akademikler[0].ad
    son = akademikler[-1].ad

    print("\n--- 1) Temel sorgular ---")
    print(f"{ilk} alanlari:", akademisyenin_alanlari(g_aa, ilk))
    print("Machine Learning'de calisanlar:",
          alandaki_akademisyenler(g_aa, "machine learning"))
    print("Olmayan alan:", alandaki_akademisyenler(g_aa, "Yok Boyle Alan"))

    print("\n--- 2) En kisa yol ---")
    yol = en_kisa_yol(g_aa, ilk, son)
    print(" -> ".join(yol) if yol else "Yol bulunamadi")

    print("\n--- 3) Merkezi dugumler ---")
    print("En cok alanda calisan:", en_yuksek_dereceliler(g_aa, "akademisyen", 3))
    print("En populer alanlar:", en_yuksek_dereceliler(g_aa, "alan", 5))

    print("\n--- 4) Bagli bilesenler ---")
    bilesenler = bagli_bilesenler(g_benzerlik)
    print(f"Bilesen sayisi: {len(bilesenler)}, en buyugu: {len(bilesenler[0])} kisi")

    print("\n--- 5) Benzer akademisyenler ---")
    for ad, skor in en_benzer_akademisyenler(g_benzerlik, ilk):
        print(f"  {ad}: {skor:.2f}")
