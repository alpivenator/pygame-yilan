# AGENTS.md

## Proje
Klavye ile oynanan minimal Pygame yılan oyunu. Tek dosya, harici görsel/ses yok;
tüm çizim kod içinde yapılır.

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
  yapar; `verify_interpolation()` ara konum hesabını sayısal doğrular ve
  başarısızsa çıkış kodu 1 döner. Yeni interpolasyon kodu eklerken bu fonksiyonu
  genişlet.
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
- `play.sh` kullanıcıya dönük başlatıcı; argümanları olduğu gibi `main.py`'ye
  geçirir.
- `scripts/preview_shot.py` önizleme görüntülerini üretir: repo kökünü
  `sys.path`'e ekler ve `docs/preview/` altına yazar; çalışma dizininden
  bağımsızdır.
- `main.py` tek giriş noktası; katmanlar: sabitler, `GameState` dataclass'ı,
  `advance(state)` (tek tick) ve `draw()`.
- Tahta sabitleri: `GRID = 20`, `CELL = 28` (560×560 tahta), `MARGIN_X = 120`,
  `HEADER_HEIGHT = 62`, pencere 800×622. Piksel dönüşümü `cell_center()` ile
  yapılır; yeni çizim eklerken bu yardımcıyı atlama.
- Yılan `[(x, y), ...]` listesidir: ilk eleman baş, son eleman kuyruk.
  `insert(0, head)` + koşullu `pop()`.
- `direction` ve `next_direction` ayrıdır: tuş handler'ı yalnızca
  `next_direction` yazar, 180° kontrolü `queue_turn()` içinde `direction`'a
  karşı yapılır. Bu ayrımı bozma, aksi halde yılan kendi üstüne döner.
- Zamanlama iki katmanlıdır. Çizim `clock.tick(FRAME_CAP)` ile sınırsızdır
  (`FRAME_CAP = 0`), mantık `accumulator` ile `state.tick_ms` (130 ms başlangıç,
  her meyvede 4 ms azalır, taban 65 ms) aralığında ilerler. `advance()` her
  adımdan önce `state.prev_snake = list(state.snake)` yazar; çizim
  `alpha = accumulator_ms / state.tick_ms` ile iki konum arasında kaydırır.
  Enterpolasyonu kaldırırsan yılan 130 ms'de bir sıçrar.
- Enterpolasyon değişmezi: `i >= 1` için `snake[i] == prev_snake[i - 1]`
  (yılan büyüdüğünde de geçerli; `i == len(prev_snake)` halinde origin
  `prev_snake[-1]`'dir). `lerp_snake()` buna göre yazıldı; `draw_snake()` onu
  boşluk dolduran kaynak olarak kullanır, segment başına ayrı piksel hesabı
  yapma.
- `snake_points()` `paused` veya `game_over` durumunda `alpha`'yı `0.0`'a
  sabitler; aksi halde donmuş yılan kaymış çizilir.
- Çizim tuvali SRCALPHA değildir. Per-pixel alpha yalnızca `pygame.SRCALPHA`
  yüzeylerde karıştığı için vignette `build_vignette()` içinde ayrı bir
  SRCALPHA yüzeye çizilip blit edilir.
- Işık haleleri `radial_glow()` ile bir kez üretilip normal alpha blit ile
  basılır. Katmanları `BLEND_RGBA_ADD` ile biriktirme: alpha doygunlaşıp halka
  beyaza patlar ve gözler gibi detayları yutar.
- Başlık yerleşimi `MARGIN_X` değil `HEADER_PAD = 20` ile tüm pencere
  genişliğini kullanır; `blit_stat()` etiket + değeri basıp noktasal ilerleme
  döndürür. Sağdaki ipucu metni kısa tutulmalı, yoksa skor bloklarıyla çakışır.
- Meyve yerleştirme `spawn_food()`: boş hücre listesinden rastgele seçer; boş
  hücre kalmazsa `(-1, -1)` döner ve bu kazanç tetikler. Çizim bu değeri
  atlamak zorunda.
- Tuş haritası `KEY_DIRECTIONS` (ok + WASD); `handle_key()` `P`/`Space`
  duraklatma, `R` sıfırlama, `ESC` çıkış döndürür. Kalıcı yüksek skor yok,
  `best` yalnızca oturum içinde tutulur.
- Zemin gradyanı, dama dokusu, ızgara çizgileri ve vignette
  `build_background()` ile bir kez üretilip `Assets.background` içinde
  önbelleklenir; kare başına yeniden çizme.
