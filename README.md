# Yılan

Klavye ile oynanan, tek dosyalık Pygame yılan oyunu. Harici görsel veya ses
dosyası yok — tahta, yılan ve meyve tamamen kod içinde çizilir. Arayüz yazıları
için repoda gömülü tek bir pixel font bulunur. Pencere boyutu ve tüm arayüz
`config.toml` içindeki ölçekle büyütülebilir; pencere sürüklenerek
boyutlandırılabilir ve `F11` ile tam ekrana geçilir.

![Oynanış ekranı](docs/screenshot.png)

## Özellikler

- 20×20 ızgara tahta, ok tuşları veya `W` `A` `S` `D` ile yön kontrolü.
- Tamamen kod içinde üretilen görseller: degrade zemin, dama dokusu, vignette,
  ışık haleleri ve gradyanlı yılan gövdesi.
- Sabit adımlı mantık + enterpolasyonlu çizim: yılan 130 ms'de bir sıçramaz,
  ekranın 120 Hz'inde akıcı ilerler.
- Her meyve yenince oyun hızlanır; 20×20 tahtayı tamamen doldurursan kazanırsın.
- Ölçeklenebilir arayüz: pencere büyüdükçe tahta, boşluklar ve yazılar aynı
  oranda büyür; pixel font keskinliğini korur.
- Harici görsel/ses yok; tek harici varlık arayüz fontu (`assets/fonts/`).

## Gereksinimler

- **Python 3.11, 3.12 veya 3.13** (3.14 ve üstü için pygame wheel'ı
  yayımlanmıyor, kurulum derlemeye düşüyor)
- `pygame-ce` (bkz. `requirements.txt`)

## Hızlı başlatma

    chmod +x play.sh   # yalnızca bir kez
    ./play.sh

`play.sh` sırasıyla `python3.13`, `python3.12`, `python3.11` ve `python3`
ikililerini arar, uygun olanla `.venv` sanal ortamını oluşturur ve `pygame-ce`
eksikse kurar. Mevcut `venv/` veya `.venv/` dizini varsa yeniden kullanılır.
Betiğe verilen argümanlar doğrudan oyuna geçer:

    ./play.sh --help
    ./play.sh --smoke-test

## Manuel kurulum

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python main.py

Windows'ta sanal ortamı etkinleştirmek için `.venv\Scripts\activate` kullanılır;
`play.sh` yalnızca POSIX kabuklarında (Linux, macOS) çalışır.

## Ayarlar

Pencere ölçeği ve başlangıç modu `config.toml` dosyasından ayarlanır:

    scale = 1.25
    fullscreen = false

- `scale`: arayüzün tamamını (tahta, boşluklar, fontlar) ölçekler. `1.0`
  800×622 tasarım boyutudur; varsayılan `1.25` → 1000×778.
- `fullscreen`: oyun tam ekran başlasın mı. Oyun içinde `F11` ile de
  değiştirilebilir.

| Ölçek | Pencere | Not |
| --- | --- | --- |
| 1.00 | 800×622 | tasarım boyutu |
| 1.25 | 1000×778 | varsayılan |
| 1.50 | 1200×933 | 1080p'ye sığar |
| 1.75 | 1400×1088 | 1080p'ye sığmaz |

1080p ekranlarda üst sınır yaklaşık `1.7`'dir. Ayar komut satırından da
verilebilir; parametre `config.toml` değerini geçersiz kılar:

    ./play.sh --scale 1.5
    ./play.sh --fullscreen

Pencere sürüklenerek boyutlandırıldığında ölçek otomatik yeniden hesaplanır.
Tahta kare kalır; pencere oranı değişince artan alan kenar boşluğu olur.

## Kontroller

| Tuş | İşlev |
| --- | --- |
| Ok tuşları / `W` `A` `S` `D` | Yön değiştir |
| `P` veya `Space` | Duraklat / devam |
| `R` | Yeniden başlat |
| `F11` | Tam ekran / pencere |
| `ESC` | Çık |

## Oyun kuralları

- Yılan kenara veya kendi gövdesine çarpınca oyun biter.
- Meyve yiyince 10 puan kazanılır ve yılan bir hücre uzar.
- Her meyve sonrası adım aralığı 4 ms kısalır (130 ms → en fazla 65 ms),
  yani oyun zamanla hızlanır.
- 20×20 tahta tamamen dolarsa kazanırsın.

## Görseller

Harici görsel veya ses dosyası yok; her şey kod içinde çiziliyor. Tek istisna,
başlık ve menü yazıları için kullanılan Pixelify Sans fontu:

- Koyu lacivert/mor degrade zemin, kenarlarda vignette, tahtada düşük
  kontrastlı dama dokusu ve ızgara çizgileri.
- Yılan tek parça bir gövde olarak çiziliyor: kalın çizgi + yuvarlak eklemler,
  baştan kuyruğa lime → turkuaz → mavi gradyan ve ince parlak kenar.
- Başın altında yumuşak ışık halesi, meyvenin çevresinde sıcak parıltı.
- Skor ve rekor değerleri vurgu renkleriyle başlıkta.
- Yazılar `assets/fonts/` altındaki Pixelify Sans ile, kenar yumuşatma kapalı
  olarak çizilir; font dosyası yoksa pygame'in varsayılan fontuna düşer.
- Tüm arayüz aynı ölçekle büyür; pencere boyutu değişince yazılar da büyür ve
  keskin kalır.

Önizleme görüntüleri `scripts/preview_shot.py` ile `docs/preview/` altına
yazılır; README'deki ekran görüntüsü `docs/screenshot.png` dosyasıdır.

## Proje yapısı

```
.
├── main.py             oyunun tamamı (tek dosya)
├── play.sh             başlatıcı (ortam ve bağımlılık kontrolü)
├── config.toml         ölçek ve tam ekran ayarları
├── requirements.txt    bağımlılıklar
├── assets/fonts/       Pixelify Sans fontu ve OFL lisansı
├── scripts/
│   └── preview_shot.py ekran görüntüsü üreten yardımcı betik
├── docs/               ekran görüntüsü ve üretilen önizlemeler
├── AGENTS.md           geliştirme ve katkı kuralları
└── LICENSE             MIT
```

## Lisans

MIT — ayrıntılar için [LICENSE](LICENSE) dosyasına bak.

`assets/fonts/` altındaki Pixelify Sans, SIL Open Font License 1.1 ile
dağıtılır; metni `assets/fonts/OFL.txt` içinde.
