# 🎓 Akademik Uzmanlık Ağı (Academic Expertise Network)

**2026–2027 Bursa Teknik Üniversitesi — Bilgisayar Mühendisliği Bölümü**  
**Python Programlama Dönem Projesi**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Üniversite](https://img.shields.io/badge/%C3%9Cniversite-39-0D9488?style=flat-square)
![Akademisyen](https://img.shields.io/badge/Akademisyen-393-2563EB?style=flat-square)
![Çalışma Alanı](https://img.shields.io/badge/%C3%87al%C4%B1%C5%9Fma%20Alan%C4%B1-448-D97706?style=flat-square)
![Bonus](https://img.shields.io/badge/Bonus-Alan%20Hiyerar%C5%9Fisi%20%2B%20Vis.js-E11D48?style=flat-square)

Türkiye'deki **39 üniversitenin** Bilgisayar Mühendisliği (CS–CENG) bölümlerinde görev yapan **393 akademisyenin** çalışma alanlarını hibrit yöntemlerle (Web Scraping + OpenAlex API) toplayan, sıfırdan geliştirilen **OOP graf veri yapıları** ile modelleyen, graf algoritmalarıyla analiz eden ve **statik + etkileşimli** olarak görselleştiren Python uygulamasıdır.

---

## 🗺️ Proje Mimarisi

```mermaid
flowchart LR
    A["Web Scraping<br/>6 BS4 + 3 Selenium"] --> C["OpenAlex Zenginleştirme<br/>(konu_doldur.py)"]
    B["OpenAlex API<br/>30 Üniversite (CS Filtreli)"] --> D["Birleştirme & Normalizasyon<br/>(veri_birlestir.py)"]
    C --> D
    D --> E["academics.json & .csv<br/>(39 Üni · 393 Hoca · 448 Alan)"]
    E --> F["OOP Veri Katmanı<br/>(VeriYukleyici & Akademik)"]
    F --> G["Özel Graph Sınıfı & 4 Graf<br/>(graf_yapisi.py, graf_olusturucu.py)"]
    G --> H["10 Sorgu & Performans<br/>(algoritmalar.py, sorgular.py, performans.py)"]
    G --> I["Hiyerarşi, Görsel & CLI<br/>(hiyerarsi.py, gorsellestirici.py, main.py)"]
```

---

## 📊 Veri Seti Özeti

Veri toplama süreci doğruluk ve kapsamı birleştiren **hibrit** bir yaklaşımla yürütülmüştür:

| Kaynak                                | Yöntem                                      | Kapsam                                                         | Final Kayıt |
| ------------------------------------- | ------------------------------------------- | -------------------------------------------------------------- | ----------: |
| **Statik Üniversite Sayfaları**       | `requests` + **BeautifulSoup**              | ODTÜ, Boğaziçi, BTÜ, Bursa Uludağ, Marmara, TOBB ETÜ _(6 üni)_ |         107 |
| **Dinamik (JS) Üniversite Sayfaları** | **Selenium (Headless Chrome)** + BS4        | İTÜ, GTÜ, YTÜ _(3 üni)_                                        |          75 |
| **Akademik Katalog**                  | **OpenAlex REST API** _(3 katmanlı filtre)_ | Türkiye'deki diğer 30 üniversite                               |         211 |
| **TOPLAM**                            | **JSON & CSV (%100 senkron, 0 hata)**       | **39 Üniversite · 448 Benzersiz Çalışma Alanı**                |     **393** |

- **Dil Standardı:** Akademisyen adları orijinal (TR karakterli), üniversite adları resmî Türkçe (`39/39`), unvanlar Türkçe (`Prof. Dr.`, `Doç. Dr.` vb.), çalışma alanları ortak İngilizce standartta (`161` Türkçe web konusu İngilizceye normalize edilmiştir).
- **Gürültü Ayıklama:** OpenAlex kayıtlarında en az 3 farklı yıl + 2020 sonrası aktiflik filtresi (`gercek_kurum_uyesi_mi`), Eğitim/Psikoloji/Tıp kara listesi (`CS_DISI_KELIMELER`) ve aşırı genel kavram filtresi (`ELENECEK`) uygulanmıştır.

---

## 🕸️ Kurulan 4 Graf Yapısı

Tüm graflar harici graf kütüphanesi kullanılmadan, iç içe sözlük tabanlı yönsüz [`Graph`](src/graf_yapisi.py) sınıfı ile kurulmuştur:

| #   | Graf                      | Düğümler           | Kenar                             | Ağırlık             | Gerçek Boyut            |
| --- | ------------------------- | ------------------ | --------------------------------- | ------------------- | ----------------------- |
| 1   | **Akademisyen–Alan**      | Akademisyen + Alan | Akademisyen ↔ çalıştığı alan      | Yok (`1`)           | 840 düğüm · 1.626 kenar |
| 2   | **Akademisyen Benzerlik** | Akademisyenler     | ≥1 ortak alanı olan 2 hoca        | **Jaccard** (`0–1`) | 392 düğüm · 6.158 kenar |
| 3   | **Alan–Alan**             | Çalışma Alanları   | Aynı hocada görülen 2 alan        | Birlikte görülme    | 448 düğüm · 1.983 kenar |
| 4   | **Üniversite–Alan**       | Üniversite + Alan  | Üniversite ↔ hocalarının alanları | Akademisyen sayısı  | 487 düğüm · 1.233 kenar |

---

## ⚡ Özellikler ve Komut Satırı Menüsü (`src/main.py`)

Uygulama `0–17` arası seçeneklerle tüm zorunlu özellikleri ve 2 bonus özelliği tek menüde sunar:

- **Temel & Graf Sorguları (1–12):**
  - **1–3:** Alanda çalışan akademisyenler · Akademisyenin çalışma alanları · Üniversitedeki akademisyenler
  - **4–6:** **BFS ile en kısa bağlantı yolu** (`O(V + E)`) · Merkezi düğümler (derece) · **Bağlantılı bileşenler** (10 bileşen; en büyük grup 323 akademisyen — `%82.4`)
  - **7–8:** Bir akademisyene en benzer 5 akademisyen (Jaccard) · Üniversitelerin güçlü alanları
  - **9–12:** Benzer üniversite çiftleri · Üniversiteler arası işbirliği önerileri · Nadir alanlar (`≤2` üni) · Danışman önerisi (Jaccard + üniversite filtresi)
- **Görselleştirme (13–15):**
  - **Matplotlib + NetworkX:** Genel ağ görünümü (`spring_layout`, boyut = derece) ve seçilen düğümün yakın çevresi (`ego_graph` alt grafı)
  - **⭐ Bonus 1 — Etkileşimli Ağ (Vis.js HTML):** Tarayıcıda açılan, yakınlaştırılabilir, arama/odaklanma, tür filtresi, fizik aç/kapat ve tıklanan düğümün komşularını gösteren etkileşimli ağ
- **Performans Ölçümü (16):** Brute Force `O(N²)` vs. Inverted Index süre karşılaştırması
- **⭐ Bonus 2 — Hiyerarşili Danışman Önerisi (17):** 9 ana kategori üzerinde 4 kademeli ağırlıklı puanlama (`+1.00` tam eşleşme, `+0.75` regex kavram içerme, `+0.50` üst-alt hiyerarşi, `+0.25` kardeş alan)

---

## 📈 Performans Karşılaştırması (`src/performans.py`)

`time.perf_counter()` ile gerçek ve sentetik veri setlerinde iki benzerlik hesaplama yönteminin karşılaştırması:

| Veri Seti                  | Brute Force (ms) | Inverted Index (ms) | Karşılaştırılan Çift |   Hızlanma |
| -------------------------- | ---------------: | ------------------: | -------------------: | ---------: |
| **Gerçek Veri (393 kişi)** |            41.57 |                5.50 |       76.636 → 6.159 |  **7.56x** |
| **Sentetik (500 kişi)**    |            51.92 |                2.10 |      124.750 → 2.471 | **24.67x** |
| **Sentetik (1.000 kişi)**  |           204.22 |                7.53 |      499.500 → 9.952 | **27.11x** |

---

## 📂 Proje Klasör Yapısı

```text
academic-expertise-network/
├── data/
│   ├── academics.json            # Final birleştirilmiş ve standartlaştırılmış veri (393 kayıt)
│   ├── academics.csv             # Final CSV verisi (JSON ile birebir senkron)
│   ├── web_scraped.json          # 9 üniversiteden ham web scraping çıktısı (238 kayıt)
│   ├── web_scraped_zengin.json   # Eksik konuları OpenAlex ile doldurulmuş web verisi
│   └── openalex_verisi.json      # 30 üniversitenin filtrelenmiş OpenAlex verisi (211 kayıt)
├── src/
│   ├── web_scraper.py            # BeautifulSoup (6 üni) + Selenium (3 üni) kazıyıcı
│   ├── konu_doldur.py            # Web verisindeki boş konuları OpenAlex ile doldurma
│   ├── openalex_cekici.py        # 30 üniversite için gürültü filtreli OpenAlex çekici
│   ├── veri_birlestir.py         # Birleştirme, TR üni / EN konu normalizasyonu, JSON+CSV üretimi
│   ├── veri_yukleme.py           # Akademik & VeriYukleyici (JSON/CSV okuma, doğrulama raporu)
│   ├── graf_yapisi.py            # Sıfırdan yönsüz/ağırlıklı Graph sınıfı
│   ├── graf_olusturucu.py        # 4 grafın kurulumu ve Jaccard hesabı
│   ├── algoritmalar.py           # Sorgu 1–5 (Temel, BFS, Derece, Bağlı Bileşen, Benzerlik)
│   ├── sorgular.py               # Sorgu 6–10 (Üni güçlü alan, İşbirliği, Nadir, Danışman)
│   ├── performans.py             # Brute Force vs. Inverted Index süre ve doğruluk testi
│   ├── hiyerarsi.py              # Bonus: Alan hiyerarşisi ile 4 kademeli danışman önerisi
│   ├── gorsellestirici.py        # Matplotlib/NetworkX PNG ve Bonus Vis.js HTML görselleri
│   └── main.py                   # 0–17 etkileşimli komut satırı arayüzü (CLI)
└── README.md
```

---

## 🚀 Kurulum ve Çalıştırma

### 1. Depoyu Klonlayın

```bash
git clone https://github.com/zzeynephacioglu/academic-expertise-network.git
cd academic-expertise-network
```

### 2. Gerekli Kütüphaneleri Kurun

```bash
pip3 install requests beautifulsoup4 selenium matplotlib networkx scipy
```

> _Not: Yalnızca mevcut veri setiyle CLI uygulamasını ve görselleştirmeyi çalıştırmak için `matplotlib`, `networkx` ve `scipy` yeterlidir. Veri toplama scriptlerini yeniden çalıştırmak isterseniz `requests`, `beautifulsoup4` ve `selenium` gerekir._

### 3. Uygulamayı Başlatın

> ⚠️ `src/main.py` göreli dosya yolu (`../data/academics.json`) kullandığı için `src/` klasörü içinden çalıştırılmalıdır:

```bash
cd src
python3 main.py
```

Üretilen PNG ve Vis.js HTML görselleri otomatik olarak proje kökündeki `outputs/` klasörüne kaydedilir.

### (Opsiyonel) Veri Toplama Hattını Baştan Çalıştırma

```bash
# Proje kök dizininden:
python3 src/web_scraper.py
export OPENALEX_API_KEY="istege_bagli_anahtar"
python3 src/konu_doldur.py
python3 src/openalex_cekici.py
python3 src/veri_birlestir.py
python3 src/veri_yukleme.py
```

---

## 👥 Proje Ekibi ve Görev Dağılımı

| Ekip Üyesi                           | Sorumluluk Alanı                                                                     | Modüller                                                                                         |
| ------------------------------------ | ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------ |
| **Zeynep Hacıoğlu** _(1. Kişi)_      | Veri Toplama (Web Scraping + OpenAlex), Temizleme, Normalizasyon ve OOP Veri Katmanı | `web_scraper.py`, `konu_doldur.py`, `openalex_cekici.py`, `veri_birlestir.py`, `veri_yukleme.py` |
| **Ayşe Şevval Çokaslan** _(2. Kişi)_ | Özel Graf Yapısı, 4 Graf Kurulumu, 10 Sorgu ve Performans Ölçümü                     | `graf_yapisi.py`, `graf_olusturucu.py`, `algoritmalar.py`, `sorgular.py`, `performans.py`        |
| **Meryem Dinçer** _(3. Kişi)_        | Bonus Alan Hiyerarşisi, Matplotlib & Vis.js Görselleştirme ve CLI Arayüzü            | `hiyerarsi.py`, `gorsellestirici.py`, `main.py`                                                  |

---

## 🔒 Gizlilik ve Etik

- **Kişisel Veri Koruması:** Proje kuralları gereği yalnızca kamuya açık 5 akademik alan (`name`, `title`, `university`, `department`, `topics`) saklanmıştır. E-posta, telefon numarası, oda bilgisi ve fotoğraf kesinlikle toplanmamıştır.
- **API Güvenliği:** OpenAlex API anahtarı kaynak koda gömülmemiş, ortam değişkeni (`OPENALEX_API_KEY`) üzerinden okunmuştur.
