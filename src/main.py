import os # VERI_YOLU dosyasının diskte var olup olmadığını kontrol etmek için

# Gerekli doyalar import edilir.
from algoritmalar import (
    akademisyenin_alanlari,
    alandaki_akademisyenler,
    bagli_bilesenler,
    en_benzer_akademisyenler,
    en_kisa_yol,
    en_yuksek_dereceliler,
    universitedeki_akademisyenler,
)
from graf_olusturucu import tum_graflari_kur 
from hiyerarsi import HIYERARSI, danisman_oner as hiyerarsik_danisman_oner
from sorgular import (
    benzer_universiteler,
    danisman_oner,
    isbirligi_onerileri,
    nadir_alanlar,
    universitelerin_guclu_alanlari,
)
from veri_yukleme import VeriYukleyici
from gorsellestirici import Gorsellestirici

VERI_YOLU = os.path.join("..", "data", "academics.json") # src dizininden çalıştırıldığında akademisyen kayıtlarının okunduğu JSON dosyasının yolunu tutuyor.
CIKTI_KLASORU = os.path.join("..", "outputs") # üretilen görsellerin ve html dosyalarınının kaydedileceği klasör

def metin_normalize(metin: str) -> str:
    # Kullanıcı girdileri ile kayıtlar arasındaki yazım farklarını engellemk için kullanılır.
    temiz = (
        # Türkçe büyük harfleri karşılık gelen küçük harflere dönüştürür
        metin.strip()
        .replace("İ", "i")
        .replace("I", "ı")
        .replace("Ğ", "ğ")
        .replace("Ü", "ü")
        .replace("Ş", "ş")
        .replace("Ö", "ö")
        .replace("Ç", "ç")
    )
    return " ".join(temiz.lower().split()) 

def akademisyen_coz(graf, akademisyenler: list, girdi: str) -> str | None:
    #Kullanıcı girdisini graftaki gerçek akademisyen düğüm adına çevirir
    if not girdi or not girdi.strip(): #girdi boşsa none döner
        return None
    
    aranan = metin_normalize(girdi)
    unvan_haritasi = {ak.ad: f"{ak.baslik} {ak.ad}".strip() for ak in akademisyenler} #akademisyen adını unvanlı adıyla eşleştirir 
    aday_dugumler = list(graf.tipe_gore_dugumler("akademisyen")) #graftaki akademisyen düğümlerini alır

    for i in aday_dugumler:
        #tam eşleşme, girilen metnin normalize edilmiş hali güğüm adıyla veya unvanlı adıyla birebir uyuşuyorsa doğrudan düğüm adı döndürür.
        unvanli = unvan_haritasi.get(i, i)
        if metin_normalize(i) == aranan or metin_normalize(unvanli) == aranan:
            return i
    return None

def sayi_oku(mesaj: str, varsayilan: int) -> int:
    # kullanıcıdan pozitif bir tam sayı almak için kullanılır.
    girdi = input(mesaj).strip() # kullanıcıdan metin alır ve baş-son boşluklarını temizler
    if not girdi:
        return varsayilan
    try:
        deger = int(girdi) # tam sayıya çevrilmeye çalışılır
        return deger if deger > 0 else varsayilan
    except ValueError:
        # girdi sayıya çevrilemezse bilgilendirme mesajı basar ve varsayilan değeri döndürür.
        print(f"Geçersiz sayı girildi, varsayılan ({varsayilan}) kullanılıyor.")
        return varsayilan

def graf_turu_sec() -> str:
    # 13-14 veya 15 seçildiğinde kullanıcı bu seçenekleri görür ve birni seçebilir.
    secenekler = {
        "1": "akademisyen_alan",
        "2": "benzerlik",
        "3": "alan",
        "4": "universite_alan",
    }
    print("Graf türü seçin: 1) akademisyen_alan  \n2) benzerlik  \n3) alan  \n4) universite_alan")
    secim = input("Seçim: ").strip() or "1" #kullanıcı boş bırakırsa varsayılan olarak 1. oluşturulur.
    return secenekler.get(secim, "akademisyen_alan") # boş bırakılırsa ya da tanımsız bir seçim yapılırsa 'akademisyen_alan' döndürür.
 
def menu_yazdir() -> None:
    #Menüdeki seçenekler
    print("\n" + "-" * 60)
    print("        AKADEMİK UZMANLIK AĞI — ANA MENÜ")
    print("-" * 60)
    print("  1)  Alanda çalışan akademisyenler")
    print("  2)  Akademisyenin çalışma alanları")
    print("  3)  Üniversitedeki akademisyenler")
    print("  4)  İki akademisyen arası en kısa yol (BFS)")
    print("  5)  Merkezi düğümler (Derece)")
    print("  6)  Bağlantılı bileşenler")
    print("  7)  Bir akademisyene en benzer 5 akademisyen")
    print("  8)  Üniversitelerin güçlü olduğu alanlar")
    print("  9)  Benzer üniversiteler")
    print("  10) Üniversiteler arası işbirliği önerileri")
    print("  11) Nadir alanlar")
    print("  12) Danışman önerisi (Jaccard)")
    print("  13) Genel ağ görselleştir ")
    print("  14) Alt graf görselleştir")
    print("  15) Etkileşimli ağ oluştur ve aç")
    print("  16) Performans ölçümü")
    print("  17) Hiyerarşili danışman önerisi")
    print("  0)  Çıkış")

def cli_baslat(akademisyenler: list, graflar: dict) -> None:
    # menü bir kez çalıtıktan sonra kullanıcının girdiği seçim değerine göre işlemlerin çalışmasını sağlar.
    graf_ak_alan = graflar["akademisyen_alan"] #akademisyen ve çalışma alanı düğümlerini tutar
    graf_benzerlik = graflar["benzerlik"] #akademisyenler arası benzerlik ağırlıklarına sahip grafdır
    graf_uni_alan = graflar["universite_alan"] #üniversite ve çalışma alanı ilişkilerini tutar
    gorsel = Gorsellestirici(akademisyenler, graflar=graflar, cikti_klasoru=CIKTI_KLASORU) #görsellestirici.py' deki çıktıları üreten nesne
    menu_yazdir()
    
    while True:
        secim = input("Seçiminiz: ").strip() #kullanıcının tercihi

        try:
            if secim == "0": # 0 seçilirse program sonlandırılır
                print("\nProgramdan çıkılıyor...")
                break

            elif secim == "1":
                # Girilen çalışma alanındaki akademisyenleri arar ve listeler
                alan = input("Çalışma alanı adı: ").strip()
                if not alan:
                    print("Uyarı: Alan adı boş bırakılamaz.")
                    continue
                sonuc = alandaki_akademisyenler(graf_ak_alan, alan)
                if sonuc is None:
                    print(f"Uyarı: '{alan}' adlı çalışma alanı bulunamadı.")
                else:
                    print(f"\n'{alan}' alanında çalışanlar ({len(sonuc)} kişi):")
                    for kisi in sonuc:
                        print(f"  - {kisi}")

            elif secim == "2":
                # Girilen akademisyenin çalışma alnlarını listeler
                ad_girdi = input("Akademisyen ad-soyad: ").strip() #Kullanıcının girdiği ham veri
                if not ad_girdi:
                    print("Uyarı: Akademisyen ad-soyad boş bırakılamaz.")
                    continue
                ad = akademisyen_coz(graf_ak_alan, akademisyenler, ad_girdi) #grafta kayıtlı oaln standart veri
                if not ad:
                    print(f"Uyarı: '{ad_girdi}' adlı akademisyen bulunamadı.")
                    continue
                sonuc = akademisyenin_alanlari(graf_ak_alan, ad)
                if sonuc is None:
                    print(f"Uyarı: '{ad}' adlı akademisyen bulunamadı.")
                else:
                    print(f"\n'{ad}' çalışma alanları ({len(sonuc)}):")
                    for a in sonuc:
                        print(f"  - {a}")

            elif secim == "3":
                # Girilen üniversitedeki akademisyenleri listeler
                uni = input("Üniversite adı: ").strip()
                if not uni:
                    print("Uyarı: Üniversite adı boş bırakılamaz.")
                    continue
                sonuc = universitedeki_akademisyenler(akademisyenler, uni)
                if sonuc is None:
                    print(f"Uyarı: '{uni}' üniversitesinde kayıtlı akademisyen bulunamadı.")
                else:
                    print(f"\n'{uni}' akademisyenleri ({len(sonuc)} kişi):")
                    for kisi in sonuc:
                        print(f"  - {kisi}")

            elif secim == "4":
                # İki akademisyen arasındaki en kısa yolu BFS ile hesapalar varsa adım sayısını yazar
                bas_girdi = input("Başlangıç akademisyeni: ").strip()
                hedef_girdi = input("Hedef akademisyen: ").strip()
                if not bas_girdi or not hedef_girdi:
                    print("Uyarı: İki akademisyen adı da girilmelidir.")
                    continue
                bas = akademisyen_coz(graf_ak_alan, akademisyenler, bas_girdi) #akademisyen_coz ile gerçek düğüm adlarına çevirir
                if not bas:
                    print(f"Uyarı: '{bas_girdi}' ile eşleşen akademisyen bulunamadı.")
                    continue
                hedef = akademisyen_coz(graf_ak_alan, akademisyenler, hedef_girdi) #akademisyen_coz ile hedef akademisyen için kullanıcının girdiğini gerçekteki haline çevirir.
                if not hedef:
                    print(f"Uyarı: '{hedef_girdi}' ile eşleşen akademisyen bulunamadı.")
                    continue
                if bas == hedef:
                    # Girilen her iki akademisyen aynıysa
                    print("Uyarı: Başlangıç ve hedef aynı akademisyen.")
                    continue
                yol = en_kisa_yol(graf_ak_alan, bas, hedef) #BFS araması yapılır. 
                if not yol: 
                    print(f"Uyarı: '{bas}' ile '{hedef}' arasında bağlantı yolu bulunamadı.")
                else:
                    #iki kaademisyen arasına bağlantı varsa 
                    print(f"\nEn kısa yol ({len(yol) - 1} adım):\n  " + " -> ".join(yol)) #listedeki düğüm sayısından bir çıkarılır ve toplam kenar sayısı bulunur, join ile aralarına -> eklenir.

            elif secim == "5":
                # akademisyen_alan grafında bağlantı sayısı en yüksek akademisyenleri ve alanları ayrı ayrı listeler
                adet = sayi_oku("Kaç kayıt listelensin? - varsayılan 10: ", 10)
                print("\nEn çok alanda çalışan akademisyenler:")
                for ad, der in en_yuksek_dereceliler(graf_ak_alan, "akademisyen", adet):
                    print(f"  - {ad}: {der} alan")
                print("\nEn çok akademisyenin çalıştığı alanlar:")
                for alan, der in en_yuksek_dereceliler(graf_ak_alan, "alan", adet):
                    print(f"  - {alan}: {der} akademisyen")

            elif secim == "6":
                bilesenler = bagli_bilesenler(graf_benzerlik) #benzerlik grafındaki bağlı bileşenleri listeler
                en_buyuk = len(bilesenler[0]) if bilesenler else 0 #liste boş değilse ilk bileşenin aleman sayısını alıyor, boşsa hata vermeemsi için 0 atar
                print(f"\nToplam bağlı bileşen sayısı: {len(bilesenler)}")
                print(f"En büyük bileşendeki akademisyen sayısı: {en_buyuk}")
                print("\n")

            elif secim == "7":
                #Girilen akademisyenin çalışma alanı bakımından en benzer 5 akademisyen ve skoralr listelenir.
                ad_girdi = input("Akademisyen ad-soyad: ").strip()
                if not ad_girdi:
                    print("Uyarı: Akademisyen ad-soyad boş bırakılamaz.")
                    continue
                ad = akademisyen_coz(graf_benzerlik, akademisyenler, ad_girdi) #girdiyi graf_benzerlik içindeki kayıtlarla eşleştirir ve grafta tutulduğu şekilde döndürür.
                if not ad:
                    print(f"Uyarı: '{ad_girdi}' adlı akademisyen bulunamadı.")
                    continue
                sonuc = en_benzer_akademisyenler(graf_benzerlik, ad, 5) # çözümlenen ad ve en benzer 5 akademisyeni tutar
                if sonuc is None:
                    # akademisyen kaydı bulunamadı
                    print(f"Uyarı: '{ad}' adlı akademisyen bulunamadı.")
                elif not sonuc:
                    # kişi var ama ortak çalışma alanına sahip başka akademisyen yoksa
                    print(f"'{ad}' ile ortak alanı olan başka akademisyen bulunamadı.")
                else:
                    #akademisyen ve benzer akademisyenler bulunursa çalışır
                    print(f"\n'{ad}' için en benzer 5 akademisyen:")
                    for kisi, skor in sonuc:
                        print(f"  - {kisi}: {skor:.3f}")

            elif secim == "8":
                #Girilen üniversitelerin en güçlü 5 çalışma alanını listeler
                uni = input("Üniversite adı girin (tümü için boş bırakın): ").strip()
                if uni:
                    sonuc = universitelerin_guclu_alanlari(graf_uni_alan, uni, 5)#en yüksek bağlantı sayısına sahip ilk 5 alanı sonuc' a atar
                    if sonuc is None:
                        #üniversite bulunamadıysa
                        print(f"Uyarı: '{uni}' üniversitesi bulunamadı.")
                    else:
                        #üniversite bulunduysa alanlarda kaç akademisyenin bulunduğunu da çıktı olarak verir
                        print(f"\n'{uni}' güçlü alanları:")
                        for alan, sayi in sonuc:
                            print(f"  - {alan}: {sayi} akademisyen")
                else:
                    #kullanıcı boş bırakırsa tüm üniversiteler listelenir.
                    print("\nÜniversitelerin güçlü olduğu alanlar:")
                    for u_ad in sorted(graf_uni_alan.tipe_gore_dugumler("universite")): #tüm üni düğümleri alınır ve sorted ile alfabetik sıralanır.
                        alanlar = universitelerin_guclu_alanlari(graf_uni_alan, u_ad, 5) or [] #ilgili üniversite için alan adı ve akademisyen sayısı çiftlerinden oluşan listeyi alır, none dönerse boş liste olur.
                        ozet = ", ".join(f"{alan} - {sayi}" for alan, sayi in alanlar) #listelenen 5 alanı tek bir metin satırına dönüştürür
                        print(f"  - {u_ad}: {ozet}")

            elif secim == "9":
                #Çalıştıkları alan profilleri birbirine en yakın olan üniversite çiftlerini benzerlik puanlarıyla birlikte sıralar
                adet = sayi_oku("Kaç üniversite çifti listelensin? (varsayılan 10): ", 10)
                print("\nAlan profili en benzer üniversite çiftleri:")
                for u1, u2, skor in benzer_universiteler(graf_uni_alan, adet):
                    #iki üniversite adıı ve skorunu döndürür
                    print(f"  - {u1} , {u2}: {skor:.3f}")

            elif secim == "10":
                #Farklı üniversitelerde yer alan ama çalışma lanları birbirimne benzeyen akademisyen çiftlerini benzrlik puanlarıyla
                adet = sayi_oku("Kaç işbirliği önerisi listelensin? (varsayılan 10): ", 10)#listelenecek çift sayısını okur
                print("\nÜniversiteler arası işbirliği önerileri:")
                for ad1, uni1, ad2, uni2, skor in isbirligi_onerileri(graf_benzerlik, akademisyenler, adet):
                    # Her önerilen akademisyen çiftini üniversiteleri skorlarıyla beraber yazdırır
                    #ad'lar akademisyen adlarını temsil ediyor
                    print(f"  - {ad1} ({uni1}) , {ad2} ({uni2}): {skor:.3f}")

            elif secim == "11":
                #En fazla 2 üniversitedeli çalışılan nadir alanları e ilgili üniversiteleri listeler
                nadir = nadir_alanlar(graf_uni_alan, 2) #en fazla iki ünide geçen (alan, uni) kayıtlarını alır
                print(f"\nYalnızca 1 veya 2 üniversitede çalışılan nadir alanlar ({len(nadir)} alan):")
                for alan, uni in nadir[:30]:
                    #ilk 30 alanı ve çalışıldığı ünileri virgülle ayırarak yazdırır
                    print(f"  - {alan}: {', '.join(uni)}")

            elif secim == "12":
                #Girilen ilgi alanlarına ve isteğe bağlı üniversite filtresine göre en uygun 5 danışmanı önerir 
                ilgi_girdisi = input("İlgi alanlarınızı virgülle ayırarak girin: ").strip()
                if not ilgi_girdisi:
                    print("Uyarı: En az bir ilgi alanı girmelisiniz.")
                    continue
                ilgi_listesi = [i.strip() for i in ilgi_girdisi.split(",") if i.strip()] #virgülle ayrılmış girdiyi parçalayıp boşlukları temizleyerek ilgi alanı listesi oluşturur
                uni = input("Üniversite filtresi (opsiyonel, boş bırakabilirsiniz): ").strip() or None
                sonuclar, bilinmeyen = danisman_oner(
                    #ilgi alanlarına ve seçilen üniversite filtresine göre en uygun 5 danışmanı ve bilinmeyen'i  döndürür
                    akademisyenler, graf_ak_alan, ilgi_listesi, universite=uni, adet=5
                )
                print("\nDanışman önerileri:")
                if not sonuclar:
                    print("  Eşleşen akademisyen bulunamadı.")
                else:
                    #sonuçlar varsa listeler
                    for ad, u_ad, skor in sonuclar:
                        print(f"  - {ad} ({u_ad}): {skor:.3f}")
                if bilinmeyen: #danışman bulunsa da bulunmasa da çalışır
                    #bilinmeyen boş değilse True döner ve çalışır
                    print("  Tanınmayan alanlar:", ", ".join(bilinmeyen))

            elif secim == "13":
                #Seçilen graf türü için genel ağ görselini png formatında üretir ve çıktı klasörüne kaydeder
                tur = graf_turu_sec()
                yol = gorsel.genel_ag_ciz(dosya_adi=f"genel_{tur}.png", graf_turu=tur) #kaydedilen dosyanın yolu tutulur
                print(f" Genel ağ görseli kaydedildi: {yol}")

            elif secim == "14":
                #Seçilen graf türü ve merkez düğüme göre alt graf görseli png formatında oluşturulur
                tur = graf_turu_sec()
                merkez = input("Merkez düğüm (akademisyen / alan / üniversite): ").strip() #merkez düğüm seçilir
                if not merkez:
                    print("Uyarı: Merkez düğüm adı boş bırakılamaz.")
                    continue
                yol = gorsel.alt_graf_ciz(merkez=merkez, dosya_adi=f"alt_graf_{tur}.png", graf_turu=tur) #kaydedilen görselin yolu tutulur
                print(f" Alt graf görseli kaydedildi: {yol}")

            elif secim == "15":
                #Seçilen graf türü için etkileşimli HTML ağı üretilir ve tarayıcıda açar
                tur = graf_turu_sec()
                yol = gorsel.etkilesimli_ag_olustur(
                    #oluşan html'in yolu tutulur
                    dosya_adi=f"etkilesimli_{tur}.html", graf_turu=tur, tarayicida_ac=True
                )
                print(f" Etkileşimli ağ oluşturuldu: {yol}")

            elif secim == "16":
                #Performans karşılaştırma fonksiyonunu yükleyip çalıştırarak ölçüm sonucunu ekrana basar
                try:
                    from performans import karsilastirma_tablosu, sentetik_akademikler
                except ImportError:
                    print("Uyarı: 'performans.py' dosyasında performans_karsilastir fonksiyonu bulunamadı.")
                    continue
                print("Ölçüm yapılıyor, lütfen bekleyin...")
                #Tüm akademisyenlerin konularını tekrarsız ve alfabetik sıralı bir havuz listesinde toplar
                alan_havuzu = sorted({alan for ak in akademisyenler for alan in ak.konular})
                veri_kumeleri = [
                    ("Gercek veri", akademisyenler, 20),
                    ("Sentetik", sentetik_akademikler(250, alan_havuzu), 5),
                    ("Sentetik", sentetik_akademikler(500, alan_havuzu), 3),
                    ("Sentetik", sentetik_akademikler(1000, alan_havuzu), 3),
                ]
                print("\n--- Benzerlik hesabi: brute force ve inverted index ---\n")
                # İki yöntemin süre, karşılaştırma sayısı ve hızlanma oranlarını tablo halinde ekrana basar
                karsilastirma_tablosu(veri_kumeleri)

            elif secim == "17":
                #Hiyerarşik alan ağacını listeler ve uygun olan 10 danışmanı önerir
                print("\nHiyerarşideki alanlar:")
                for ana_alan, alt_alanlar in HIYERARSI.items():
                    #ana alanları ve varsa alt alanları yazdıran döngü
                    if isinstance(alt_alanlar, (list, tuple, set)):
                        #alt alanların bir koleksiyon -list,tuple,set- olup olmadığı kontrol edilir
                        alt_metin = ", ".join(alt_alanlar) #alt alanlar virgülle birleştirilir 
                        print(f"  - {ana_alan}: {alt_metin}") #ana alan ve alt alanlar yazırılır
                    else:
                        #alt alan none veya boş değer ise sadece ana alan yazdırılır
                        print(f"  - {ana_alan}")

                ilgi_girdisi = input("\nİlgi alanlarınızı virgülle ayırarak girin: ").strip() #kullanıcıdan ilgi_girdisi alınır
                if not ilgi_girdisi:
                    print("Uyarı: En az bir ilgi alanı girmelisiniz.")
                    continue
                ilgi_listesi = [i.strip() for i in ilgi_girdisi.split(",") if i.strip()] #ilgi_girdileri ile ilgi_listesi oluşturulur.
                uni = input("Üniversite filtresi (opsiyonel, boş bırakabilirsiniz): ").strip()#kullanıcı isterse üniversite girerek sadece o üniversitedeki akdemisyenlerin hiyerarşisini oluşturabilir
                oneriler = hiyerarsik_danisman_oner(akademisyenler, ilgi_listesi, uni) #hiyerarşideki alan adlarını döndürür ve oneriler' e atar
                print("\nHiyerarşili danışman önerileri:")
                if not oneriler:
                    print("  Eşleşen akademisyen bulunamadı.")
                else:
                    for puan, ad, u_ad, tam, hiy in oneriler[:10]:
                        #hiyerarşik alanları listeler, girilen ilgi ve üniversiteye göre ilk 5 danışman adayını puanlarıyla beraber yazar
                        print(f"  - {ad} ({u_ad}) , Puan: {puan} , Doğrudan eşleşen konular: {tam} , İlişkili/kardeş konular: {hiy}")

            else:
                print("Uyarı: Lütfen menüdeki geçerli numaralardan birini girin (0-17).")

        except Exception as exc:
            #main yüklenemezse kullanıcıya uyarı verilir
            print(f"Uyarı! İşlem tamamlanamadı - {exc}")


def main() -> None:
    if not os.path.exists(VERI_YOLU):
        #Kaynak veri dosyasının belirtilen yoldaki varlığını kontrol eder
        print(f"Hata! Veri dosyası bulunamadı: {VERI_YOLU}")
        return

    print(" Akademisyen verileri yükleniyor...")
    #Veri yükleyiciyi başlatır, kayıtları okur ve yükleme raporunu yazdırır
    yukleyici = VeriYukleyici()
    akademisyenler = yukleyici.dosya_oku(VERI_YOLU)
    yukleyici.rapor_yazdir()
    if not akademisyenler:
        #Geçerli kayıt yoksa sonraki adımlara geçmeden programdan çıkılır
        print("Uyarı: Yüklenecek geçerli akademisyen kaydı bulunamadı.")
        return

    print(" Graf yapıları oluşturuluyor...")
    graflar = tum_graflari_kur(akademisyenler) # akademisyen kayıtlarından analiz ve görselleştirmede kullanılacak 4 grafı oluşturur
    print(f" {len(akademisyenler)} akademisyen yüklendi ve 4 graf hazırlandı.")
    cli_baslat(akademisyenler, graflar) #hazırlanan veri ve graflarla etkileşimli komut satırı arayüzünü başlatır.

if __name__ == "__main__":
    main()
