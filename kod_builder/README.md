# KOD BUILDER

KOD BUILDER, kullanıcıyla Türkçe sohbet ederek gereksinimleri netleştirir, ardından proje dosyalarını üretir. Android uygulamaları için standart Gradle projesi ve isteğe bağlı debug APK derlemesi destekler.

## Gereksinimler
- Python 3.10+
- OpenAI uyumlu yerel model sunucusu (DeepSeek-Coder)
- APK derlemek için Android SDK ve Gradle (veya projedeki Gradle Wrapper)

Model sunucusunun chat completions adresi varsayılan olarak `http://127.0.0.1:8081/v1/chat/completions` şeklindedir.

## Kullanım

Tek istekle:
```bash
python app.py "Basit bir not uygulaması yap"
```

Önce sohbet edip ayrıntıları netleştir:
```bash
python app.py
```
Sohbet içinde `/olustur` yazarak üretimi başlat, `/cik` ile çık.

Android projesi üretip debug APK derlemek:
```bash
python app.py "Çevrimdışı çalışan bir not uygulaması yap" --output BenimUygulamam --build-apk
```

Ayarlar:
```bash
export KOD_MODEL_URL="http://127.0.0.1:8081/v1/chat/completions"
export KOD_MODEL_NAME="deepseek-coder"
```

## Önemli notlar
- Model ağırlıkları bu depoya dahil değildir; ayrıca edinilip bir model sunucusunda çalıştırılmalıdır.
- APK derlemesi Android SDK/Gradle gerektirir. Android telefonda derleme, RAM ve depolama sınırlarına takılabilir.
- `--build-apk` Gradle derleme betiklerini çalıştırır. Yalnızca güvendiğin, gözden geçirdiğin projelerde kullan.
- Üretilen dosyalar mevcut dosyaların üzerine yazılmaz. Kodlar otomatik çalıştırılmaz; APK derlemesi yalnızca açıkça `--build-apk` seçildiğinde başlar.
- İlk çıktı debug APK'dır; Play Store için imzalı release paketi değildir.
