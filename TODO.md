# TODO: P4 son günler

Takım içi koordinasyon notu. **Teslimden önce silinecek** (en alttaki madde). Ayrıntılar: `HANDOFFS.md`.
Bir madde bitince kutuyu `[x]` yap ve commit mesajına yaz.
**Takvim plan PDF'indekiyle aynı (Bölüm 10), kaydırılmadı.** Tarihi geçmiş maddeler 🔴 GECİKTİ ile
işaretli: bunlar ilk iş, çünkü arkasındakiler onlara bağlı.

## 🔴 Gecikenler (önce bunlar)

- [ ] **Mert:** temiz veri `data/clean/` (gzip, 100 MB sınırına dikkat). 🔴 GECİKTİ: veri dondurma **9 Ara 22:00** idi
- [ ] **Zeynep:** IBM1 `score()` Mert'e (kural 7). 🔴 GECİKTİ: **9 Ara öğlen** idi
- [ ] **Mert:** PR #2'yi (`batuhan/eval`) incele ve birleştir. **Batuhan:** PR #1'i (`mert/cleaning`) incele ve birleştir.
- [ ] **Herkes:** ad soyad, öğrenci no, GitHub kullanıcı adı → gruba (Batuhan toplar)

## 10 Aralık Perşembe

- [ ] Mert: tanı seti adayları + etiketleme (`data/diagnostic/negation_modality.tsv`)
- [ ] Zeynep: `gru_attn` 3 seed (temiz veri)
- [ ] Görkem: `pivot_en`, `pivot_ru`, `pivot_en_oracle` + `nllb600m_ft_clean` seed 13
- [ ] Görkem: hazır modeller `nllb600m`, `m2m100_418m`, `mbart50`, `tilmash` (dev)
- [ ] Yağız: PPTX taslağı (sayılar [X])

## 11 Aralık Cuma: deney dondurma 23:00

- [ ] Mert: etiketleme biter, `tests/test_clean.py` ve `tests/test_split.py` geçer
- [ ] Batuhan: tanı kalıplarını tek kaynağa bağla (Mert'in `diagnostic_candidates.py`)
- [ ] Zeynep: `ibm1` ve `transformer_small` (3 seed)
- [ ] Görkem: `nllb600m_ft_clean` seed 42, 2026 + kontrol deneyi `nllb600m_ft_raw`
- [ ] Yağız: soru-cevap bankası (PDF Bölüm 12)
- [ ] **Deney dondurma 11 Ara 23:00:** bütün dev ve test tahminleri `results/predictions/` içinde

## 12 Aralık Cumartesi: final koşu

- [ ] Batuhan: `--final` koşuları (tek sefer), `compare` (fine-tune ile en iyi baseline), `aggregate`, `stats`
- [ ] Mert: README veri bölümleri (2.2–2.4)
- [ ] Zeynep + Görkem: hata analizi (30 + 30), `results/error_analysis.tsv`, README bölümleri
- [ ] Yağız: gerçek sayılar slayta, prova 1–3

## 13 Aralık Pazar: kod dondurma 22:00

- [ ] Herkes: kendi README bölümü (`TODO(isim)` yazan yerler), `contributions/AD_SOYAD_NO_github.md`
- [ ] Herkes: kendi paketlerinin sabit sürümü `requirements.txt` içinde
- [ ] Batuhan: README birleştirme, sonuç tablosu `benchmark.csv`'den, ekip tablosu
- [ ] Batuhan: teslim kontrol listesi (PDF Bölüm 15), gizli pencerede repo testi
- [ ] Yağız: prova 4–5, PPTX son hâli Batuhan'a (22:00)
- [ ] **Batuhan: `HANDOFFS.md` ve `TODO.md` dosyalarını sil, README'deki satırlarını kaldır**
- [ ] **Kod dondurma 13 Ara 22:00.** Sonrasında commit yok.

## 14 Aralık Pazartesi

- [ ] 10:00 sunum. Batuhan: PPTX + GitHub URL teslimi (tek sefer)

## Bitenler

- [x] Batuhan: ham veri + checksum (`data/raw/`), `stats.py`, değerlendirme kodu (`evaluate`, `compare`, `aggregate`, bootstrap, tanı kontrolü), README veri/protokol (10 Ara, PR #2)
- [x] Mert: repo iskeleti (`main`) ve temizleme/bölme/tanı adayları kodu (9 Ara, PR #1)
