# AGENTS.md

## Proje
Klavye ile oynanan minimal Pygame yılan oyunu. Tek dosyalık, harici görsel/ses
dosyası yok — tüm çizim kod içinde yapılır.

## README kuralı
`README.md` **kullanıcı içindir**: tanıtım, kurulum, kontroller, oyun kuralları,
görsel anlatımı, dosya yapısı, lisans. Ajana özel hiçbir şey (izin kuralları,
`opencode.jsonc`, ajan çalışma prosedürleri, `--smoke-test` komutları) README'ye
yazılmaz; o bilgiler yalnızca burada durur. README'yi düzenlerken bu dosyayı da
güncellemek gerekiyorsa ikisini birlikte yap.

## Python sürümü
**Python 3.12 zorunlu.** 3.14 için pygame wheel'ı yok, kurulum derleme hatasına
düşer ve 3.12 bu makinede kurulu. `python3` 3.14'e işaret edebileceğinden
sürümü açıkça belirt:

    python3.12 -m venv .venv

`.python-version` dosyasını `3.12` içeriğiyle oluştur; pyenv/uv gibi araçlar
doğru sürümü otomatik seçsin. Doğrulama sırasında `python3 --version` çalıştırıp
3.12'den farklıysa işlemi sürdürme, önce hatayı bildir.

## Kurulum ve çalıştırma
    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python main.py

- Bu makinede sanal ortam `.venv/` değil **`venv/`** adıyla kuruldu; `.gitignore`
  her ikisini de kapsar. Kullanıcıya hangisinin kullanılacağını sor, dosya adını
  tahmin etme.
- Bağımlılık `pygame-ce` (community edition). Klasik `pygame` kullanma.
- Sanal ortam (`venv`) ve `pip install` komutları yalnızca kullanıcı açıkça
  istediğinde çalıştırılır; kurulumu kullanıcı yapar.
- Doğrulama komutlarında `venv/bin/python` kullan (`python` tek başına sistem
  Python'ına gider ve pygame'yi bulamaz).

## Doğrulama
- Sözdizimi: `venv/bin/python -m py_compile main.py`
  (venv yoksa `python3.12 -m py_compile main.py`; ikisi de config'de
  önceden izinli, onay istemez)
- Mantık + çizim doğrulaması (pencere açmadan): `venv/bin/python main.py --smoke-test`
  (`--ticks N` ile uzunluğu ayarla). Kipi `run_smoke_test()` uygular, SDL
  sürücüsünü `dummy` yapar ve oyun sonunda çıkar. `verify_interpolation()`
  ara konum hesabını sayısal olarak doğrular ve başarısızsa çıkış kodu 1 döner;
  yeni interpolasyon kodu eklerken bu fonksiyonu genişlet.
- Klasik `python main.py` **sonsuza kadar döngüde kalır**; hiçbir koşulda
  otomatik çıkmayan bir komut olarak çalıştırma.
- Görsel doğrulama: `venv/bin/python preview_shot.py` oyunu üç durumda
  (oyun / duraklatma / oyun sonu) `preview_play.png`, `preview_paused.png`,
  `preview_over.png` olarak diske yazar. Betik `SDL_VIDEODRIVER=dummy` kullanır
  ve `sys.path`'i `Path(__file__).parent` ile kendi dizinine çevirir; pencere
  açmaz, ekran gerektirmez, repo hangi dizine klonlanırsa klonlansın çalışır.
  Çıktılar `preview_*.png` deseniyle ignore edilir; komut tekrarlanabilir ve
  onay istemez.
- README'deki kalıcı görsel `docs/screenshot.png` **takipte** olmalıdır
  (`docs/` ignore edilmez). Oyun görünümü değişirse `preview_play.png` üretilip
  `docs/screenshot.png` olarak kopyalanır (tek seferlik; ajan `cp` önerir,
  dosya kopyalama izni kullanıcı onayına tabidir).
- Test/lint altyapısı yok. Eklenirse buraya yaz.

## opencode.jsonc — kullanıcıya ait dosya
`opencode.jsonc` **ajan tarafından değiştirilmez.** Dosya kullanıcının kontrol
kurallarıdır; ajanların kendi yetkisini genişletmek için kullanabileceği bir
araçtır. `.gitignore`'dadır ve takip edilmez; README'de hiç anılmaz.

- Değişiklik gerekiyorsa kullanıcıya bildir ve **onay bekle**. Onay gelirse
  bile dosya kilitliyse önce kullanıcıya `chmod 644 opencode.jsonc` çalıştırmasını
  söyle; düzenleme bittikten sonra `chmod 444 opencode.jsonc` ile kilidi geri
  al.
- Dosyanın koruması üç katmanlıdır:
  1. Kullanıcının uyguladığı `chmod 444` — dosya sistemi seviyesinde yazma
     engeli. Asıl kilit budur; opencode izin eşlemesinden bağımsız çalışır.
  2. `permission.edit` içindeki `*opencode.jsonc*: deny` — opencode `edit`
     izni `write`, `edit` ve `patch` araçlarının üçünü de kapsadığı için
     yapılandırma yüklenmişken dosyaya bu araçlarla yazılamaz.
  3. `permission.bash` içindeki `deny` kuralları — shell üzerinden değiştirme,
     taşıma ve silme denemeleri (chmod/sed/tee/rm/mv/cp/yönlendirme).
- **`permission.bash` içine `"*": "ask"` yazma.** opencode kuralları replace
  etmez, append eder (global → proje) ve eşleşen son kural kazanır. Catch-all
  `*: "ask"` zaten global config'de (`~/.config/opencode/`) var; burada tekrar
  edilirse global'deki `ls`, `eza`, `git status` gibi spesifik `allow`
  kurallarını gölgeler ve hepsini yeniden onaya düşürürdü. Bu dosya yalnızca
  **dar `allow`** ve bu dosyaya yönelik **`deny`** kuralları içerir.
- Mevcut `deny` kurallarını gevşetme, `allow` listesini genişletme veya yeni
  izin ekleme önerilmez. Değişiklik gerekiyorsa yukarıdaki prosedürü uygula.
- Bu dosya opencode tarafından **başlangıçta bir kez okunur**. Yapılan
  değişiklikler ancak opencode yeniden başlatıldığında geçerli olur.

## Yapı
- `main.py` tek giriş noktası; mantık katmanları: sabitler, `GameState`
  dataclass'ı, `advance(state)` (tek tick) ve `draw()`.
- Tahta sabitleri: `GRID = 20`, `CELL = 28` (560×560 tahta), `MARGIN_X = 120`,
  `HEADER_HEIGHT = 62`, pencere 800×622. Tahta ızgarası 20×20, koordinatlar
  `(x, y)`, ekran pikseline çevrilirken `cell_center()` kullanılır — yeni
  çizim eklerken bu yardımcıyı atlamama.
- Hareket ızgara tabanlıdır; yılan `[(x, y), ...]` listesi olarak tutulur,
  ilk eleman baş, son eleman kuyruk. `insert(0, head)` + koşullu `pop()`.
- `direction` ve `next_direction` ayrıdır: tuş handler'ı yalnızca
  `next_direction` yazar, 180° kontrolü `queue_turn()` içinde `direction`'a
  karşı yapılır. Bu ayrımı bozma, aksi halde yılan kendi üstüne döner.
- **Zamanlama iki katmanlıdır ve enterpolasyon zorunludur.** Çizim
  `clock.tick(FRAME_CAP)` ile sınırsızdır (`FRAME_CAP = 0`, 120 Hz ekranı
  kullanır), mantık `accumulator` ile `state.tick_ms` (130 ms başlangıç, her
  gıda 4 ms azalır, taban 65 ms) aralığında. `advance()` her adımdan **önce**
  `state.prev_snake = list(state.snake)` yazar; çizim `alpha = accumulator_ms
  / state.tick_ms` ile iki konum arasında kaydırır. Enterpolasyonu kaldırırsan
  yılan 130 ms'de bir sıçrar ve oyun kasıtlı biçimde "düşük FPS" gibi görünür.
- Enterpolasyon değişmezi: `i >= 1` için `snake[i] == prev_snake[i - 1]` her
  zaman doğrudur (yılan büyüdüğünde de: kuyruk yerinde kalır, yani
  `i == len(prev_snake)` halinde origin `prev_snake[-1]`'dir). `lerp_snake()`
  bu kurala göre yazıldı; `draw_snake()` onu boşluk dolduran kaynak olarak
  kullanır, ayrıca segment başına piksel hesabı yapma.
- `snake_points()` `paused` veya `game_over` durumunda `alpha`'yı `0.0`'a
  sabitler. Bu koruma olmadan donmuş yılan kaymış çizilir.
- Çizim tuvali SRCALPHA değildir: per-pixel alpha yalnızca `pygame.SRCALPHA`
  yüzeylerde karışır. Vignette bu yüzden `build_vignette()` içinde ayrı bir
  SRCALPHA yüzeye çizilip blit edilir.
- Işık haleleri `radial_glow()` ile **bir kez** pişirilip normal alpha blit ile
  basılır. Katmanları `BLEND_RGBA_ADD` ile üst üste biriktirme: alpha
  doygunlaşıp halka beyaza patlar ve detayları (gözleri) yutar.
- Başlık yerleşimi `MARGIN_X` değil `HEADER_PAD = 20` ile **tüm pencere
  genişliğini** kullanır; `blit_stat()` etiket + değeri yan yana basıp noktasal
  ilerleme döndürür. Sağdaki ipucu metni sağa hizalıdır, kısa tutulmalı —
  uzun metin soldaki skor bloklarıyla çakışır.
- Gıda yerleştirme `spawn_food()`: boş hücre listesinden rastgele seçer;
  boş hücre kalmazsa `(-1, -1)` döner ve bu kazanç tetikler. Çizim bu
  değeri `(-1, -1)` kontrolüyle atlamak zorunda.
- Tuş haritası `KEY_DIRECTIONS` (ok + WASD); `handle_key()` `P`/`Space`
  duraklatma, `R` sıfırlama, `ESC` çıkış döndürür. Kalıcı yüksek skor yok,
  `best` yalnızca oturum içinde tutulur.
- Zemin gradyanı, dama dokusu, ızgara çizgileri ve vignette
  `build_background()` ile bir kez üretilip `Assets.background` içinde
  önbelleklenir; kare başına yeniden çizme.
