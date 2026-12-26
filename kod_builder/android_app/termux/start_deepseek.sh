#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

ROOT="$HOME/KOD-DEEPSEEK"
SRC="$ROOT/llama.cpp"
MODEL_DIR="$ROOT/models"
MODEL="$MODEL_DIR/deepseek-coder-1.3b-instruct-Q3_K_M.gguf"
MODEL_URL="https://huggingface.co/tensorblock/deepseek-coder-1.3b-instruct-GGUF/resolve/main/deepseek-coder-1.3b-instruct-Q3_K_M.gguf"

mkdir -p "$ROOT" "$MODEL_DIR"
pkg update -y
pkg install -y git cmake clang make curl

if [ ! -d "$SRC/.git" ]; then
  git clone --depth 1 https://github.com/ggml-org/llama.cpp.git "$SRC"
fi

if [ ! -x "$SRC/build/bin/llama-server" ]; then
  cmake -S "$SRC" -B "$SRC/build" -DCMAKE_BUILD_TYPE=Release -DGGML_OPENMP=OFF -DGGML_NATIVE=OFF
  cmake --build "$SRC/build" --config Release --target llama-server -j 1
fi

if [ ! -s "$MODEL" ]; then
  echo "DeepSeek modeli indiriliyor (yaklaşık 656 MB)..."
  curl -L --fail --retry 3 --continue-at - "$MODEL_URL" -o "$MODEL"
fi

echo "DeepSeek yerel sunucusu başlatılıyor: http://127.0.0.1:8081"
exec "$SRC/build/bin/llama-server" \
  --model "$MODEL" \
  --host 127.0.0.1 \
  --port 8081 \
  --ctx-size 1024 \
  --threads 3 \
  --n-predict 512
