# KOD Builder — Bulut DeepSeek

Bu klasör, Docker çalıştırabilen bir Linux sunucusunda DeepSeek-Coder 1.3B Instruct modelini OpenAI uyumlu API olarak çalıştırır.

## Gereksinimler

- Docker Compose
- Modeli belleğe alabilecek yeterli RAM (en az birkaç GB; CPU sunucusunda yanıtlar yavaş olabilir)
- İnternete açık sunucu için HTTPS/TLS sağlayan bir reverse proxy
- Güçlü ve gizli bir API anahtarı

Ücretsiz ve sürekli açık GPU sunucusu garanti değildir. Sunucu sağlayıcısının donanım ve ücret koşulları değişebilir.

## Başlatma

Sunucuda bu depoyu klonla, `kod_builder/cloud` klasörüne gir ve güvenli bir ortam değişkeni olarak `KOD_CLOUD_API_KEY` tanımla. Ardından:

```sh
docker compose up -d
```

İlk başlangıçta yaklaşık 656 MB model indirilir. API anahtarını kimseyle paylaşma. Sunucuyu internete açarken doğrudan HTTP kullanma; HTTPS/TLS reverse proxy arkasında yayınla.

API yolu:
`https://SUNUCU-ADRESIN/v1/chat/completions`

Android uygulamasında **BULUT** modunu seç, HTTPS adresini ve aynı API anahtarını gir.

## Önemli

Bu yapılandırma bulut sunucusu için hazır dağıtım dosyasıdır; kendiliğinden bir bulut makinesi oluşturmaz. Sunucu sağlayıcısında Docker destekli bir makine gerekir. Sunucu adresi ve API anahtarı kullanıcıya ait sunucu kurulduktan sonra girilir.

Model: [DeepSeek-Coder 1.3B Instruct GGUF](https://huggingface.co/tensorblock/deepseek-coder-1.3b-instruct-GGUF). API sunucusu: [llama.cpp server](https://github.com/ggml-org/llama.cpp/tree/master/tools/server).
