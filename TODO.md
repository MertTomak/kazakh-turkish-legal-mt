# TODO: P4 son 4 gün

Takım içi koordinasyon notu. **Teslimden önce silinecek** (en alttaki madde). Ayrıntılar: `HANDOFFS.md`.
Bir madde bitince kutuyu `[x]` yap ve commit mesajına yaz. Tarihler 10 Aralık durumuna göre
güncellendi: veri dondurma bir gün kaydı.

## 🔴 Engeller (önce bunlar)

- [ ] **Mert:** temiz veriyi üret ve commit'le (`data/clean/`, gzip, 100 MB sınırına dikkat). **10 Ara gece**
- [ ] **Mert:** `batuhan/eval` PR'ını incele ve birleştir. Batuhan: PR #1'i (`mert/cleaning`) incele ve birleştir.
- [ ] **Zeynep:** IBM1 `score()` fonksiyonunu Mert'e ver (kural 7) **11 Ara öğlen**
- [ ] **Herkes:** ad soyad, öğrenci no, GitHub kullanıcı adı → gruba (Batuhan toplar)

## 11 Aralık Cuma: veri dondurma ve eğitim

- [ ] Mert: kural 7 sonucu (50 örnek elle bakıldı), veri dondurma: `split_report.json` SHA256'ları README'de **11 Ara 22:00**
- [ ] Mert: tanı seti etiketlendi (`data/diagnostic/negation_modality.tsv`)
- [ ] Batuhan: tanı kalıplarını tek kaynağa bağla (Mert'in `diagnostic_candidates.py`)
- [ ] Zeynep: `ibm1` tahminleri (dev)
- [ ] Zeynep: `gru_attn` 3 seed (dev)
- [ ] Görkem: `nllb600m`, `m2m100_418m`, `mbart50`, `tilmash` (dev)
- [ ] Görkem: `pivot_en`, `pivot_ru`, `pivot_en_oracle` (dev)
- [ ] Görkem: `nllb600m_ft_clean` seed 13
- [ ] Yağız: PPTX taslağı (sayılar [X])

## 12 Aralık Cumartesi: deney dondurma ve final koşu

- [ ] Zeynep: `transformer_small` 3 seed
- [ ] Görkem: `nllb600m_ft_clean` seed 42, 2026 + `nllb600m_ft_raw`
- [ ] **Deney dondurma 12 Ara 18:00:** bütün dev tahminleri ve test tahminleri `results/predictions/` içinde
- [ ] Batuhan: `--final` koşuları (tek sefer), `compare` (fine-tune ve en iyi baseline), `aggregate`, `stats`
- [ ] Zeynep + Görkem: hata analizi (30 + 30), `results/error_analysis.tsv`
- [ ] Yağız: gerçek sayılar slayta, prova 1–3

## 13 Aralık Pazar: README ve teslim kontrolü

- [ ] Herkes: kendi README bölümü (`TODO(isim)` yazan yerler), `contributions/AD_SOYAD_NO_github.md`
- [ ] Herkes: kendi paketlerinin sabit sürümü `requirements.txt` içinde
- [ ] Batuhan: README birleştirme, sonuç tablosu `benchmark.csv`'den, ekip tablosu
- [ ] Batuhan: teslim kontrol listesi (PDF Bölüm 15), gizli pencerede repo testi
- [ ] Yağız: prova 4–5, PPTX son hâli Batuhan'a
- [ ] **Batuhan: `HANDOFFS.md` ve `TODO.md` dosyalarını sil, README'deki satırlarını kaldır**
- [ ] **Kod dondurma 13 Ara 22:00.** Sonrasında commit yok.

## 14 Aralık Pazartesi

- [ ] 10:00 sunum. Batuhan: PPTX + GitHub URL teslimi (tek sefer)

## Bitenler

- [x] Batuhan: ham veri + checksum (`data/raw/`), `stats.py`, değerlendirme kodu, README veri/protokol (10 Ara, `batuhan/eval`)
- [x] Mert: repo iskeleti (`main`) ve temizleme/bölme/tanı adayları kodu (9 Ara, PR #1)
