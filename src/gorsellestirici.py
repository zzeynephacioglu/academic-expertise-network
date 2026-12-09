import json
import os
import sys
import webbrowser

import matplotlib.pyplot as plt
import networkx as nx

# src/ içindeki diğer modüllerin sorunsuz içe aktarılması için klasörü sys.path'e ekler
_SRC_DIZIN = os.path.dirname(os.path.abspath(__file__))
if _SRC_DIZIN not in sys.path:
    sys.path.insert(0, _SRC_DIZIN)

from graf_olusturucu import tum_graflari_kur
from veri_yukleme import VeriYukleyici

#Üretilen png ve html görsellerinin kaydedileceği klasör yolu
VARSAYILAN_CIKTI_KLASORU = os.path.join(_SRC_DIZIN, "..", "outputs")

RENK_HARITASI = {
    #düğüm türlerine göre görsellerde kullanılacak hex renk kodları
    "akademisyen": "#E45AA6",
    "alan": "#720808",         
    "universite": "#04193A",  
    "genel": "#3CAECE",       
}

def tr_kucuk(metin: str) -> str:
    #Türkçe İ/I harflerinde aramanın bozulmaması için küçük harfe çevirir.
    return metin.strip().replace("İ", "i").replace("I", "ı").lower()

def nx_grafa_cevir(ozel_graf) -> nx.Graph:
    #zaten bir networkX grafırsa doğrudan geri  döner
    if isinstance(ozel_graf, nx.Graph):
        return ozel_graf

    G = nx.Graph() #boş bir networkX grafı oluşturduk
    for dugum in ozel_graf.dugumler():
        #özel graftaki her düğümü tek tek alır ve grafa ekler.
        G.add_node(dugum, tur=ozel_graf.dugum_tipi(dugum)) #düğümün türünü düğüme kaydeder.
    for u, v, agirlik in ozel_graf.kenarlar():
        #özel graftaki tüm bağlantıları ağırlığıyla networkX kenarına dönnüştürür
        #u:başlangıç uç, v: bitiş uç
        G.add_edge(u, v, weight=agirlik)
    return G

#Etkileşimli ağ sayfasının arayüzünü; arama, filtreleme, fizik, odaklama kontrollerini ve düğüme tıklandığında sağ panelde komşuların gösterilmesini sağlar
_VISJS_SABLON = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <title>__BASLIK__</title>
  <script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
  <style>
    * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, sans-serif; }
    body { margin: 0; background: #ffffff; color: #0f172a; display: flex; flex-direction: column; height: 100vh; }
    header {
      padding: 10px 18px; background: #f8fafc; border-bottom: 1px solid #cbd5e1;
      display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
    }
    header h2 { margin: 0; font-size: 17px; color: #0f172a; }
    .araclar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    input, select, button {
      padding: 6px 10px; border-radius: 6px; border: 1px solid #94a3b8;
      background: #ffffff; color: #0f172a; font-size: 13px;
    }
    button { background: #111827; border-color: #111827; color: #ffffff; cursor: pointer; font-weight: 600; }
    button:hover { background: #1f2937; }
    main { flex: 1; display: flex; min-height: 0; }
    #ag { flex: 1; height: 100%; background: #ffffff; }
    aside {
      width: 310px; background: #f8fafc; border-left: 1px solid #cbd5e1;
      padding: 14px; overflow-y: auto; font-size: 13px; color: #0f172a;
    }
    ul { padding-left: 18px; line-height: 1.5; }
    .ozet { font-size: 12px; color: #475569; margin-top: 2px; }
  </style>
</head>
<body>
  <header>
    <div>
      <h2>__BASLIK__</h2>
      <div class="ozet" id="ozet"></div>
    </div>
    <div class="araclar">
      <input type="text" id="arama" placeholder="Düğüm ara (isim / alan / üni)..." />
      <button onclick="dugumAra()">Odaklan</button>
      <button onclick="aramayiSifirla()">Sıfırla</button>
      <select id="tur-filtresi" onchange="turFiltrele()">
        <option value="hepsi">Tüm Tipler</option>
        <option value="akademisyen">Akademisyen</option>
        <option value="alan">Çalışma Alanı</option>
      </select>
      <button onclick="fizikDegistir()">Fizik Aç/Kapat</button>
      <button onclick="network.fit()">Tümünü Sığdır</button>
    </div>
  </header>
  <main>
    <div id="ag"></div>
    <aside>
      <h3 style="margin-top:0;">Düğüm Detayı</h3>
      <div id="detay">Bilgilerini ve bağlantılarını görmek için ağdaki bir düğüme tıklayın.</div>
    </aside>
  </main>
  <script>
    const hamDugumler = __NODES__;
    const hamKenarlar = __EDGES__;
    const nodes = new vis.DataSet(hamDugumler);
    const edges = new vis.DataSet(hamKenarlar);
    let fizikAktif = true;

    document.getElementById("ozet").innerText = `Düğüm: ${hamDugumler.length} | Kenar: ${hamKenarlar.length}`;

    const network = new vis.Network(
      document.getElementById("ag"),
      { nodes, edges },
      {
        nodes: { shape: "dot", font: { color: "#0f172a", size: 12 } },
        edges: { color: { color: "#94a3b8", highlight: "#111827" } },
        physics: {
          enabled: true,
          stabilization: { iterations: 120 },
          barnesHut: { gravitationalConstant: -3200, springLength: 120 }
        },
        interaction: { hover: true, navigationButtons: true }
      }
    );

    network.on("click", function(params) {
      if (params.nodes.length === 0) return;
      const id = params.nodes[0];
      const secilen = nodes.get(id);
      const komsular = network.getConnectedNodes(id);
      const komsuHtml = komsular.slice(0, 40).map(k => `<li>${nodes.get(k)?.label || k}</li>`).join("");
      document.getElementById("detay").innerHTML = `
        <p><strong>Ad:</strong> ${secilen.label}</p>
        <p><strong>Tür:</strong> ${secilen.tur}</p>
        ${secilen.uni ? `<p><strong>Üniversite:</strong> ${secilen.uni}</p>` : ""}
        <p><strong>Bağlantı Sayısı:</strong> ${komsular.length}</p>
        <strong>Bağlı Düğümler:</strong>
        <ul>${komsuHtml}</ul>
      `;
    });

    function aramayiSifirla() {
      nodes.update(hamDugumler.map(d => ({
        id: d.id,
        opacity: 1,
        font: { color: "#0f172a" }
      })));
      edges.update(hamKenarlar.map(e => ({
        id: e.id,
        color: { color: "#94a3b8", highlight: "#111827" }
      })));
      network.unselectAll();
    }

    function dugumAra() {
      const aranan = document.getElementById("arama").value.trim().toLowerCase();
      if (!aranan) {
        aramayiSifirla();
        return;
      }

      const eslesenler = hamDugumler.filter(d =>
        d.label.toLowerCase().includes(aranan) ||
        (d.uni && d.uni.toLowerCase().includes(aranan))
      );

      if (eslesenler.length === 0) {
        alert("Eşleşen düğüm bulunamadı.");
        return;
      }

      const eslesenSet = new Set(eslesenler.map(d => d.id));

      nodes.update(hamDugumler.map(d => {
        const eslesti = eslesenSet.has(d.id);
        return {
          id: d.id,
          opacity: eslesti ? 1 : 0.15,
          font: { color: eslesti ? "#000000" : "#cbd5e1" }
        };
      }));

      edges.update(hamKenarlar.map(e => {
        const bagli = eslesenSet.has(e.from) && eslesenSet.has(e.to);
        return {
          id: e.id,
          color: {
            color: bagli ? "#111827" : "rgba(148, 163, 184, 0.18)",
            highlight: "#111827"
          }
        };
      }));

      network.selectNodes(Array.from(eslesenSet));

      const listeHtml = eslesenler
        .slice(0, 50)
        .map(d => `<li>${d.label}${d.uni ? ` (${d.uni})` : ""}</li>`)
        .join("");

      document.getElementById("detay").innerHTML = `
        <p><strong>Eşleşen Düğüm Sayısı:</strong> ${eslesenler.length}</p>
        <ul>${listeHtml}</ul>
      `;
    }

    function turFiltrele() {
      const secim = document.getElementById("tur-filtresi").value;
      nodes.update(hamDugumler.map(d => ({
        id: d.id,
        hidden: secim !== "hepsi" && d.tur !== secim
      })));
    }

    function fizikDegistir() {
      fizikAktif = !fizikAktif;
      network.setOptions({ physics: { enabled: fizikAktif } });
    }
  </script>
</body>
</html>"""


class Gorsellestirici:
    def __init__(
        self,
        akademisyenler: list,
        graflar: dict = None,
        cikti_klasoru: str = VARSAYILAN_CIKTI_KLASORU,
    ):
        #Akademisyen listesini ve çıktı dizinini kaydeder ve oluşturur
        self.akademisyenler = akademisyenler
        self.cikti_klasoru = cikti_klasoru
        os.makedirs(self.cikti_klasoru, exist_ok=True)

        self._unvanli_ad = {
            ak.ad: f"{ak.baslik} {ak.ad}".strip()
            for ak in self.akademisyenler
        }
        self._uni_haritasi = {ak.ad: ak.universite for ak in self.akademisyenler}

        #graflar dışarıdan verilmediyse tum_graflari_kur ile kurar
        ozel_graflar = graflar if graflar is not None else tum_graflari_kur(akademisyenler)
        self.nx_graflar = {
            tur: nx_grafa_cevir(g) for tur, g in ozel_graflar.items() #her grafı nx.Graph nesnesini çevirir
        }
        #çevrilenler self.nx_graflar sözlüğünde depolanır ve self.gra olarak akademisyen-alanı referans alır
        self.graf = self.nx_graflar["akademisyen_alan"]

    def _etiket(self, dugum: str, graf: nx.Graph = None) -> str:
        #Bir düğümün görsel üzerinden gösterilecek metnini üretir
        ad_etiketi = self._unvanli_ad.get(dugum, str(dugum)) #akademisyense unvanlı ad, akademisyen değilse str(dugum) döner
        return ad_etiketi

    def _graf_getir(self, graf_turu: str) -> nx.Graph:
        #İstenen türdeki grafı döndürür
        if graf_turu not in self.nx_graflar:
            #istenilen graf türü self.nx_graflar' ın keyleri arasında yoksa hata bloğuna girer. Böylece KeyError alınması önlenir
            gecerli = ", ".join(self.nx_graflar.keys()) #geçerli graf türlerini tek bir string haline getirir
            raise ValueError(f"Geçersiz graf türü '{graf_turu}'. Geçerliler: {gecerli}")
        return self.nx_graflar[graf_turu]

    def _spring_yerlesim(self, alt_G: nx.Graph, k: float = 0.25, iterasyon: int = 25) -> dict:
        #Düğümlerin çizimdeki konumlarını yay-kuvvet algoritmasıyla hesaplar
        try:
            #sabit seed ile her çalıştığında aynı düğüm koordinatları üretilir
            return nx.spring_layout(alt_G, k=k, iterations=iterasyon, seed=42)
        except ModuleNotFoundError as exc:
            #scipy kurulumu değilse kullanıcıya bildirilir.
            print("Uyarı! 'spring_layout' için 'scipy' paketi gereklidir.")
            raise RuntimeError("Yerleşim hesabı için 'scipy' kurulu değil.") from exc

    def _dugum_renkleri(self, alt_graf: nx.Graph, merkez: str = None) -> list:
        #Alt graftaki her düğüm için sırasıyla hex renk kodu listesi oluşturur
        renkler = []
        for dugum, ozellikler in alt_graf.nodes(data=True): 
            if merkez is not None and dugum == merkez:
                #merkez düğüm belirtilmiş ve mevcut düğümle eşleşiyorsa
                renkler.append("#E15759")
            else:
                #düğümün tür özelliğine göre RENK_HARITASI' ndan eşelşe rengi alır, yoksa varsayılan renk kullanılır
                renkler.append(RENK_HARITASI.get(ozellikler.get("tur", "genel"), "#422164"))
        return renkler

    def _legend_ekle(self, ax, alt_graf: nx.Graph) -> None:
        #görsellerin sağ üst köşesine renklerin ne işe yaradığını gösteren kutucuk oluşturulur
        etiketler = {
            "akademisyen": "Akademisyen",
            "alan": "Çalışma Alanı",
            "universite": "Üniversite",
            "genel": "Diğer",
        }
        mevcut_turler = {ozellikler.get("tur", "genel") for _, ozellikler in alt_graf.nodes(data=True)} #yalnızca çizilen alt grafta yer alan düğüm türlerini toplar
        for tur in sorted(mevcut_turler):
            #her tür için boş koordinatlarla sanal nokta eklenir ve renk anahtarı girdisi oluşturulur
            ax.scatter([], [], c=RENK_HARITASI.get(tur, "#9C755F"), label=etiketler.get(tur, tur), s=85)
        ax.legend(loc="upper right", frameon=True) #renk açıklama kutusunun sağ üst köşede çerçeveli olarak gözükmesi için

    def genel_ag_ciz(
        self,
        dosya_adi: str = "genel_ag.png",
        graf_turu: str = "akademisyen_alan",
        iterasyon: int = 25,
    ) -> str: 
        #istenilen graf türünü getirir, çizilecek düğüm yoksa boş graf hatası verir
        alt_G = self._graf_getir(graf_turu)
        if alt_G.number_of_nodes() == 0:
            raise ValueError("Çizilecek graf boş.")

        boyutlar = [20 + alt_G.degree(dugum) * 10 for dugum in alt_G.nodes()] #Her düğüm için taban boyuta bağlantı derecesinin 10 katını ekler, boyutu üretir
        renkler = self._dugum_renkleri(alt_G) #düğüm türüne karşılık gelen renk listesini tutar

        fig, ax = plt.subplots(figsize=(14, 14)) #genel ağ görünümü için 14x14 inç boyutunda figür ve eksen oluşturulur
        pos = self._spring_yerlesim(alt_G, k=0.25, iterasyon=iterasyon) #düğümlerin 2B yerleşim koordinatlarını yay-kuvvet lagoritmasıyla hesaplar
        nx.draw_networkx_edges(alt_G, pos, ax=ax, alpha=0.18, edge_color="#4D5051", width=0.6) #kenarları yarı saydam ve ince çizgilerle arka planda çizer
        nx.draw_networkx_nodes(
            alt_G, pos, ax=ax, node_size=boyutlar, node_color=renkler, alpha=0.9, edgecolors="#1F2937", linewidths=0.4
        ) #düğümleri hesaplanan boyut ve renklerle, kenarlık ekleyerek çizer

        #tüm etiketleri üst üste bindirmemek için en yüksek dereceli 25 düğümün etiket seçilir
        ust_etiketler = {
            dugum: self._etiket(dugum, alt_G)
            for dugum, _ in sorted(alt_G.degree, key=lambda x: x[1], reverse=True)[:25]
        }
        nx.draw_networkx_labels(alt_G, pos, labels=ust_etiketler, font_size=7.5, ax=ax) #en merkezi 25 düğümün metin etiketlerini koordinatlarına yerleştirir

        ax.set_aspect("equal") #eksen oranını eşitler
        ax.set_title(f"Genel Ağ ({graf_turu} | {alt_G.number_of_nodes()} düğüm, Boyut = Derece)") #görselin başlığı
        self._legend_ekle(ax, alt_G)
        ax.axis("off")#eksen çizgilerini gizler

        #görsel hedef klasöre kaydedilir ve Matplotlib figürü bellekten kapatılır
        yol = os.path.join(self.cikti_klasoru, dosya_adi)
        plt.savefig(yol, dpi=120, bbox_inches="tight")
        plt.close(fig)
        return yol

    def alt_graf_ciz(
        self,
        merkez: str,
        dosya_adi: str = "alt_graf.png",
        graf_turu: str = "akademisyen_alan",
        yaricap: int = 1,
    ) -> str:
        """Seçilen bir akademisyen, alan veya üniversitenin yakın çevresini (ego-graph) çizer."""
        G = self._graf_getir(graf_turu) #istenen grafı alır
        aranan = tr_kucuk(merkez) #merkez ifadesini çevirir

        #tam eşleşen ilk düğümü bulmak için düğümleri sırayla kontrol eder.
        eslesen = None
        for dugum in G.nodes():
            dugum_adi = tr_kucuk(str(dugum))
            dugum_etiketi = tr_kucuk(self._etiket(dugum, G))
            if dugum_adi == aranan or dugum_etiketi == aranan:
                eslesen = dugum
                break

        #tam eşleşme bulunamazsa kısmi (içinde geçen) eşleşme arar.
        if eslesen is None:
            for dugum in G.nodes():
                dugum_adi = tr_kucuk(str(dugum))
                dugum_etiketi = tr_kucuk(self._etiket(dugum, G))
                if aranan in dugum_adi or aranan in dugum_etiketi:
                    eslesen = dugum
                    break
        if eslesen is None:
            #hiçbiri eşleşmezse
            raise ValueError(f"'{merkez}' için '{graf_turu}' grafında düğüm bulunamadı.")

        ego = nx.ego_graph(G, eslesen, radius=yaricap) #yaricap mesafesindeki komşulardan oluşan alt grafı tutar
        boyutlar = [480 if dugum == eslesen else 140 + ego.degree(dugum) * 30 for dugum in ego.nodes()] #merkez düğümü 480, komşuları dereceye göre boyutlandırır
        renkler = self._dugum_renkleri(ego, merkez=eslesen) #düğüm renklerini belirler, merkez düğümü vurgular

        fig, ax = plt.subplots(figsize=(12, 10)) #12x10 inç boyutunda çizim alanı oluşturur
        pos = self._spring_yerlesim(ego, k=0.75, iterasyon=40) #düğüm koordinatlarını hesaplar
        nx.draw_networkx_edges(ego, pos, ax=ax, alpha=0.4, edge_color="#64748B") #kenarları çizer
        nx.draw_networkx_nodes(
            ego, pos, ax=ax, node_size=boyutlar, node_color=renkler, alpha=0.92, edgecolors="#111827", linewidths=0.8
        ) #düğümleri çizer
        #düğüm etiketlerini birleştirir
        etiketler = {dugum: self._etiket(dugum, ego) for dugum in ego.nodes()}
        nx.draw_networkx_labels(ego, pos, labels=etiketler, font_size=8, ax=ax)

        agirliklar = {}
        for u, v, d in ego.edges(data=True):
            #Varsayılandan (1) farklı ağırlığa sahip kenarlar için etiket sözlüğü hazırlar
            w = d.get("weight", 1)
            if w != 1:
                agirliklar[(u, v)] = f"{w:.2f}" if isinstance(w, float) else str(w)
        if agirliklar:
            #kenar ağırlıkları varsa kenarların üzerine yazar
            nx.draw_networkx_edge_labels(ego, pos, edge_labels=agirliklar, font_size=7, ax=ax)

        #eksen oranını eşitleyerek başlığı, merkez düğüm göstergesini ve tür açıklama kutusunu ekler
        ax.set_aspect("equal")
        ax.set_title(f"Alt Graf ({graf_turu}): {eslesen} (Yarıçap={yaricap}, {ego.number_of_nodes()} düğüm)")
        ax.scatter([], [], c="#E15759", label="Merkez Düğüm", s=85)
        self._legend_ekle(ax, ego)
        ax.axis("off")

        #görseli kaydeder, figürü kapatır ve oluşturulan dosya yolunu döndürür
        yol = os.path.join(self.cikti_klasoru, dosya_adi)
        plt.savefig(yol, dpi=120, bbox_inches="tight")
        plt.close(fig)
        return yol

    def etkilesimli_ag_olustur(
        self,
        dosya_adi: str = "etkilesimli_ag.html",
        graf_turu: str = "akademisyen_alan",
        tarayicida_ac: bool = False,
    ) -> str:
        """Vis.js HTML şablonu ile tarayıcıda yakınlaştırılabilir/tıklanabilir ağ üretir."""
        alt_G = self._graf_getir(graf_turu) #istenen graf alınır
        if alt_G.number_of_nodes() == 0:
            #düğüm yoksa hata fırlatır
            raise ValueError("Etkileşimli graf için boş graf verilemez.")

        nodes = [] #Vis.js düğüm listesi ve adı
        id_map = {} #sayısal ID eşlemesini tutar
        for i, dugum in enumerate(alt_G.nodes(), 1):
            tur = alt_G.nodes[dugum].get("tur", "genel") #düğüm türünü alır
            etiket = self._etiket(dugum, alt_G) # etiketini alır
            uni = self._uni_haritasi.get(dugum, "") if tur == "akademisyen" else "" #düğüm akademisyense üni bilgisini alır
            id_map[dugum] = i #kenarlarda hedef ID bulmak için eşleşme kaydedilir
            nodes.append({
                "id": i,
                "label": etiket,
                "tur": tur,
                "uni": uni,
                "value": 10 + alt_G.degree(dugum) * 2, #bağlantı derecesine göre düğüm boyutu belirlenir
                "title": f"{etiket} ({tur})" + (f" - {uni}" if uni else "") + f" | Derece: {alt_G.degree(dugum)}", #üzerine gelindiğinde görünecek bilgi metnini oluşturur
                "color": {"background": "#111827", "border": "#000000"},
            })

        #kenarları tarayıcıdaki vis.js kütüphanesinin anlayacağı sayısal from ve to kimliklerine dönüştürür
        edges = []
        for idx, (u, v, d) in enumerate(alt_G.edges(data=True), 1):
            w = d.get("weight", 1)
            edges.append({
                "id": idx,
                "from": id_map[u],
                "to": id_map[v],
                "title": f"Ağırlık: {w:.2f}" if isinstance(w, float) else f"Ağırlık: {w}", #ondalık ağırlıkları iki basamakla, diğerlerini doğrudan yazar
            })

        #şablondaki yer tutucuları başlık ve JSON verileriyle doldurur
        html = (
            _VISJS_SABLON
            .replace("__BASLIK__", f"Etkileşimli Ağ ({graf_turu})")
            .replace("__NODES__", json.dumps(nodes, ensure_ascii=False))
            .replace("__EDGES__", json.dumps(edges, ensure_ascii=False))
        )

        #HTML dosyasını UTF-8 olarak kaydeder
        yol = os.path.join(self.cikti_klasoru, dosya_adi)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(html)

        if tarayicida_ac:
            #dosyayı tarayıcıda açar
            webbrowser.open(f"file://{os.path.abspath(yol)}")
        return yol

if __name__ == "__main__":
    veri_yolu = os.path.join(_SRC_DIZIN, "..", "data", "academics.json")
    hocalar = VeriYukleyici().dosya_oku(veri_yolu)
    gorsel = Gorsellestirici(hocalar)

    print("\nAkademisyen-Alan genel ağ:", gorsel.genel_ag_ciz())
    print(
        "Üniversite-Alan alt graf:",
        gorsel.alt_graf_ciz(hocalar[0].universite, dosya_adi="uni_alt_graf.png", graf_turu="universite_alan"),
    )
    print("Vis.js HTML:", gorsel.etkilesimli_ag_olustur(tarayicida_ac=True))
