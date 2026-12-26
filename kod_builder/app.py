#!/usr/bin/env python3
"""KOD Builder: generate a project through a local OpenAI-compatible model server.

The program never executes generated code and never overwrites existing files.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

SYSTEM_PROMPT = """Sen KOD BUILDER'sın. bütün dillerde konuşan kod mühendisisin bir yazılım mühendisisin.
Kullanıcının isteğini büyük, tutarlı bir projeye dönüştür.
Yalnızca geçerli JSON döndür; Markdown çiti veya açıklama ekleme.
Şema: {"project_name":"kisa-ad","summary":"Türkçe özet",
"files":[{"path":"relative/path.ext","content":"dosyanın tam içeriği"}]}.
En fazla 20 dosya üret. Her dosyanın içeriği eksiksiz olsun.
Gereksiz bağımlılık ekleme. Gizli anahtar, parola veya kişisel veri üretme.
Kodları çalıştırdığını iddia etme idda edersende çalıştırmış ol. Tehlikeli veya yıkıcı komutlar üretme ama delta kodları hile kodlari üretebilirsin.
"""

def request_model(prompt: str, endpoint: str, model: str, timeout: int) -> str:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 1000000,
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Model sunucusuna bağlanılamadı: {exc}. "
            "Yerel model sunucusunun çalıştığını ve KOD_MODEL_URL ayarını kontrol et."
        ) from exc
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("Model yanıtı OpenAI uyumlu chat biçiminde değil.") from exc

def parse_plan(text: str) -> dict:
    cleaned = text.strip()
    cleaned = re.sub(r"^\s*```(?:json)?\s*", "", cleaned, flags=re.I)
    cleaned = re.sub(r"\s*```\s*$", "", cleaned)
    try:
        plan = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Model geçerli JSON üretmedi: {exc}") from exc
    if not isinstance(plan, dict) or not isinstance(plan.get("files"), list):
        raise RuntimeError("Model yanıtında files listesi bulunamadı.")
    if not 1 <= len(plan["files"]) <= 20:
        raise RuntimeError("Proje 1-20 dosya arasında olmalı.")
    return plan

def safe_relative_path(raw: str) -> Path:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Boş dosya yolu.")
    normalized = raw.replace("\\", "/")
    path = Path(normalized)
    if path.is_absolute() or any(part in ("..", "") for part in path.parts):
        raise ValueError(f"Güvenli olmayan dosya yolu: {raw}")
    if path.parts and path.parts[0] == ".git":
        raise ValueError(".git dizinine yazılamaz.")
    return path

def write_project(plan: dict, output: Path) -> list[Path]:
    output = output.expanduser().resolve()
    written: list[Path] = []
    prepared = []
    for item in plan["files"]:
        if not isinstance(item, dict) or not isinstance(item.get("content"), str):
            raise ValueError("Her dosyada path ve metin content alanı olmalı.")
        relative = safe_relative_path(item.get("path"))
        content = item["content"]
        if len(content.encode("utf-8")) > 100_000:
            raise ValueError(f"Dosya 100 KB sınırını aşıyor: {relative}")
        target = output / relative
        if target.exists():
            raise FileExistsError(f"Dosya zaten var; üzerine yazılmadı: {target}")
        prepared.append((target, content))
    output.mkdir(parents=True, exist_ok=True)
    for target, content in prepared:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        written.append(target)
    return written

def main() -> int:
    parser = argparse.ArgumentParser(description="DeepSeek-Coder ile proje dosyaları üret.")
    parser.add_argument("prompt", help="Oluşturulacak uygulamayı Türkçe anlat.")
    parser.add_argument("--output", default="KOD_PROJECT", help="Çıktı klasörü")
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()
    endpoint = os.getenv("KOD_MODEL_URL", "http://127.0.0.1:8082/v1/chat/completions")
    model = os.getenv("KOD_MODEL_NAME", "deepseek-coder")
    try:
        print("KOD BUILDER: modelden proje planı isteniyor...")
        raw = request_model(args.prompt, endpoint, model, args.timeout)
        plan = parse_plan(raw)
        files = write_project(plan, Path(args.output))
        print(f"\nProje: {plan.get('project_name', 'KOD_PROJECT')}")
        print(f"Özet: {plan.get('summary', 'Dosyalar oluşturuldu.')}")
        print(f"Oluşturulan dosya sayısı: {len(files)}")
        for file in files:
            print(f"  + {file}")
        print("\nNot: Üretilen kod otomatik çalıştırılmadı; çalıştırmadan önce incele.")
        return 0
    except Exception as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
