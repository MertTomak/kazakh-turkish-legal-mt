# TODO: P4 son günler (Plan Sürüm 5)

Takım içi koordinasyon notu. **Teslimden önce silinecek** (en alttaki madde). Ayrıntılar: `HANDOFFS.md`
ve `P4_Proje_Plani_v5.pdf`. Bir madde bitince kutuyu `[x]` yap ve commit'le.
Dondurma tarihleri sabit: çeviri **11 Ara 23:00**, kod **13 Ara 22:00**.

## 🔴 Bu akşam (10 Aralık)

- [ ] Sheet satırı 15 (GYBZM): Kazakh → Turkish, KazParC legal
- [ ] Herkes: Gemini günlük limiti, ad soyad, öğrenci no, GitHub kullanıcı adı → gruba
- [ ] Zeynep: ücretsiz Groq anahtarı
- [ ] Mert: PR #2'yi birleştir · Batuhan: PR #1 düzeltmeleri gelince birleştir
- [ ] Mert: PR #1 düzeltmeleri (gzip okuma/yazma, test = 722 resmî satır, kural 4 ve 5)

## 11 Aralık Cuma

- [ ] **Mert: test dondurma 12:00** (`test.jsonl.gz` + SHA256 README'de, `data/sets/calib_ids.txt`, `judge_ids.txt`)
- [ ] Görkem: `nllb600m_direct` + `nllb600m_pivot_en` (dev + test, İngilizce ara metin kayıtlı)
- [ ] Görkem: `nllb600m_ft` seed 13 → 42 → 2026
- [ ] Zeynep: hakem script'i (gemini/groq/ollama) + prompt (dev'den 30 madde) + J2/J3 model seçimi
- [ ] Batuhan: Ollama kurulumu + J3 modeli, `kappa.py`, `calibration.py`, etiketleme sayfası
- [ ] Yağız: PPTX taslağı (sayılar [X])
- [ ] **Çeviri dondurma 23:00:** bütün tahmin dosyaları repoda

## 12 Aralık Cumartesi

- [ ] Zeynep: J1 (Gemini) ve J2 (Groq), 3 tur, direct ve pivot_en
- [ ] Batuhan: J3 (Ollama), 3 tur, aynı maddeler · council çoğunluk kararı ve hakemler arası kappa
- [ ] Zeynep: kota kalırsa karşılaştırma 2 (ft ve iyi olan baseline)
- [ ] Batuhan, Mert, Zeynep, Görkem: kalibrasyon etiketleri (25'er + 20 ortak)
- [ ] Batuhan: `--final` koşuları, `compare`, kappa, `aggregate`, `stats`, `benchmark.csv`
- [ ] Mert: kural 4 ve 5 elle denetim (50'şer), tanı seti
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
