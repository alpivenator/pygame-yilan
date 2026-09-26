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
- Her gıdada oyun hızlanır; 20×20 tahtayı tamamen doldurursan kazanırsın.
- Harici asset yok: tek dosya, `pip install` sonrası doğrudan çalışır.

## Gereksinimler

- **Python 3.12** (3.14 için pygame wheel'ı yayımlanmıyor, derlemeye düşüyor)
- `pygame-ce` (bkz. `requirements.txt`)

## Kurulum

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Windows'ta sanal ortamı etkinleştirmek için `.venv\Scripts\activate` kullanılır.

## Oynama

    python main.py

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
- Başın altında yumuşak ışık halesi, gıdanın çevresinde sıcak parıltı.
- Skor ve en yüksek değer vurgu renkleriyle başlıkta.

## Proje yapısı

```
.
├── main.py             oyunun tamamı (tek dosya)
├── preview_shot.py     ekran görüntüsü üreten yardımcı betik
├── requirements.txt    bağımlılıklar
├── docs/               README görselleri
├── AGENTS.md           geliştirme ve katkı kuralları
└── LICENSE             MIT
```

## Lisans

MIT — ayrıntılar için [LICENSE](LICENSE) dosyasına bak.
