import json
import os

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
    return konu_name.strip().title() #yoksa baslik formatinda dondur

#Nesne yönelimli veri modeli
class Akademik:
    def __init__(self, ad:str, baslik:str, universite:str, konular:str, bolum:str="Bilgisayar Mühendisliği"):
        #Bosluklari temizlemek icin strip() kullanacagiz.
        self.ad = ad.strip()
        self.baslik = baslik.strip() if baslik else "Dr."
        self.universite = universite.strip()
        #Konuları normalize ederek tekrarları eliyoruz.
        self.konular = list(dict.fromkeys([normalize_konu(k) for k in konular if k.strip()]))
        self.bolum = bolum.strip()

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

    def kaydi_dogrula(self, ham_veri: dict, satir_no: int):
        ad = ham_veri.get("name", "").strip()
        universite = ham_veri.get("university", "").strip()
        konular = ham_veri.get("topics", [])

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
        self.hatalar.clear()
        temiz_akademisyenler = []

        if not os.path.exists(dosya_yolu):
            raise FileNotFoundError(f"Hata: Dosya bulunamadı {dosya_yolu}")

        with open(dosya_yolu, "r", encoding="utf-8") as f:
            veriler = json.load(f)

        self.toplam_okunan = len(veriler)

        #Hangi kaydin bozuk veya eksik oldugunu bulmak icin
        for i, kayit in enumerate(veriler, start=1):
            akademisyen = self.kaydi_dogrula(kayit, i)
            if akademisyen is not None:
                temiz_akademisyenler.append(akademisyen)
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

        if self.hatalar:
            print("\n !!! TESPİT EDİLEN HATALI EKSİK / HATALI SATIRLAR !!! \n")
            for hata in self.hatalar:
                print(f"{hata}")
        else:
            print("\n✅ Veri setindeki tüm kayıtlar geçerli! Hiçbir eksik veya hatalı kayıt bulunamdı.")
            print("="*55 + "\n") #Guzel gozukmesi icin
            print(f"\nAkademisyen Sayısı: {self.yeni_kayitlar}")

#Test etmek icin
if __name__ == "__main__":
    yukleyici = VeriYukleyici()
    hoca_listesi = yukleyici.dosya_oku("data/academics.json")
    yukleyici.rapor_yazdir()


        
        