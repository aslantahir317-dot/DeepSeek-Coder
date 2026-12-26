#!/usr/bin/env python3
"""KOD Builder: conversational project generator with optional Android APK build."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

SYSTEM_PROMPT = """Sen KOD BUILDER'sın: kullanıcının isteğini dikkatle dinleyen kıdemli ürün ve yazılım mühendisisin.
Türkçe konuş. Kullanıcının söylediklerini dikkatle takip et; daha önce verdiği gereksinimleri unutma ve tekrar sorma.
Belirsiz veya eksik kritik noktalar varsa tahmin yürütme: tek seferde en fazla 1-3 kısa, gerçekten gerekli soru sor.
Kullanıcı cevap verince önceki tüm gereksinimleri koru. İstek yeterince netleşince tam ve tutarlı proje dosyaları üret.
Yalnızca geçerli JSON döndür, Markdown çiti ekleme.
Soru gerekiyorsa şema: {"type":"question","question":"..."}.
Proje hazırsa şema: {"type":"project","project_name":"kisa-ad","summary":"Türkçe özet","platform":"android|web|desktop|game","files":[{"path":"relative/path.ext","content":"dosyanın tam içeriği"}]}.
Android APK isteniyorsa standart Android Gradle projesi oluştur: settings.gradle, build.gradle, app/build.gradle, app/src/main/AndroidManifest.xml ve kaynak kodları dahil.
En fazla 40 dosya üret; her dosyanın içeriği eksiksiz olsun. Dosya içerikleri en fazla 100 KB olsun.
Gereksiz bağımlılık ekleme. Gizli anahtar, parola veya kişisel veri üretme. Yıkıcı komutlar ve güvenlik önlemlerini atlatan kodlar üretme.
Kodları çalıştırdığını veya APK oluşturduğunu iddia etme; yalnızca gerçek araç sonucu varsa söyle.
"""

def request_model(messages: list[dict], endpoint: str, model: str, timeout: int) -> str:
    payload = {"model": model, "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *messages],
               "temperature": 0.2, "max_tokens": 8192}
    req = urllib.request.Request(endpoint, data=json.dumps(payload, ensure_ascii=False).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Model sunucusuna bağlanılamadı: {exc}") from exc
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("Model yanıtı OpenAI uyumlu chat biçiminde değil.") from exc

def parse_json(raw: str) -> dict:
    cleaned = re.sub(r"^\s*```(?:json)?\s*", "", raw.strip(), flags=re.I)
    cleaned = re.sub(r"\s*```\s*$", "", cleaned)
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Model geçerli JSON üretmedi: {exc}") from exc
    if not isinstance(data, dict):
        raise RuntimeError("Model yanıtı JSON nesnesi değil.")
    return data

def safe_relative_path(raw: str) -> Path:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Boş dosya yolu.")
    path = Path(raw.replace("\\", "/"))
    if path.is_absolute() or any(part in ("..", "") for part in path.parts):
        raise ValueError(f"Güvenli olmayan dosya yolu: {raw}")
    if path.parts and path.parts[0] in (".git", ".github"):
        raise ValueError("Git yönetim dosyalarına yazılamaz.")
    return path

def write_project(plan: dict, output: Path) -> list[Path]:
    files = plan.get("files")
    if not isinstance(files, list) or not 1 <= len(files) <= 40:
        raise ValueError("Proje 1-40 dosya arasında olmalı.")
    root = output.expanduser().resolve()
    prepared = []
    seen = set()
    for item in files:
        if not isinstance(item, dict) or not isinstance(item.get("content"), str):
            raise ValueError("Her dosyada path ve metin content alanı olmalı.")
        relative = safe_relative_path(item.get("path"))
        if relative in seen:
            raise ValueError(f"Aynı dosya iki kez üretildi: {relative}")
        seen.add(relative)
        target = (root / relative).resolve()
        if root not in target.parents:
            raise ValueError(f"Dosya klasör dışına çıkamaz: {relative}")
        if target.exists():
            raise FileExistsError(f"Dosya zaten var; üzerine yazılmadı: {target}")
        if len(item["content"].encode("utf-8")) > 100_000:
            raise ValueError(f"Dosya 100 KB sınırını aşıyor: {relative}")
        prepared.append((target, item["content"]))
    root.mkdir(parents=True, exist_ok=True)
    written = []
    for target, content in prepared:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        written.append(target)
    return written

def build_apk(project: Path) -> Path:
    project = project.expanduser().resolve()
    if not (project / "app").is_dir() or not (project / "settings.gradle").exists() and not (project / "settings.gradle.kts").exists():
        raise RuntimeError("APK için Android Gradle projesi bulunamadı (app/ ve settings.gradle gerekli).")
    gradle = shutil.which("gradle")
    wrapper = project / ("gradlew.bat" if os.name == "nt" else "gradlew")
    if wrapper.exists():
        command = [str(wrapper), "--no-daemon", "assembleDebug"]
        if os.name != "nt":
            wrapper.chmod(wrapper.stat().st_mode | 0o111)
    elif gradle:
        command = [gradle, "--no-daemon", "assembleDebug"]
    else:
        raise RuntimeError("Gradle bulunamadı. Android SDK ve Gradle kurulu olmalı.")
    print("APK derleniyor; bu işlem cihazına göre zaman alabilir...")
    result = subprocess.run(command, cwd=project, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=1800)
    if result.returncode:
        print(result.stdout[-12000:])
        raise RuntimeError("Gradle derlemesi başarısız oldu.")
    candidates = list(project.glob("app/build/outputs/apk/**/*.apk"))
    if not candidates:
        raise RuntimeError("Derleme tamamlandı ancak APK dosyası bulunamadı.")
    apk = max(candidates, key=lambda p: p.stat().st_mtime)
    destination = project / "KOD_BUILDER.apk"
    if destination.exists():
        destination = project / "KOD_BUILDER_debug.apk"
    shutil.copy2(apk, destination)
    return destination

def main() -> int:
    parser = argparse.ArgumentParser(description="KOD Builder - sohbet ederek proje ve Android APK oluştur.")
    parser.add_argument("prompt", nargs="?", help="Uygulamanı anlat; boş bırakırsan sohbet başlar.")
    parser.add_argument("--output", default="KOD_PROJECT", help="Proje klasörü")
    parser.add_argument("--build-apk", action="store_true", help="Android projesini Gradle ile derle")
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()
    endpoint = os.getenv("KOD_MODEL_URL", "http://127.0.0.1:8081/v1/chat/completions")
    model = os.getenv("KOD_MODEL_NAME", "deepseek-coder")
    messages = []
    if args.prompt:
        messages.append({"role": "user", "content": args.prompt})
    else:
        print("KOD BUILDER hazır. İsteğini anlat; bitirmek için /olustur, çıkmak için /cik yaz.")
        while True:
            try:
                line = input("\nSen: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nSohbet kapatıldı.")
                return 0
            if line.lower() == "/cik":
                return 0
            if line.lower() == "/olustur":
                messages.append({"role": "user", "content": "Şimdiye kadarki tüm gereksinimlerime göre projeyi oluştur. Eksik kritik bilgi varsa tek bir soru sor."})
                break
            if line:
                messages.append({"role": "user", "content": line})
                try:
                    raw = request_model(messages, endpoint, model, args.timeout)
                    answer = parse_json(raw)
                    if answer.get("type") == "question":
                        question = str(answer.get("question", "Biraz daha ayrıntı verebilir misin?"))
                        print(f"KOD: {question}")
                        messages.append({"role": "assistant", "content": raw})
                    else:
                        messages.append({"role": "assistant", "content": raw})
                        print("KOD: İsteğini anladım. Oluşturmak için /olustur yaz.")
                except Exception as exc:
                    print(f"KOD HATASI: {exc}")
        # final generation request follows below
    try:
        print("KOD: Gereksinimleri değerlendirip proje dosyalarını hazırlıyor...")
        raw = request_model(messages, endpoint, model, args.timeout)
        plan = parse_json(raw)
        if plan.get("type") == "question":
            print("KOD'un sorusu:", plan.get("question", "Bir ayrıntı daha gerekli."))
            return 2
        files = write_project(plan, Path(args.output))
        print(f"\nProje: {plan.get('project_name', 'KOD_PROJECT')} | Platform: {plan.get('platform', 'belirtilmedi')}")
        print(f"Özet: {plan.get('summary', 'Dosyalar oluşturuldu.')}")
        print(f"Oluşturulan dosya: {len(files)}")
        for file in files:
            print(" +", file)
        if args.build_apk:
            apk = build_apk(Path(args.output))
            print("\nAPK hazır:", apk)
        else:
            print("\nAPK isteniyorsa Android projesinde --build-apk seçeneğiyle yeniden çalıştır.")
        return 0
    except Exception as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
