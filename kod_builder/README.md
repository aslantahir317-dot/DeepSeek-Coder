# KOD BUILDER

DeepSeek-Coder tabanlı, yerel model sunucusuyla çalışan ilk proje üretim modülü.

## Durum

Bu klasör, forkun mevcut DeepSeek-Coder dosyalarına dokunmadan eklenmiştir.
Model ağırlıkları bu Git deposuna kopyalanmaz. Bir yerel model sunucusu gerekir.

## Gereksinim

- Python 3.10+
- OpenAI uyumlu `/v1/chat/completions` uç noktası sunan yerel model servisi
- Serviste yüklenmiş bir DeepSeek-Coder Instruct modeli

## Çalıştırma

Model sunucusunu ayrı olarak başlatıp uç noktasını ayarla:

```bash
export KOD_MODEL_URL="http://127.0.0.1:8082/v1/chat/completions"
export KOD_MODEL_NAME="deepseek-coder"
python app.py "Kullanıcıların kayıt olabildiği basit bir not uygulaması yap"
```

İsteğe bağlı çıktı klasörü:

```bash
python app.py "Basit bir web sitesi yap" --output benim_sitem
```

## Güvenlik

- Üretilen dosyalar otomatik çalıştırılmaz.
- Var olan dosyaların üzerine yazılmaz.
- Mutlak yollar ve `..` içeren yollar reddedilir.
- Tek istekte en fazla 20 dosya; dosya başına en fazla 100 KB kabul edilir.
- Bu ilk sürüm test, APK derleme veya otomatik hata düzeltme yapmaz; bunlar sonraki aşamalardır.

## Model bilgisi

DeepSeek-Coder'ın farklı boyutları vardır. Model ağırlıkları ve model lisansı, bu depodaki kaynak kod lisansından ayrıdır. Kullandığın modelin kendi lisansını ve donanım gereksinimini kontrol et.
