# Graf yapısı oluşturmak için kullanılan sınıf. 
# Bu sınıftan istediğimiz kadar graf oluşturulabiliriz. 
# Grafın adı, komşuları ve tipini tutar.
class Graph:
    def __init__(self,ad:str="Graf"): #Graph ("Akademisyen -Alan ") yazıldığında otomatik çalışır. Kurucu metot. 
        self.ad = ad
        self._komsular = {}
        self._tip ={}

    # DÜĞÜM İŞLEMLERİ
    
    def dugum_ekle(self,dugum:str , tip:str = "genel") -> None:
        # Düğüm varsa hiçbir şey yapmaz.
        # Aynı alan 20 akademisyende geçse bile tek düğüm olur, komşuları da silinmez.
        if dugum not in self ._komsular: # Düğüm ekleme metodu. Düğüm adı parametre olarak alınır.
            self ._komsular[dugum] = {}  # Düğümün komşularını tutmak için boş bir sözlük oluşturur.
            self ._tip[dugum] = tip
    
    # Olmayan bir akademisyen adı girilirse çökmesin diye kontrol edilir.
    def dugum_var_mi(self,dugum:str) -> bool:
        return dugum in self._komsular 
    
    # Düğüm isimlerini liste olarak verir.
    def dugumler(self) -> list:
        return list(self._komsular.keys())
    
    def dugum_tipi(self,dugum:str) -> str:
        return self._tip.get(dugum, "genel") #Düğüm yoksa hata vermez
    
    def tipe_gore_dugumler(self,tip:str) -> list: # tipe_gore_dugumler("akademisyen") sadece akademisyenleri verir.
        return [d for d, t in self._tip.items() if t == tip]
    
    # KENAR İŞLEMLERİ
    
    def kenar_ekle(self, a: str, b: str, agirlik: float= 1) -> None:
        if a==b:
            return         # Kendi kendine kenar eklenmez.
        self.dugum_ekle(a) # Düğüm yoksa ekler.
        self.dugum_ekle(b) # Düğüm yoksa ekler.
        self._komsular[a][b] = agirlik 
        self._komsular[b][a] = agirlik #Yönsüz graf için. Yani a-b ve b-a aynı kenardır.
    
    def agirlik_artir(self, a: str, b: str, miktar: float= 1) -> None:
        # Kenar yoksa 1 ile oluşturur, sadece var olan kenarın ağırlığını artırır.
        if a==b:
            return 
        yeni = self.agirlik(a,b) + miktar
        self.kenar_ekle(a,b,yeni) # Önce mevcut ağırlığı okur üstüne ekler,sonra kenar ekle ile üstüne yazar.
    
    # Önce a grafta mı diye bakar sonra b onun komşusu mu diye bakar.
    def kenar_var_mi(self, a: str, b: str) -> bool:
        return a in self._komsular and b in self._komsular[a]
    
    def agirlik(self, a: str, b: str) -> float:
        return self._komsular.get(a, {}).get(b, 0) # Kenar yoksa 0 döner.
    
    # SORGULAR

    def komsular(self, dugum: str) -> dict:
        return self._komsular.get(dugum, {}) # Düğüm yoksa boş sözlük döner.
    
    def derece(self, dugum: str) -> int:
        return len(self.komsular(dugum))     # Düğümün komşu sayısı döner.
    
    def dugum_sayisi(self) -> int:
        return len(self._komsular)           # Grafın düğüm sayısı döner.
    
    def kenar_sayisi(self) -> int:
        return sum(len(komsular) for komsular in self._komsular.values()) // 2 # Her kenar 2 tarafta da olduğu için 2'ye böleriz.
    
    def kenarlar(self) -> list:
        eklenen_kenarlar, kenar_listesi = set(), []
        for a, komsular in self._komsular.items():
            for komsu , agirlik in komsular.items():
                kenar_cifti = frozenset([a, komsu]) # Kenar çiftini sırasız olarak saklamak için frozenset kullanılır.
                if kenar_cifti not in eklenen_kenarlar:
                    kenar_listesi.append((a, komsu, agirlik))
                    eklenen_kenarlar.add(kenar_cifti)
        return kenar_listesi

    def __str__(self):
        return (f"{self.ad} Grafı: {self.dugum_sayisi()} düğüm, {self.kenar_sayisi()} kenar")
    

if __name__ == "__main__":
    g = Graph("Test")
    g.kenar_ekle("Ayse", "Machine Learning")
    g.kenar_ekle("Can", "Machine Learning")
    g.agirlik_artir("Ayse", "Can")
    g.agirlik_artir("Ayse", "Can")
    print(g)
    print("Ayse komsulari:", g.komsular("Ayse"))
    print("ML derecesi:", g.derece("Machine Learning"))