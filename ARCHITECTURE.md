# Proje yapısı ve çalışma akışı

Bu dosya oyunun nasıl çalıştığını anlatıyor: dosyaların işi, bir karenin
üretilmesi ve ölçülerin kaynağı. Geliştirme kuralları ve doğrulama komutları
[AGENTS.md](AGENTS.md) dosyasında.

## Dosyalar

| Dosya | İşi |
| --- | --- |
| `main.py` | Oyunun tamamı: sabitler, oyun durumu, çizim ve döngü |
| `play.sh` | Sanal ortamı bulur ya da kurar, `main.py` dosyasını başlatır |
| `config.toml` | Pencere ölçeği ve tam ekran ayarı |
| `requirements.txt` | `pygame-ce` bağımlılığı |
| `assets/fonts/` | Pixelify Sans ve OFL lisansı |
| `scripts/preview_shot.py` | Üç durumun önizleme görüntüsünü üretir |
| `docs/` | README'deki ekran görüntüsü ve üretilen önizlemeler |
| `ARCHITECTURE.md` | Bu dosya |
| `AGENTS.md` | Geliştirme kuralları |
| `LICENSE` | MIT lisansı |

## main.py

Dosyayı kabaca şu sırayla okuyabilirsin:

- `GRID` tahtanın kenar uzunluğu, yani 20 hücre. `BASE_*` değerleri tasarım
  ölçüleri, renkler de dosyanın üst kısmında tanımlı.
- `Layout`, pencere ölçüsünden türeyen hücre boyunu, tahta konumunu, başlık
  yüksekliğini ve font boyutlarını taşır. `board_rect()` ile `cell_center()`
  çizimde kullanılan iki yardımcı.
- `Settings` ve `load_settings()`, `config.toml` dosyasını okur. Bozuk değerde
  varsayılana döner.
- `GameState` içinde yılan, yön, meyve, skor ve zamanlama durur. `new_state()`
  yeni oyun kurar, `advance()` tek tick ilerletir.
- `Assets` arka plan yüzeyini, ışık halelerini ve fontları taşır.
  `load_assets()` bunları bir kez üretir.
- `draw()` sırayla arka planı, meyveyi, yılanı, üst şeridi ve varsa kaplamayı
  basar.
- `handle_key()` tuşları yorumlar, `run_game()` olayları ve zamanlamayı
  yönetir.
- `run_smoke_test()`, `verify_interpolation()` ve `verify_layouts()` pencere
  açmadan çalışır.

## Başlatma

`play.sh` önce mevcut `venv/` veya `.venv/` dizinine bakar. Yoksa uygun bir
Python bulup ortamı kurar, `pygame-ce` eksikse yükler ve sonunda
`exec .venv/bin/python main.py "$@"` ile oyunu devralır.

`main()` sırasıyla argümanları okur, ayarları yükler, `--scale` ve
`--fullscreen` verilmişse üzerine yazar, pygame'i başlatır ve pencereyi açar.
Tam ekranda `set_display_mode((0, 0), FULLSCREEN)` çağrılır ve yerleşim gerçek
ekran boyutundan hesaplanır. Pencereli modda önce ölçekten bir yerleşim
hesaplanır. Pencere yöneticisi farklı bir boyut dayattıysa kod gerçek boyutu
`get_size()` üzerinden okur ve yerleşimi yeniden kurar. Son adım
`load_assets()`, ardından oyun döngüsü ya da smoke test.

## Oyun döngüsü

`run_game()` her karede üç iş yapar:

1. Olayları işler. `QUIT` ve `ESC` çıkışı tetikler, `F11` tam ekran geçişini
   başlatır. Pencere boyutlandırıldığında SDL2 yüzeyi kendisi günceller. Kod
   yalnızca yüzeyi yeniden alır ve `assets.layout.window_size` değiştiyse arka
   plan ile fontları yeniden üretir.
2. Zamanı ilerletir. `clock.tick(FRAME_CAP)` kare süresini döndürür ve bu süre
   `accumulator` içinde birikir. Birikim `state.tick_ms` değerini geçtiğinde
   `advance()` çağrılır. Birden fazla tick gerekiyorsa döngü tekrarlanır.
3. Çizer. `draw()` son birikim oranını `alpha` olarak alır ve yılanı iki tick
   arasındaki ara konumda gösterir.

`advance()` yönü uygular, yeni baş hücresini hesaplar, duvar ve gövde
çarpışmasını denetler. Meyve yenmişse skoru artırır, adım aralığını kısaltır ve
yeni meyve seçer. Boş hücre kalmadıysa oyun kazanılmış sayılır.

## Ölçüler ve yerleşim

Tasarım değerleri `BASE_*` sabitlerinde tutulur: 28 px hücre, 120 px yan
boşluk, 62 px başlık. `layout_from_scale()` bunları ölçekle çarpıp pencereli
modun yerleşimini üretir. `layout_from_window()` ise verilen pencereye sığacak
şekilde hücreyi küçültür. Artan alan tahtanın çevresine dağılır.

Tahta her zaman kare kalır ve pencereye ortalanır. Çizim kodu ölçüleri elle
hesaplamaz. `board_rect()` ve `cell_center()` neyin nereye geleceğini söyler.
Font boyutları da aynı ölçekten türetilir, en küçüğü 8 punto.

## Çizim

Arka plan (degrade, dama, ızgara, kenar karartması) `build_background()` ile bir
kez üretilir ve `Assets.background` içinde tutulur. Işık haleleri de
`radial_glow()` ile önceden hazırlanır. Arka plan her karede yeniden üretilmez.

Yılanın segmentleri `[(x, y), ...]` listesinde, baş ilk sırada. `advance()`
önceki listeyi `prev_snake` içine kopyalar. Çizim `lerp_snake()` ile her segmenti
eski ve yeni hücresi arasında kaydırır. Duraklatma ve oyun sonu ekranlarında
`alpha` sıfıra sabitlenir ve yılan olduğu yerde durur.

Üst şerit skoru, rekoru, adım hızını ve kısa tuş ipucunu taşır. Oyun sonu,
kazanma ve duraklatma kaplamaları yalnızca tahtanın üzerine basılır.

## Yardımcı betik

`scripts/preview_shot.py` SDL sürücüsünü `dummy` yapar, oyunu kısa bir
simülasyondan geçirir ve üç görüntüyü `docs/preview/` altına yazar: oynanış,
duraklatma ve oyun sonu. Pencere açmaz, hangi dizinden çalıştırılırsa
çalıştırılsın çıktıyı repo içine verir. `docs/preview/` git'e eklenmez.

## Nereden başlamalı

- Renkler ve görünüm: `main.py` üstündeki renk sabitleri, `draw_snake()` ve
  `build_background()`.
- Oyun hızı ve puan: `START_TICK_MS`, `MIN_TICK_MS`, `TICK_STEP_MS`,
  `FOOD_POINTS`.
- Yeni tuş: `KEY_DIRECTIONS` ve `handle_key()`.
- Pencere ve ölçü: `Layout` ile `layout_from_scale()` / `layout_from_window()`.
  Değişiklikten sonra `verify_layouts()` fonksiyonunu da güncelle.
- Çizim sırası: `draw()`.
