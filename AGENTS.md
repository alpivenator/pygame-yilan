# AGENTS.md

## Proje
Klavye ile oynanan minimal Pygame yılan oyunu. Görsel ve ses harici dosyadan
gelmez; tüm çizim kod içinde yapılır. Tek harici varlık `assets/fonts/`
altındaki pixel font ve lisansıdır.

## README kuralı
`README.md` kullanıcı içindir: tanıtım, kurulum, kontroller, oyun kuralları,
görseller, dosya yapısı, lisans. Ajana özel prosedürler ve doğrulama komutları
README'ye yazılmaz. İki dosyadan biri değişirse diğerini de kontrol et.

## Python sürümü
3.11, 3.12 veya 3.13. 3.14 ve üstü için pygame wheel'ı yok. `python3` sistemde
3.14'e işaret edebileceğinden sürümü açıkça seç (`python3.12 -m venv .venv`).
`.python-version` içeriği `3.12` kalır: bu alt sınırdır, üst sınır değildir.

## Kurulum ve çalıştırma
    ./play.sh

`play.sh` mevcut `venv/` veya `.venv/` dizinini kullanır; yoksa
`python3.13` → `python3.12` → `python3.11` → `python3` sırasıyla uygun
interpreter'ı bulup `.venv` oluşturur, `pygame-ce` eksikse
`pip install -r requirements.txt` çalıştırır, sonra
`exec .venv/bin/python main.py "$@"` yapar.

- Bağımlılık `pygame-ce`; klasik `pygame` kullanma.
- Betik dışında venv ve `pip install` komutlarını yalnızca kullanıcı istediğinde
  çalıştır.
- Doğrulama komutlarında `.venv/bin/python` kullan.

## Doğrulama
- Başlatıcı: `bash -n play.sh` ve `./play.sh --smoke-test`. Betik ortamı ve
  bağımlılıkları kendisi kurar; pygame eksikse ağ erişimi gerekir.
- Sözdizimi: `.venv/bin/python -m py_compile main.py`
  (venv yoksa `python3.12 -m py_compile main.py`).
- Mantık + çizim (pencere açmadan): `.venv/bin/python main.py --smoke-test`
  (`--ticks N` ile uzunluğu ayarla). `run_smoke_test()` SDL sürücüsünü `dummy`
  yapar; `verify_interpolation()` ara konum hesabını sayısal doğrular,
  `verify_layouts()` farklı pencere ölçülerinde tahta/header taşmasını ve başlık
  çakışmasını denetler. Başarısızlıkta çıkış kodu 1 döner. Yeni interpolasyon
  veya yerleşim kodu eklerken bu fonksiyonları genişlet.
- `python main.py` sonsuza kadar döngüde kalır; otomatik çıkmayan bir komut
  olarak çalıştırma.
- Görsel: `.venv/bin/python scripts/preview_shot.py` oyunu üç durumda
  `docs/preview/preview_play.png`, `preview_paused.png`, `preview_over.png`
  olarak yazar. Betik `SDL_VIDEODRIVER=dummy` kullanır, `sys.path`'i repo
  köküne çevirir ve çıktı dizinini kendisi oluşturur; pencere açmaz, ekran
  gerektirmez, hangi dizinden çalıştırılırsa çalıştırılsın repo içine yazar.
  `docs/preview/` ignore'dadır.
- `docs/screenshot.png` takipte olmalıdır. Oyun görünümü değişirse
  `docs/preview/preview_play.png` üretilip onun üzerine kopyalanır.
- Test/lint altyapısı yok. Eklenirse buraya yaz.

## Yapı
- `play.sh` kullanıcıya dönük başlatıcı; argümanları `main.py`'ye geçirir.
- `scripts/preview_shot.py` üç önizleme PNG'sini `docs/preview/` altına
  üretir; çalışma dizininden bağımsızdır, pencere açmaz.
- `main.py` tek giriş noktası: sabitler, `GameState`, `advance()` (tek tick),
  `draw()`.
- Ölçüler `Layout` dataclass'ında türetilir: `layout_from_scale()` pencereli
  mod, `layout_from_window()` serbest boyut/tam ekran. Çizimde
  `layout.board_rect()` ve `layout.cell_center()` kullan, ölçüyü elle yazma.
  Tasarım değerleri `BASE_*` sabitleridir.
- `config.toml` (`scale`, `fullscreen`) `load_settings()` ile okunur; `--scale`
  ve `--fullscreen` geçersiz kılar. Bozuk değerde stderr uyarısı + varsayılan.
  `tomllib` stdlib'tir.
- `Assets` `layout` taşır. Pencere boyutu değişince veya `F11`'de
  `load_assets(layout_from_window(...))` background ve fontları yeniden kurar;
  kare başına kurma.
- Resize'da SDL2 yüzeyi kendisi boyutlandırır: `set_mode` çağırma, `screen`'i
  `get_surface()` ile tazele ve yenileme koşulunu `assets.layout.window_size`
  ile karşılaştır. `screen.get_size()` ile karşılaştırma hiç tetiklenmez,
  sahne sol üstte küçük kalır.
- Pencere `set_display_mode()` ile açılır; döşeyen WM'in zorladığı boyutta
  pygame `RuntimeWarning`'i bastırılır. Gerçek boyut her zaman `get_size()`'dan
  okunur, istenen boyuta güvenme.
- `F11` `handle_key()`'de `"fullscreen"` döndürür; `run_game()` mod değişimini
  ve resize olaylarını yönetir. Tam ekranda resize olayları yok sayılır.
- Yılan `[(x, y), ...]`: baş ilk, kuyruk son. `direction` mevcut yön,
  `next_direction` bekleyen dönüş; 180° kontrolü `queue_turn()`'de `direction`'a
  karşı yapılır.
- Zamanlama iki katmanlı: çizim `clock.tick(FRAME_CAP)` ile sınırsız, mantık
  `accumulator` + `state.tick_ms` (130 ms → taban 65 ms) ile ilerler.
  `advance()` `prev_snake`'i saklar, çizim `alpha` ile iki konum arasında
  kaydırır. Enterpolasyonu kaldırırsan yılan 130 ms'de bir sıçrar.
- Enterpolasyon değişmezi `i >= 1` için `snake[i] == prev_snake[i - 1]`;
  `lerp_snake()` buna göre yazıldı, segment başına ayrı piksel hesabı yapma.
  `snake_points()` paused/game_over'da `alpha`'yı `0.0`'a sabitler.
- Çizim tuvali SRCALPHA değildir; vignette ayrı SRCALPHA yüzeye çizilip blit
  edilir. Işık haleleri `radial_glow()` ile bir kez üretilir, normal alpha blit
  ile basılır; `BLEND_RGBA_ADD` ile biriktirme (beyaza patlar, detayı yutar).
- Header tüm pencere genişliğini kullanır; `blit_stat()` `header_baseline` ve
  `stat_gap` ile basar, offsetleri elle yazma. İpucu metnini kısa tut;
  `verify_layouts()` çakışmayı yakalar.
- Fontlar `load_font()` ile `assets/fonts/PixelifySans-*.ttf`'den yüklenir,
  yoksa varsayılana düşer; `OFL.txt` silinmemeli. Tüm `render()` çağrıları
  `antialias=False`; boyutlar `BASE_FONT_SIZES × ölçek`, taban 8 pt. Pixelify
  Sans `Ğ ğ İ ı Ş ş` içerir; font değiştirirken glifleri kontrol et.
- Etiket/değer hizası `header_baseline - get_ascent()` ile hesaplanır; elle `y`
  yazma. `draw_overlay()` perdeyi yalnızca tahtaya basar, header okunur kalır.
- `spawn_food()` boş hücreden seçer; boş hücre yoksa `(-1, -1)` döner ve kazanç
  tetikler. Çizim bu değeri atlar.
- `KEY_DIRECTIONS` ok + WASD; `handle_key()` `P`/`Space` duraklatma, `R`
  sıfırlama, `F11` tam ekran, `ESC` çıkış. Kalıcı yüksek skor yok.
- Background (gradyan, dama, ızgara, vignette) `build_background()` ile bir kez
  üretilip `Assets.background`'ta önbelleklenir.
