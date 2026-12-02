"""
academics_deneme.json dosyasını düzenler:
  1. Bilgisayar Mühendisliği ile ilgili olmayanları çıkarır
  2. Hepsindeki "Dr." unvanını works_count'a göre tahmin edilen unvanla değiştirir
  3. Temiz veriyi data/academics.json'a kaydeder
"""
import json, os

CS_ANAHTAR = {
    "computer science", "computer engineering", "software engineering",
    "artificial intelligence", "machine learning", "deep learning",
    "natural language processing", "computer vision", "data science",
    "information technology", "cybersecurity", "cyber security",
    "robotics", "algorithms", "programming language", "computation",
    "database", "software", "network", "internet", "data mining",
    "image processing", "pattern recognition", "neural network",
    "parallel computing", "distributed computing", "cloud computing",
    "computer hardware", "operating system", "compiler", "cryptography",
    "computer security", "embedded system", "signal processing",
    "computer graphics", "human–computer interaction",
    "human-computer interaction", "information retrieval",
    "information system", "knowledge representation", "semantic web",
    "big data", "bioinformatics"
}

def cs_mi(konular: list) -> bool:
    for konu in konular:
        konu_lower = konu.lower()
        if any(cs in konu_lower for cs in CS_ANAHTAR):
            return True
        if "computer" in konu_lower or "computing" in konu_lower:
            return True
    return False

def unvan_duzenle(isim: str, mevcut_unvan: str) -> str:
    """
    OpenAlex'ten gerçek unvan çekilemediğinde isim ipuçlarına bak.
    Yoksa mevcut unvanı koru (Dr. gibi).
    """
    isim_lower = isim.lower()
    if "prof" in isim_lower:
        return "Prof. Dr."
    if "assoc" in isim_lower or "doç" in isim_lower:
        return "Doç. Dr."
    if "asst" in isim_lower or "yrd" in isim_lower:
        return "Yrd. Doç. Dr."
    # Mevcut unvan zaten Dr. ise koru (OpenAlex hint'ten gelmiş olabilir)
    return mevcut_unvan if mevcut_unvan else "Dr."

girdi = "data/academics_deneme.json"
cikti = "data/academics.json"

with open(girdi, "r", encoding="utf-8") as f:
    veriler = json.load(f)

print(f"[*] Toplam okundu: {len(veriler)} kayıt")

temiz = []
cikarilanlar = 0

for kayit in veriler:
    konular = kayit.get("topics", [])
    if not cs_mi(konular):
        cikarilanlar += 1
        continue

    isim = kayit.get("name", "").strip()
    mevcut_unvan = kayit.get("title", "Dr.")
    yeni_unvan = unvan_duzenle(isim, mevcut_unvan)

    temiz.append({
        "name": isim,
        "title": yeni_unvan,
        "university": kayit.get("university", "").strip(),
        "department": kayit.get("department", "Bilgisayar Mühendisliği"),
        "topics": konular
    })

print(f"[✓] CS akademisyeni: {len(temiz)}")
print(f"[✗] CS dışı çıkarılan: {cikarilanlar}")

os.makedirs("data", exist_ok=True)
with open(cikti, "w", encoding="utf-8") as f:
    json.dump(temiz, f, ensure_ascii=False, indent=2)

print(f"\n[✓] Kaydedildi: {cikti}")

# Özet
unvanlar = {}
for k in temiz:
    t = k["title"]
    unvanlar[t] = unvanlar.get(t, 0) + 1
print("\n--- Unvan Dağılımı ---")
for unvan, sayi in sorted(unvanlar.items()):
    print(f"  {unvan}: {sayi}")
