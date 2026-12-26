# Telefonunda DeepSeek (Termux)

Bu kurulum, DeepSeek-Coder 1.3B Instruct modelinin küçük Q3_K_M GGUF sürümünü kullanır. Model dosyası yaklaşık 656 MB'tır. Telefonun belleği sınırlı olduğundan yanıtlar yavaş olabilir; başka ağır uygulamaları kapat.

## Başlatma

Termux'ta şu komutları çalıştır:

```sh
pkg install -y git
git clone https://github.com/aslantahir317-dot/DeepSeek-Coder.git
bash DeepSeek-Coder/kod_builder/android_app/termux/start_deepseek.sh
```

İlk çalıştırmada llama.cpp derlenir ve model indirilir; bu işlem uzun sürebilir. Sonraki açılışlarda aynı komut sunucuyu başlatır.

Android uygulamasında **TELEFON** modunu seç. Adres:
`http://127.0.0.1:8081/v1/chat/completions`

Model kaynağı: tensorblock tarafından GGUF biçimine dönüştürülmüş DeepSeek-Coder 1.3B Instruct. Model boyutları ve nicemleme bilgileri için [model kartı](https://huggingface.co/tensorblock/deepseek-coder-1.3b-instruct-GGUF).
