# HANDOFFS: kim kimden ne bekliyor

Takım içi koordinasyon notu. **Teslimden önce (13 Aralık 22:00) silinecek** (`TODO.md` son madde).
Güncelleyen: Batuhan · 10 Aralık 2026 · **Plan Sürüm 5** (`P4_Proje_Plani_v5.pdf`, önceki bütün PDF'lerin yerine geçer).

Hoca P4 baseline'larını açıkladı: aynı NLLB-600M ile **doğrudan (kk→tr) ve İngilizce pivot
(kk→en→tr)**, BLEU taban, **3 turlu LLM hakem** ve **Cohen's kappa ile kalibrasyon**. Bonus:
**council of judges** (Gemini + Groq + Ollama, üç ayrı şirket, hepsi ücretsiz) ve NLLB fine-tune. Sıfırdan
modeller (IBM1, GRU, Transformer), M2M100, mBART ve Tilmash plandan çıktı. Ayrıntılar PDF'te.

Herkes kendi bölümünü okusun, bu dosyayı + `TODO.md` + PDF'i kendi agent'ına versin. Biten işi
`TODO.md`'de `[x]` yapıp commit'lesin.

## Ortak sözleşme (kimse tek başına değiştirmesin)

| Dosya | İçerik | Üreten |
|---|---|---|
| `data/raw/kazparc_legal.jsonl.gz` | id, kk, ru, en, tr, domain, official_split (77.183 satır) | Batuhan ✅ |
| `data/clean/{train,dev,test}.jsonl.gz` | id, kk, tr, en, ru, domain, group, leaked_in_official_split, official_split. Satır sırası sabit, gzip zorunlu. **test = 737 resmî hukuk test satırı (38 sızan).** | Mert |
| `data/sets/{calib,judge}_ids.txt` | calib 100, judge 300 (calib dahil), seed 13 | Mert |
| `results/predictions/<sistem>__seed<n>__<bölme>.txt` | Satır başına bir çeviri, bölme dosyasıyla aynı sıra. Deterministik sistemlerde seed 0. Pivotta ara metin `….en.txt`. | Görkem |
| `….meta.json` | role, architecture, model_id, revision, hardware, n_params, decoding, date, train_minutes, infer_minutes | Görkem |
| `results/judge/<a>__vs__<b>/mapping.json` | A/B eşlemesi. **`src.eval.calibration.make_mapping(ids, a, b)` ile üretilir** (seed 13; round2 = round1 ters, round3 = round1). Hakem script'i ve etiketleme sayfası aynı eşlemeyi kullanır. | Zeynep (fonksiyon Batuhan'da ✅) |
| `results/judge/<a>__vs__<b>/<hakem>/round{1,2,3}.jsonl` | Satır başına `{"id": …, "verdict": "A"/"B"/"tie"/"review", "reason": …}`. A/B o turun eşlemesine göre. Yanında `judge_meta.json` ve `conflicts.tsv`. Hakem adları: `gemini`, `groq`, `ollama`. | Zeynep, Batuhan (ollama) |
| `data/calibration/labels.tsv` | id, labeler, choice (A/B/tie/review), note | 4 kişi |

**Sistem adları:** `nllb600m_direct`, `nllb600m_pivot_en`, `nllb600m_ft` (seed 13/42/2026),
isteğe bağlı `nllb600m_pivot_ru` ve `*_rev`.
**Sabit çözümleme:** `num_beams=4`, `max_length=256`, `src_lang` tokenizer'da, `forced_bos_token_id`
hedef kod. Kodlar: `kaz_Cyrl`, `tur_Latn`, `eng_Latn`.
**Puanlama:** `python -m src.eval.evaluate --system <s> --seed <n> --split dev`. Test skoru
yalnızca 12 Aralık'ta `--final` ile, bir kez.
**Testler:** `pytest` (Windows'ta gerekirse `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest`).
**API anahtarları asla repoya girmez**, ortam değişkeninden okunur.

---

## Mert: veri, test dondurma, madde setleri

PR #1 incelendi: kod ham veriyle uçtan uca çalışıyor, tekrar üretilebilir, 31 test geçiyor. Düzeltilecekler:
1. Ham veriyi `.gz` olarak oku (`configs/clean.yaml` → `raw: data/raw/kazparc_legal.jsonl.gz`,
   `gzip.open(path, "rt", encoding="utf-8")`). Çıktıları `.jsonl.gz` yaz: `cleaned.jsonl` 104,8 MB
   tutuyor, GitHub reddeder.
2. **Test = yalnızca resmî test satırları (722).** Yakın kopyaları train/dev'den çıkar ve logla.
   Şu an test'in 226 satırı (%24), 31 kalıp cümlenin kopyaları.
3. Kural 4 (uzunluk oranı) satırı atmasın, işaretlesin. Ya da yalnızca kural 6 da uyuşmazlık bulursa
   atsın. 6 örneklik kontrolde atılanların 5'i doğru çeviriydi.
4. Kural 5: "286 297" gibi madde listeleri binlik ayraç sanılmasın. Kural 2: tek kelimelik doğru
   terimler atılacaksa gerekçesi README'de. `gerek\w*` "gerekçe"yi yakalıyor. Sızıntı sayısı tek
   olsun (şu an 30 ve 31).
5. **11 Aralık 12:00 test dondurma:** `test.jsonl.gz` + SHA256 README'de, `data/sets/` id listeleri.
6. Kural 4 ve 5 için 50'şer örnek elle denetim, tanı seti, README 2.2–2.4, 25 kalibrasyon etiketi.

## Görkem: NLLB doğrudan, pivot, fine-tune

1. `src/translate_nllb.py --route direct|pivot_en|pivot_ru --split dev|test`, sabit ayarlarla. Pivotta
   İngilizce ara metin kaydedilir. Her koşunun `.meta.json`'ı yazılır.
2. Test donunca (11 Ara 12:00) direct ve pivot_en, dev ve test.
3. `src/finetune_nllb.py`: temiz train, ayarlar dev'de seçilir, 3 seed. GPU: Batuhan'ın RTX 4070'i,
   Kaggle ya da Colab. Ağırlıklar repoya girmez.
4. **11 Aralık 23:00 çeviri dondurma:** bütün tahmin dosyaları repoda.
5. Vakit kalırsa pivot_ru ve ters yön. requirements'a sabit sürümler, README 3 ve 5, hata analizi,
   25 kalibrasyon etiketi.

## Zeynep: LLM hakemler (ücretsiz council)

1. **Bu akşam:** AI Studio'da Gemini günlük limitine bak, gruba yaz (herkes kendi limitini yazsın).
   Ücretsiz bir **Groq** anahtarı al.
2. `src/judge/run_judge.py --judge gemini|groq|ollama`: 3 tur (1: kaynak + A + B, adlar gizli; 2: A↔B yer değiştirir, yeni
   çağrı; 3: referans gösterilir). Seed'li A/B ataması, `mapping.json` analiz bitene kadar okunmaz.
   **Toplu istek: 10 madde / istek** (300 madde × 3 tur = 90 istek). `temperature=0`, katı JSON,
   kaldığı yerden devam, birden çok anahtar (`GEMINI_API_KEYS`).
3. Hakemler: J1 Gemini (ana), J2 Groq'ta başka şirketin açık modeli, J3 Ollama ile yerel model
   (Batuhan'ın bilgisayarı, `http://localhost:11434/v1`). Groq ve Ollama OpenAI uyumlu. J2 ve J3
   modelini dev'in 30 maddesiyle Batuhan'la birlikte seç. Council: çoğunluk kararı + hakemler arası kappa.
4. `prompts/judge_v1.txt`: dev'den 30 maddeyle geliştir, dondur. Test'te asla ayarlanmaz.
5. `src/judge/summarize.py`: tutarlı karar, pozisyon yanlılığı oranı, review payı, çelişkiler.
   Testler, README "LLM judge", 25 kalibrasyon etiketi.

## Yağız: sunum

PDF Bölüm 13 (5 slayt, metin taslağı) ve 14 (soru-cevap). Sayılar 12 Aralık akşamı `results/`
klasöründen kopyalanır. 5 prova, hedef 2:00'nin altı. `contributions/` dosyası kendi hesabından.

## Batuhan: değerlendirme, kalibrasyon, teslim

Hazır: ham veri, `stats.py`, BLEU, chrF++, bootstrap, paired test, tanı kontrolü, evaluate, compare,
aggregate (PR #2, 36 test).
Sırada: Ollama kurulumu ve J3 koşusu, `src/eval/kappa.py` ve `calibration.py`, etiketleme sayfası (calib 100:
herkese 25 + 20 ortak), 12 Aralık final koşuları, README, teslim.
**Herkesten lazım:** ad soyad, öğrenci no, GitHub kullanıcı adı, Gemini günlük limiti.

---

## Kalibrasyon etiketleri (Batuhan, Mert, Zeynep, Görkem) — 11 Aralık

Sayfan hazır: `data/calibration/sheets/<ad>.tsv` (30 madde: 25'i yalnızca sende, 5'i başka biriyle ortak).
Excel ya da Google Sheets ile aç (sekme ile ayrılmış). Sütunlar: `id, kk, en, ru, A, B, choice, note`.

1. Kaynağın anlamını `en` ve `ru` sütunlarından çıkar: kim, neyi, hangi koşulla yapmalı/yapmamalı? Sayılar?
2. A ve B'de olguları kontrol et: olumsuzluk, zorunluluk, sayı/tarih/madde, taraflar, süre. Bir olguyu
   kaybeden ya da tersine çeviren kaybeder.
3. İkisi de olguları koruyorsa daha doğal Türkçe hukuk dili kazanır; fark çok küçükse `tie`.
4. Emin değilsen ya da ikisi farklı yerlerde yanlışsa `review`.
5. `choice` sütununa yalnızca `A`, `B`, `tie` veya `review` yaz. `tie`/`review` için `note`'a bir cümle.
6. Hakem sonuçlarına, Türkçe referansa ve başkasının sayfasına bakma; ortak maddeler bağımsız olmalı.
7. Dosyayı aynı adla, sekme ile ayrılmış (TSV) kaydet ve kendi hesabından commit'le. Batuhan
   `python -m src.eval.calibration collect` ile birleştirir (geçersiz etiket hata verir).

**Zeynep için:** A/B eşlemesi repoda: `results/judge/nllb600m_direct__vs__nllb600m_pivot_en/mapping.json`
(`judge_ids.txt`'in 300 maddesi, seed 13; `ensure_mapping` ile üretildi, senin script'inin ilk koşuda
üreteceğiyle aynı). **Silme ya da yeniden üretme**: etiketleme sayfaları bu eşlemeye göre yazıldı.

## İnceleme notları (Batuhan, 11 Aralık) — PR #4 ve #5

`main` + PR #4 + PR #5 yerelde birleştirildi: 176 test geçiyor, Görkem'in tahmin dosyaları
`evaluate` ile okunuyor. Dev: pivot_en chrF++ 47,87 [47,55–48,17], direct 44,43 [44,13–44,73].

- **Görkem (PR #4):** `contributions/gorkem.md` adı hocanın biçimine uymuyor:
  `contributions/AD_SOYAD_OGRENCINO_githubkullanici.md` olmalı (P2'de bundan puan kırıldı).
  Fine-tune tahminleri çeviri dondurmaya (bu akşam 23:00) kadar; 6 GB GPU yetmezse Batuhan'ın 8 GB
  RTX 4070'i kullanılabilir.
- **Zeynep (PR #5):** J3 `qwen3:8b` cevaba `<think>…</think>` ekleyebilir; `parse_response` JSON
  okumadan önce bu blokları silmeli (`re.sub(r"<think>.*?</think>", "", text, flags=re.S)`).
- **İkisi:** `requirements.txt` iki PR'da çakışıyor. İkinci birleştirilen PR'da şu blok kalsın:
  Görkem'in model sürümleri (torch, transformers, sentencepiece, accelerate) + Zeynep'in
  `google-genai==3.9.0`, `openai==3.66.0`.
