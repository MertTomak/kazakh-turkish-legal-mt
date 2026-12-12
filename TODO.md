# TODO: P4 son günler (Plan Sürüm 5)

Takım içi koordinasyon notu. **Teslimden önce silinecek** (en alttaki madde). Ayrıntılar: `HANDOFFS.md`
ve `P4_Proje_Plani_v5.pdf`. Bir madde bitince kutuyu `[x]` yap ve commit'le.
Dondurma tarihleri sabit: çeviri **11 Ara 23:00**, kod **13 Ara 22:00**.

## 🔴 Bu akşam (10 Aralık)

- [ ] Sheet satırı 15 (GYBZM): Kazakh → Turkish, KazParC legal
- [ ] Herkes: Gemini günlük limiti, ad soyad, öğrenci no, GitHub kullanıcı adı → gruba
- [ ] Zeynep: ücretsiz Groq anahtarı
- [x] PR #1, #2, #3 birleşti (10 Ara)
- [x] Mert: PR #1 düzeltmeleri (gzip, test = resmî satırlar, kural 4 işaretliyor)

## 11 Aralık Cuma

- [x] **Mert: test dondurma** — test = **737** resmî satır (38 sızan), `data/sets/calib_ids.txt` (100), `judge_ids.txt` (300)
- [x] Görkem: `nllb600m_direct` + `nllb600m_pivot_en` (dev + test, İngilizce ara metin kayıtlı) — PR #4
- [x] Görkem: `nllb600m_ft` seed 13, 12k train pairs, 1 epoch, dev + test predictions — PR #16
- [ ] Görkem: seeds 42 and 2026 were not run; README reports the single-seed limitation honestly
- [x] Zeynep: hakem script'i (gemini/groq/ollama) + prompt taslağı — PR #5
- [ ] Zeynep + Batuhan: prompt'u dev'den 30 maddeyle dene, J2 modelini seç (J3 adayı: `qwen3:8b`, Alibaba)
- [x] Batuhan: Ollama kurulumu, `kappa.py`, `calibration.py`, A/B eşlemesi, etiketleme sayfaları (`data/calibration/sheets/`)
- [ ] Batuhan: J3 modeli (`qwen3:8b`) indiriliyor
- [ ] Yağız: PPTX taslağı (sayılar [X])
- [ ] **Çeviri dondurma 23:00:** bütün tahmin dosyaları repoda

## 12 Aralık Cumartesi

- [ ] Zeynep: J1 (Gemini) ve J2 (Groq), 3 tur, direct ve pivot_en
- [ ] Batuhan: J3 (Ollama), 3 tur, aynı maddeler · council çoğunluk kararı ve hakemler arası kappa
- [ ] Zeynep: kota kalırsa karşılaştırma 2 (ft ve iyi olan baseline)
- [x] Batuhan, Mert, Zeynep: kalibrasyon etiketleri (30'ar madde)
- [ ] Görkem: kalibrasyon etiketleri — `data/calibration/sheets/gorkem.tsv` (30 madde), kurallar HANDOFFS'ta
- [ ] Batuhan: `--final` koşuları, `compare`, kappa, `aggregate`, `stats`, `benchmark.csv`
- [x] Mert: kural 4 ve 5 elle denetim (50'şer), tanı seti — PR #7, #8
- [ ] Görkem: hata analizi (pivot ara metni ile hata hangi adımda?)
- [ ] Yağız: gerçek sayılar slayta, prova 1–3

## 13 Aralık Pazar

- [ ] Herkes: README bölümü (`TODO(isim)`), `contributions/AD_SOYAD_NO_github.md`, requirements sürümleri
- [ ] Batuhan: README birleştirme, sonuç tablosu, ekip tablosu, teslim kontrol listesi (PDF Bölüm 16)
- [ ] Yağız: prova 4–5, PPTX son hâli Batuhan'a (22:00)
- [ ] **Batuhan: `HANDOFFS.md` ve `TODO.md` dosyalarını sil, README'deki satırlarını kaldır**
- [ ] **Kod dondurma 22:00.** Sonrasında commit yok.

## 14 Aralık Pazartesi

- [ ] 10:00 sunum. Batuhan: PPTX + GitHub URL teslimi (tek sefer)

## Bitenler

- [x] Batuhan: ham veri, `stats.py`, değerlendirme kodu, README veri/protokol (PR #2)
- [x] Mert: repo iskeleti, temizleme/bölme/tanı adayları kodu (PR #1)
- [x] Batuhan: PR #1 incelemesi (kod uçtan uca çalışıyor, düzeltmeler HANDOFFS'ta)
