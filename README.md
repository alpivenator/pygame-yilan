# Yılan

Klavye ile oynanan küçük bir pygame yılan oyunu. Oyun kodu `main.py` içinde.
Tahta, yılan ve meyve kodla çizilir, dışarıdan görsel ya da ses dosyası
yüklenmez. Repodaki tek harici dosya arayüz fontu.

![Oynanış ekranı](docs/screenshot.png)

## Kurulum

    ./play.sh

Betik mevcut `venv/` veya `.venv/` dizinini kullanır. Yoksa sırasıyla
`python3.13`, `python3.12`, `python3.11` ve `python3` ikililerine bakar,
uygun sürümle `.venv` oluşturur ve `pygame-ce` eksikse kurar. Argümanlar
doğrudan oyuna geçer:

    ./play.sh --help

Python 3.11, 3.12 veya 3.13 gerekiyor. 3.14 ve üstü için pygame wheel'i yok.
Kurulum derlemeye düşer.

Elle kurmak istersen:

    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python main.py

`python3.12` yerine 3.11 veya 3.13 de kullanılabilir. Windows'ta sanal ortamı
`.venv\Scripts\activate` ile açıyorsun. `play.sh` ise yalnızca POSIX
kabuklarında (Linux, macOS) çalışır.

## Oynanış

| Tuş | İşlev |
| --- | --- |
| Ok tuşları / `W` `A` `S` `D` | Yön değiştir |
| `P` veya `Space` | Duraklat / devam |
| `R` | Yeniden başlat |
| `F11` | Tam ekran / pencere |
| `ESC` | Çık |

Yılan kenara ya da kendi gövdesine çarparsa oyun biter. Her meyve 10 puan
kazandırır, yılanı bir hücre uzatır ve adım aralığını 4 ms kısaltır (130
ms'den 65 ms'ye kadar). 20×20 tahtadaki 400 hücrenin hepsi dolduğunda
kazanırsın.

## Ayarlar

Pencere ölçeği ve başlangıç modu `config.toml` dosyasından ayarlanır:

    scale = 1.25
    fullscreen = false

`scale` arayüzün tamamını büyütür: tahta, boşluklar ve fontlar aynı oranda
ölçeklenir. `1.0` tasarım boyutudur (800×622), varsayılan `1.25` pencereyi
1000×778 yapar. 1080p bir ekranda üst sınır yaklaşık `1.7`. `fullscreen`
oyunu tam ekran açar. Oyun içinde `F11` ile de değişir.

Komut satırı değerleri `config.toml` dosyasını geçersiz kılar:

    ./play.sh --scale 1.5
    ./play.sh --fullscreen

Pencereyi sürükleyerek boyutlandırabilirsin. Tahta kare kalır, artan alan
kenar boşluğuna gider ve yazılar yeni ölçüye göre yeniden çizilir.

## Görünüm

Arka plan koyu lacivert/mor bir degrade. Kenar karartması ve tahtada düşük
kontrastlı dama dokusu var. Yılan tek parça bir gövde gibi çizilir: baştan
kuyruğa lime, turkuaz ve mavi arasında geçen gradyan, ince parlak bir kenar ve
başın altında yumuşak ışık halesi. Meyvenin çevresinde sıcak bir parıltı var.
Üst şerit skoru, rekoru, adım hızını ve tuş ipucunu taşır.

Mantık sabit aralıkla ilerlerken çizim iki adım arasındaki ara konumu
hesapladığı için yılan sıçramadan kayar. Yazılar `assets/fonts/` altındaki
Pixelify Sans ile, kenar yumuşatma kapalı olarak çizilir. Font dosyası
bulunamazsa pygame'in varsayılan fontuna düşer.

`scripts/preview_shot.py` oyunu üç durumda `docs/preview/` altına kaydeder:
oynanış, duraklatma ve oyun sonu.

## Proje yapısı

`play.sh` başlatıcı, `config.toml` ayarlar, `scripts/preview_shot.py` önizleme
betiği, `assets/fonts/` font. Dosyaların işini ve oyun döngüsünün akışını
[ARCHITECTURE.md](ARCHITECTURE.md) anlatıyor.

## Lisans

Proje MIT lisansıyla dağıtılıyor. Ayrıntılar için [LICENSE](LICENSE).

`assets/fonts/` altındaki Pixelify Sans, SIL Open Font License 1.1 ile
dağıtılıyor. Lisans metni `assets/fonts/OFL.txt` içinde.
