import json
import os
import csv

#calisma alani normalizasyonu icin
KONU_HARİTASİ = {
    "ml": "Machine Learning",
    "makine öğrenmesi": "Machine Learning",
    "machine learning": "Machine Learning",
    "ai": "Artificial Intelligence",
    "yapay zeka": "Artificial Intelligence",
    "artificial intelligence": "Artificial Intelligence",
    "dl": "Deep Learning",
    "deep learning": "Deep Learning",
    "derin öğrenme": "Deep Learning",
    "cv": "Computer Vision",
    "bilgisayarlı görü": "Computer Vision",
    "computer vision": "Computer Vision",
    "nlp": "Natural Language Processing",
    "doğal dil işleme": "Natural Language Processing",
    "natural language processing": "Natural Language Processing",
    "siber güvenlik": "Cyber Security",
    "cyber security": "Cyber Security",
    "iot": "Internet of Things",
    "robotik": "Robotics",
    "robotics": "Robotics",
    "veri bilimi": "Data Science",
    "data science": "Data Science",
}

def normalize_konu(konu_name: str) -> str:
    temiz = konu_name.strip().lower() #Boslukları temzileyip kucuk harfe ceviririz
    
    #Konu haritasinda var mi kontrol et
    if temiz in KONU_HARİTASİ:
        return KONU_HARİTASİ[temiz] #varsa dondur
    return konu_name.strip() #yoksa baslik formatinda dondur

#Nesne yönelimli veri modeli
class Akademik:
    #Akademisyen verilerini tutar
    def __init__(self, ad:str, baslik:str, universite:str, konular:list, bolum:str="Bilgisayar Mühendisliği"):
        #Bosluklari temizlemek icin strip() kullanacagiz.
        self.ad = ad.strip()
        self.baslik = baslik.strip() if baslik else "Dr."
        self.universite = universite.strip()
        #Konuları normalize ederek tekrarları eliyoruz.
        self.konular = list(dict.fromkeys([normalize_konu(k) for k in konular if k.strip()]))
        self.bolum = bolum.strip() if bolum else "Bilgisayar Mühendisliği"

    #Cikti icin
    def __str__(self):
        return f"<Akademik: {self.baslik} {self.ad} ({self.universite}) - {len(self.konular)} alan>"

class VeriYukleyici:
    #eksik satirlari okuyup, eksik veya hatalı verileri yakalayıp raporlamak icin olusturulan sinif
    def __init__(self):
        self.hatalar = [] #Hatali kayitlari tutar
        self.toplam_okunan = 0 #toplam satir sayisi
        self.yeni_kayitlar = 0 #basariyla okunan kayit sayisi
        self.eksik_alan = 0 #eksik alanlarin sayisi
        self.tekrar_kayit = 0 #tekrar eden kayit sayisi
        self.gorulen_kayitlar = set() #gorulen (ad, universite) kayitlarini tutar

    #Ham veriyi dogrular
    def kaydi_dogrula(self, ham_veri: dict, satir_no: int):
        ad = ham_veri.get("name", "").strip() #isim yoksa bos doner
        universite = ham_veri.get("university", "").strip() #universite yoksa bos doner
        konular = ham_veri.get("topics", []) #konu yoksa bos doner

        #Isim kontrolu
        if not ad:
            self.eksik_alan += 1
            self.hatalar.append(f"Satır #{satir_no}: Akademisyen adı eksik veya boş!")
            return None

        #Univeriste kontrolu
        if not universite:
            self.eksik_alan += 1
            self.hatalar.append(f"Satır #{satir_no} ({ad}): Üniversite adı eksik!")
            return None

        #Konu kontrolu
        if not konular or not isinstance(konular,list):
            self.eksik_alan +=1
            self.hatalar.append(f"Satır #{satir_no} ({ad}): En az 1 çalışma alanı olmalıdır, liste boş!")
            return None

        #Tekrar eden kayit kontrolu
        anahtar = (ad.lower(), universite.lower()) #kucuk harfe cevirip anahtar olusturur
        if anahtar in self.gorulen_kayitlar: #anahtar set icinde var mi diye bakar
            self.tekrar_kayit += 1 #varsa tekrar sayisini artirir
            self.hatalar.append(f"Satir #{satir_no} ({ad} - {universite}): Tekrar eden kayit bulundu!") #tekrar eden kayitlari hata olarak alir
            return None
        self.gorulen_kayitlar.add(anahtar) #gorulen kayitlari set icine ekler
        
        #Hata yoksa Akademik sınıfından nesne olusturup doner
        self.yeni_kayitlar +=1
        return Akademik(
            ad=ad,
            baslik=ham_veri.get("title", ""),
            universite=universite,
            konular=konular,
            bolum=ham_veri.get("department", ""),
        )

    #JSON dosyasini acar ve temiz kayitlari listeye ekler
    def dosya_oku(self, dosya_yolu: str):
        #her okumada hata ve sayac listesini sifirlamak icin
        self.hatalar.clear()
        self.gorulen_kayitlar.clear()
        self.toplam_okunan = self.yeni_kayitlar = self.eksik_alan = self.tekrar_kayit = 0

        if not os.path.exists(dosya_yolu): #dosya yoksa hata verir
            raise FileNotFoundError(f"Hata: Dosya bulunamadı {dosya_yolu}")

        #Dosya uzantisina gore JSON ve CSV olarak oku
        if dosya_yolu.lower().endswith(".json"): #dosyanin json formatinda oldugunu kontrol eder
            with open(dosya_yolu, "r", encoding="utf-8") as f:
                veriler = json.load(f)
        elif dosya_yolu.lower().endswith(".csv"): #dosyanin csv formatinde oldugunu kontrol eder
            veriler = []
            with open(dosya_yolu, "r", encoding="utf-8", newline="") as f:
                okuyucu =csv.DictReader(f)
                for satir in okuyucu: #her satiri okur
                    ham_konular = satir.get("topics", "") #konu yoksa bos doner
                    satir["topics"] = [k.strip() for k in ham_konular.split(";") if k.strip()] #CSV'de ; ile ayrlan verileri listeye cevirmek icin
                    veriler.append(satir) #satirlari listeye ekler
        else:
            raise ValueError("Desteklenmeyen dosya formatı! Sadece .json ve .csv dosyaları desteklenmektedir.")

        self.toplam_okunan = len(veriler) #okunan kayitlarin sayisi
        temiz_akademisyenler = []

        #kayitlari dogrulamak icin
        for i, kayit in enumerate(veriler, start=1): #enumerate ile kayitlari sira numarasi ile aliriz
            akademisyen = self.kaydi_dogrula(kayit, i) #her kaydi sirayla dogrular
            if akademisyen is not None: #kayit dogruysa
                temiz_akademisyenler.append(akademisyen) #listeye ekler
            
        return temiz_akademisyenler

    #Proje gereksinimi olan zorunlu rapor bolumu yazdirmak icin
    def rapor_yazdir(self):
        print("\n" + "="*55) #Guzel gozukmesi icin
        print(" --- VERİ DOĞRULAMA VE HATA RAPORU --- ")
        print("="*55) #Guzel gozukmesi icin
        print(f"Toplam İncelenen Kayıt: {self.toplam_okunan}")
        print(f"Başarıyla Yüklenen: {self.yeni_kayitlar}")
        print(f"Ayıklanan Hatalı Kayıt: {len(self.hatalar)}")
        print(f"Eksik Alanlar: {self.eksik_alan}")
        print(f"Tekrar Eden Kayıt: {self.tekrar_kayit}")

        if self.hatalar:
            print("\n !!! TESPİT EDİLEN HATALI EKSİK / HATALI SATIRLAR !!! \n")
            for hata in self.hatalar:
                print(f"{hata}")
        else:
            print("\n✅ Veri setindeki tüm kayıtlar geçerli! Hiçbir eksik veya hatalı kayıt bulunamadı.")
            print("="*55 + "\n") #Guzel gozukmesi icin
            print(f"Toplam Akademisyen Sayısı: {self.yeni_kayitlar}\n")

#Test etmek icin
if __name__ == "__main__":
    yukleyici = VeriYukleyici()
    
    #json verilerini okuma ve dogrulama
    print(">>> 1) JSON DOSYASI TEST EDİLİYOR <<<")
    json_listesi = yukleyici.dosya_oku("data/academics.json")
    yukleyici.rapor_yazdir()

    #csv verilerini okuma ve dogrulama
    print(">>> 2) CSV DOSYASI TEST EDİLİYOR <<<")
    csv_listesi = yukleyici.dosya_oku("data/academics.csv")
    yukleyici.rapor_yazdir()


        
        