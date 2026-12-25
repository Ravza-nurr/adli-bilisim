"""Read-only forensic dataset audit. Run: python analyze_dataset.py"""
from pathlib import Path
from collections import Counter
import hashlib
import warnings

import pandas as pd
from PIL import Image, UnidentifiedImageError
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, classification_report


ROOT = Path(__file__).resolve().parent
SPLITS = ["train", "validation", "test"]
CLASSES = ["CLEAN", "LSB", "PVD", "BPCS"]
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp", ".gif"}


def markdown_table(frame):
    """Render a DataFrame without pandas' optional tabulate dependency."""
    cols = [str(c) for c in frame.columns]
    def cell(v):
        return str(v).replace("|", "\\|").replace("\n", " ")
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    lines.extend("| " + " | ".join(cell(v) for v in row) + " |" for row in frame.itertuples(index=False, name=None))
    return "\n".join(lines)


def md5(path):
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    readme = (ROOT / "README.md").read_text(encoding="utf-8", errors="replace")
    rows, bad = [], []
    for split in SPLITS:
        for cls in CLASSES:
            folder = ROOT / split / cls
            if not folder.exists():
                print(f"UYARI: klasör yok: {folder}")
                continue
            for p in sorted(folder.rglob("*")):
                if not p.is_file() or p.suffix.lower() not in IMAGE_EXTS:
                    continue
                try:
                    with Image.open(p) as im:
                        im.load()
                        width, height, mode = im.width, im.height, im.mode
                    rows.append({"split": split, "class": cls, "path": p, "name": p.name,
                                 "ext": p.suffix.lower(), "width": width, "height": height,
                                 "size_kb": p.stat().st_size / 1024, "mode": mode,
                                 "md5": md5(p)})
                except (UnidentifiedImageError, OSError, ValueError) as e:
                    bad.append((str(p.relative_to(ROOT)), str(e)))
    df = pd.DataFrame(rows)
    print(f"Okunabilir görsel: {len(df)}; okunamayan/bozuk: {len(bad)}")
    if df.empty:
        raise SystemExit("Analiz edilecek görsel bulunamadı.")

    # Detailed per-split and class summaries.
    summaries = []
    for (split, cls), g in df.groupby(["split", "class"], sort=False):
        dims = Counter(f"{r.width}x{r.height}" for r in g.itertuples())
        top3 = ", ".join(f"{k} ({v})" for k, v in dims.most_common(3))
        summaries.append({"Split": split, "Sınıf": cls, "Görsel": len(g),
                          "Uzantılar": ", ".join(f"{k} ({v})" for k, v in Counter(g.ext).most_common()),
                          "Boyutlar (en yaygın 3)": top3,
                          "Renk modları": ", ".join(f"{k} ({v})" for k, v in Counter(g['mode']).most_common()),
                          "Dosya KB ort/min/maks": f"{g.size_kb.mean():.2f} / {g.size_kb.min():.2f} / {g.size_kb.max():.2f}"})
    summary = pd.DataFrame(summaries)
    print("\nSPLIT/SINIF ÖZETİ")
    print(summary.to_string(index=False))

    counts = df.groupby(["split", "class"]).size().unstack(fill_value=0).reindex(index=SPLITS, columns=CLASSES, fill_value=0)
    print("\nSINIF SAYILARI")
    print(counts.to_string())
    balance = []
    for split, g in df.groupby("split"):
        c = g.groupby("class").size()
        clean = int(c.get("CLEAN", 0)); stego = int(c.reindex(["LSB", "PVD", "BPCS"], fill_value=0).sum())
        balance.append({"Split": split, "CLEAN": clean, "Stego toplam": stego,
                        "Stego/CLEAN": f"{stego/clean:.3f}" if clean else "tanımsız"})
    balance_df = pd.DataFrame(balance)

    # Exact duplicate content across split directories.
    hash_splits = df.groupby("md5").agg(splits=("split", lambda x: sorted(set(x))),
                                        files=("name", "count"), paths=("path", list)).reset_index()
    leaks = hash_splits[hash_splits.splits.map(len) > 1]
    # Same basename (case-insensitive) across classes and splits; useful proxy for source pairing.
    name_groups = df.assign(name_key=df.name.str.casefold()).groupby("name_key").agg(
        splits=("split", lambda x: sorted(set(x))), classes=("class", lambda x: sorted(set(x))), paths=("path", list))
    cross_name = name_groups[(name_groups.splits.map(len) > 1) & (name_groups.classes.map(len) > 1)]
    print(f"\nMD5 ile splitler arası yinelenen içerik grubu: {len(leaks)}")
    print(f"Dosya adına göre farklı splitlerde farklı sınıf eşleşmesi: {len(cross_name)}")
    if len(leaks):
        for r in leaks.itertuples(): print("  MD5", r.md5, "splitler", r.splits, "dosyalar", [str(x.relative_to(ROOT)) for x in r.paths])
    if len(cross_name):
        for name, r in cross_name.iterrows(): print("  İsim", name, "splitler", r.splits, "sınıflar", r.classes)

    # Binary size-only baseline. Exclude non-CLEAN labels; pool stego techniques.
    train = df[df.split == "train"].copy(); test = df[df.split == "test"].copy()
    train = train[train['class'].isin(["CLEAN", "LSB", "PVD", "BPCS"])]
    test = test[test['class'].isin(["CLEAN", "LSB", "PVD", "BPCS"])]
    train["target"] = (train['class'] != "CLEAN").astype(int)
    test["target"] = (test['class'] != "CLEAN").astype(int)
    features = ["size_kb", "width", "height"]
    model = RandomForestClassifier(n_estimators=300, random_state=42, class_weight="balanced", n_jobs=-1)
    model.fit(train[features], train.target)
    pred = model.predict(test[features])
    acc = accuracy_score(test.target, pred); f1 = f1_score(test.target, pred, zero_division=0)
    print("\nDOSYA BOYUTU/BOYUT ÖZELLİKLERİ BASELINE (train - test, CLEAN vs stego)")
    print(f"Özellikler: {features}; accuracy={acc:.4f}; F1(stego)={f1:.4f}")
    print(classification_report(test.target, pred, labels=[0, 1], target_names=["CLEAN", "stego"], zero_division=0))
    if acc >= .90 or f1 >= .90:
        bias_note = "Baseline başarımı çok yüksek (accuracy veya F1 ≥ 0.90); dosya boyutu/görsel boyutu sınıfı güçlü biçimde ayırıyor. Bu, olası dosya boyutu önyargısı/sızıntısıdır; tek başına içerik sızıntısının kanıtı değildir."
    elif acc >= .75 or f1 >= .75:
        bias_note = "Baseline başarımı kayda değer; dosya boyutu/görsel boyutu sınıf sinyali taşıyor olabilir."
    else:
        bias_note = "Baseline başarımı düşük; bu özelliklerle belirgin ayrışma görülmedi."

    report = ["# Steganografi Veri Seti Adli Bilişim Analiz Raporu", "",
              f"Kök klasör: `{ROOT}`", "", "## 1. README özeti", "",
              "README toplam 2.835 görsel bildiriyor: train 1.984 (%70), validation 426 (%15), test 425 (%15). Bildirilen yöntemler BPCS, LSB ve PVD; seed 42 ve split yapısını koruma bilgisi verilmiş.",
              "README’de verinin üretim kaynağı/iş akışı, gömme oranı veya payload, görsel boyutu ya da lisans belirtilmemiş. CLEAN klasörünün README’deki ağaç ve sınıf adetleri listesinde olmaması bir dokümantasyon tutarsızlığıdır.", "",
              "## 2. Görsel istatistikleri", "", markdown_table(summary), "",
              "## 3. Sınıf dengesi", "", markdown_table(counts.reset_index()), "", markdown_table(balance_df), "",
              "Sayım oranları her splitte CLEAN ile toplam stego sayısını karşılaştırır. Sınıflar arasındaki farkı yorumlarken mutlak adetler ve oranlar birlikte değerlendirilmelidir.", "",
              "## 4. Veri sızıntısı kontrolleri", "",
              f"- MD5 ile farklı splitlerde aynı byte içeriği bulunan hash grubu: **{len(leaks)}**.",
              f"- Aynı dosya adına sahip olup farklı splitlerde ve farklı sınıflarda görülen kaynak adayı grubu: **{len(cross_name)}**.",
              "- Dosya adı kontrolü sezgiseldir: yeniden adlandırılmış türevleri bulamaz ve aynı adın tesadüfen kullanılmış olabileceğini dışlamaz.", "",
              "### Eşleşme ayrıntıları", ""]
    if len(leaks):
        for r in leaks.itertuples(): report.append(f"- MD5 `{r.md5}`; splitler {', '.join(r.splits)}; " + ", ".join(f"`{x.relative_to(ROOT)}`" for x in r.paths))
    else: report.append("Splitler arası MD5 eşleşmesi bulunmadı.")
    if len(cross_name):
        for name, r in cross_name.iterrows(): report.append(f"- `{name}`: splitler {', '.join(r.splits)}, sınıflar {', '.join(r.classes)}")
    else: report.append("Dosya adına göre farklı splitlerde sınıflar arası eşleşme bulunmadı.")
    report += ["", "## 5. Dosya boyutu önyargısı testi", "",
               f"Train üzerinde eğitilen Random Forest, testte CLEAN/stego ikili ayrımı: **Accuracy {acc:.4f}; F1 (stego) {f1:.4f}**. Özellikler: dosya boyutu (KB), genişlik ve yükseklik.", "",
               "```text", classification_report(test.target, pred, labels=[0, 1], target_names=["CLEAN", "stego"], zero_division=0).rstrip(), "```", "",
               bias_note, "", "## 6. Sorunlar ve öneriler", "",
               "- README’ye kaynak veri, üretim kodu/ayarları, payload ve gömme oranı, çözünürlük, lisans ve CLEAN sınıfı bilgileri eklenmeli.",
               "- Splitler arası MD5 veya kaynak adı eşleşmeleri varsa aynı kaynak ailesi tek bir splitte tutulmalı; eşleşmeler manuel doğrulanmalı.",
               "- Boyut baseline’ı yüksekse sınıf başına dosya boyutu/çözünürlük dağılımları dengelenmeli ve boyut eşleştirilmiş bir test setinde yeniden ölçülmeli.",
               "- Dosya adına dayalı kontrol yeniden adlandırılmış türevleri yakalayamaz; gerektiğinde perceptual hash veya görsel benzerlik incelemesi eklenmeli.",
               "- Bu rapor dosyaları yalnızca okur; `analiz_raporu.md` ve `analyze_dataset.py` üretir."]
    if bad:
        report += ["", "### Okunamayan dosyalar", ""] + [f"- `{p}`: {e}" for p, e in bad]
    out = ROOT / "analiz_raporu.md"
    out.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"\nRapor kaydedildi: {out}")
    print("README içerik özeti: toplam 2835; train 1984; validation 426; test 425; yöntem BPCS/LSB/PVD; seed 42; üretim, payload, çözünürlük ve lisans belirtilmemiş.")
    print("Sorunlar/öneriler raporun sonunda listelendi.")


if __name__ == "__main__":
    main()
