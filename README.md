# Yılan

Klavye ile oynanan, tek dosyalık Pygame yılan oyunu. Harici görsel veya ses
dosyası yok — tahta, yılan ve yiyecek tamamen kod içinde çizilir.

![Oynanış ekranı](docs/screenshot.png)

## Özellikler

- 20×20 ızgara tahta, ok tuşları veya `W` `A` `S` `D` ile yön kontrolü.
- Tamamen kod içinde üretilen görseller: degrade zemin, dama dokusu, vignette,
  ışık haleleri ve gradyanlı yılan gövdesi.
- Sabit adımlı mantık + enterpolasyonlu çizim: yılan 130 ms'de bir sıçramaz,
  ekranın 120 Hz'inde akıcı ilerler.
- Her meyve yenince oyun hızlanır; 20×20 tahtayı tamamen doldurursan kazanırsın.
- Harici asset yok: tek dosya, `pip install` sonrası doğrudan çalışır.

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

## Kontroller

| Tuş | İşlev |
| --- | --- |
| Ok tuşları / `W` `A` `S` `D` | Yön değiştir |
| `P` veya `Space` | Duraklat / devam |
| `R` | Yeniden başlat |
| `ESC` | Çık |

## Oyun kuralları

- Yılan kenara veya kendi gövdesine çarpınca oyun biter.
- Meyve yiyince 10 puan kazanılır ve yılan bir hücre uzar.
- Her meyve sonrası tick aralığı 4 ms kısalır (130 ms → en fazla 65 ms),
  yani oyun zamanla hızlanır.
- 20×20 tahta tamamen dolarsa kazanırsın.

## Görseller

Harici dosya yok; her şey kod içinde çiziliyor:

- Koyu lacivert/mor degrade zemin, kenarlarda vignette, tahtada düşük
  kontrastlı dama dokusu ve ızgara çizgileri.
- Yılan tek parça bir gövde olarak çiziliyor: kalın çizgi + yuvarlak eklemler,
  baştan kuyruğa lime → turkuaz → mavi gradyan ve ince parlak kenar.
- Başın altında yumuşak ışık halesi, meyvenin çevresinde sıcak parıltı.
- Skor ve en yüksek değer vurgu renkleriyle başlıkta.

Önizleme görüntüleri `scripts/preview_shot.py` ile `docs/preview/` altına
yazılır; README'deki ekran görüntüsü `docs/screenshot.png` dosyasıdır.

## Proje yapısı

```
.
├── main.py             oyunun tamamı (tek dosya)
├── play.sh             başlatıcı (ortam ve bağımlılık kontrolü)
├── requirements.txt    bağımlılıklar
├── scripts/
│   └── preview_shot.py ekran görüntüsü üreten yardımcı betik
├── docs/               ekran görüntüsü ve üretilen önizlemeler
├── AGENTS.md           geliştirme ve katkı kuralları
└── LICENSE             MIT
```

## Lisans

MIT — ayrıntılar için [LICENSE](LICENSE) dosyasına bak.
