# HANDOFFS: kim kimden ne bekliyor

Takım içi koordinasyon notu. **Teslimden önce (13 Aralık 22:00) silinecek** (`TODO.md` son madde).
Güncelleyen: Batuhan · 10 Aralık 2026. Plan: `P4_Proje_Plani_ve_Gorev_Dagilimi.pdf`.

Herkes kendi bölümünü okusun, kendi agent'ına bu dosyayı + `TODO.md`'yi versin. Bir şey bitince
`TODO.md`'de kutusunu işaretleyip commit'lesin. Ayrı mesaj atmaya gerek yok. Sorun varsa gruba yazın.

## Ortak sözleşme (bunu kimse tek başına değiştirmesin)

| Ne | Nerede / nasıl | Kim üretir |
|---|---|---|
| Ham veri | `data/raw/kazparc_legal.jsonl.gz`. Satır alanları: `id, kk, ru, en, tr, domain, official_split` (`train`/`valid`/`test`/`null`). 77.183 hukuk satırı. | Batuhan ✅ |
| Temiz bölmeler | `data/clean/{train,dev,test}.jsonl` **veya `.jsonl.gz`** (ikisi de okunuyor). Satır alanları: `id, kk, tr, en, ru, domain, group, leaked_in_official_split, official_split`. **Satır sırası sabit.** | Mert |
| Tahmin dosyası | `results/predictions/<sistem>__seed<seed>__<bölme>.txt`. Satır başına bir çeviri, sıra ilgili bölme dosyasıyla aynı. Satır sayısı tutmazsa değerlendirme hata verir. Deterministik sistemler (IBM1, hazır modeller) için seed `0`. | Zeynep, Görkem |
| Tahmin meta dosyası | Aynı ad + `.meta.json`: `{"role": "baseline" \| "contribution" \| "experiment", "architecture": "...", "model_id": "...", "revision": "...", "hardware": "...", "n_params": 0, "train_minutes": 0, "infer_minutes": 0}` | Zeynep, Görkem |
| Puanlama | `python -m src.eval.evaluate --system <s> --seed <n> --split dev`. Test yalnızca `--split test --final` ile ve **12 Aralık'ta bir kez**. | herkes kullanır |
| Seed'ler | 13, 42, 2026 (kendi eğittiğimiz sinir ağları) | — |
| Sistem adları | `ibm1`, `gru_attn`, `transformer_small`, `nllb600m`, `m2m100_418m`, `mbart50`, `tilmash`, `pivot_en`, `pivot_ru`, `pivot_en_oracle`, `nllb600m_ft_clean`, `nllb600m_ft_raw` | — |

Testleri çalıştırma: `pytest`. Windows'ta global bir pytest eklentisi hata verirse
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest`.

---

## Mert: temizleme, bölme, tanı seti

**Senin için hazır:** ham veri `batuhan/eval` dalında (`data/raw/kazparc_legal.jsonl.gz`, checksum'lı).
PR'ı birleşince `main`'de olacak. Beklemeden almak için: `git fetch && git checkout origin/batuhan/eval -- data/raw`.

**Senden beklenen:**
1. 🔴 **GitHub 100 MB sınırı.** Hukuk train+valid düz JSONL hâliyle 102 MB tutuyor. `cleaned.jsonl` ve
   `train.jsonl` sınıra dayanır ya da aşar. Çıktıları **`.jsonl.gz`** yaz (gzip, `mtime=0` verirsen byte
   byte tekrar üretilir) ya da `cleaned.jsonl` ara dosyasını repoya koyma. Değerlendirme ve `stats.py`
   `.jsonl.gz` okuyor.
2. `configs/clean.yaml` → `paths.raw: data/raw/kazparc_legal.jsonl.gz`, ve `read_jsonl` gzip okusun:
   `gzip.open(path, "rt", encoding="utf-8")` (`.gz` uzantısına göre).
3. Temizliği çalıştır, `data/clean/` dosyalarını, `cleaning_log.csv` ve `split_report.json` ile commit'le.
   **Bu bütün ekibin önündeki engel**, ilk iş bu.
4. Türkçe kalıplar: `TR_OBLIGATION_PATTERNS` içindeki `\bgerek\w*`, hukukta çok geçen "gerekçe" kelimesini
   de yakalıyor (`gerek(?!çe)\w*` öneririm). Kalıplar şu an iki yerde: senin `diagnostic_candidates.py`
   dosyanda ve benim `src/eval/diagnostics.py` dosyamda. İki PR da birleşince benimki seninkini import
   etsin, tek kaynak kalsın (bunu ben yaparım).
5. Tanı seti: adayları seç, etiketle, `data/diagnostic/negation_modality.tsv` dosyasını yaz. Formatın
   benim okuyucumla uyumlu (`numbers` sütunu `;` ile ayrılmış).
6. Kural 7 (IBM1) için Zeynep'in `score()` fonksiyonu lazım. Gelmezse kuralı kapalı bırakıp README'ye yaz.
7. README 1 (yenilik), 2.2–2.4 ve `contributions/` dosyan.

## Zeynep: sıfırdan modeller

**Senin için hazır:** puanlama komutu (yukarıda). Temiz veri gelene kadar ham veriden resmi bölmeyle
(`official_split`) kodunu deneyebilirsin. **Final sonuçlar yalnızca `data/clean/` ile.**

**Senden beklenen:**
1. `src/models/ibm1.py`: EM ile IBM Model 1. `score(kk, tr)` fonksiyonunu **en kısa sürede** Mert'e ver
   (kural 7), `translate(kk)` ise monoton çözücü baseline'ı (sistem adı `ibm1`, seed 0).
2. SentencePiece tokenizer (yalnızca train ile), `gru_attn` ve `transformer_small`, 3 seed.
3. Her koşu için `results/predictions/` altına tahmin dosyası + `.meta.json`. Puanlamayı dev ile kendin dene.
4. `requirements.txt`'e kullandığın paketleri **sabit sürümle** ekle (torch, sentencepiece ...).
   Model ağırlıklarını repoya koyma.
5. 30 cümlelik hata analizi (`results/error_analysis.tsv`), README 3 ve 6, `contributions/` dosyan.

## Görkem: hazır modeller, pivot, fine-tune

**Senin için hazır:** puanlama komutu. `data/raw/` dosyasında her satırın `en` ve `ru` karşılığı da var,
pivot ve oracle koşuları için bunu kullanabilirsin. Temiz veri gelene kadar dev ile dene.

**Senden beklenen:**
1. `nllb600m`, `m2m100_418m`, `mbart50`, `tilmash`: aynı girdi, model adı ve revizyonu `.meta.json`'a.
   Tilmash KazParC'ın resmi train'iyle eğitildi: test'te yalnızca `official_split == "test"` satırları
   adil (README'ye yaz).
2. `pivot_en`, `pivot_ru`, `pivot_en_oracle` (insan çevirisi `en` → tr).
3. `nllb600m_ft_clean` (3 seed) + kontrol deneyi `nllb600m_ft_raw`. Ayarları dev'de seç.
   GPU lazım olursa: Batuhan'da RTX 4070 Laptop (8 GB) var.
4. `requirements.txt`'e sabit sürümler (transformers, torch ...). Ağırlıklar repoya girmez.
5. 30 cümlelik hata analizi, README 3, 5 (pivot) ve 6, `contributions/` dosyan.

## Yağız: sunum

1. PDF Bölüm 11'deki 5 slaytlık plan ve İngilizce metin taslağı. Sayıların yerine şimdilik [X] koy.
2. 12 Aralık akşamı `results/benchmark.csv` ve `results/figures/*.svg` gelince sayıları **dosyadan**
   kopyala. Hesaplama ya da yuvarlama yapma, emin değilsen sor.
3. 5 prova (kronometreyle, hedef 2:00'nin altı). PDF Bölüm 12'deki soru-cevap bankası.
4. `contributions/` dosyanı kendi hesabından commit'le.

## Batuhan: veri edinme, değerlendirme, teslim

Yapıldı: ham veri + checksum, `stats.py`, değerlendirme kodu (metrikler, bootstrap, tanı kontrolü,
`evaluate`/`compare`/`aggregate`), README veri ve protokol bölümleri. Hepsi `batuhan/eval` dalında
(35 test geçiyor).

Sırada: PR'ın birleşmesi, tanı kalıplarını Mert'inkine bağlamak, 12 Aralık final koşuları ve
`benchmark.csv` + grafikler, README birleştirme, ekip tablosu, teslim.
**Herkesten lazım:** ad soyad, öğrenci no, GitHub kullanıcı adı (`contributions/` dosya adları için).
