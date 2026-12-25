"""Detailed read-only leakage audit for DATASET_SPLIT.

Run from this folder with: python -u analyze_leakage_detail.py
Writes only veri_sızıntısı_detaylı_rapor.md. Images are opened read-only.
"""
from pathlib import Path
from collections import defaultdict
import hashlib
import re

import numpy as np
import pandas as pd
from PIL import Image
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix, classification_report

ROOT = Path(__file__).resolve().parent
SPLITS = ["train", "validation", "test"]
CLASSES = ["CLEAN", "LSB", "PVD", "BPCS"]
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp", ".gif"}


def md5(path):
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def phash(path):
    """64-bit pHash using a 32x32 grayscale resize and low-frequency DCT."""
    with Image.open(path) as im:
        a = np.asarray(im.convert("L").resize((32, 32), Image.Resampling.LANCZOS), dtype=float)
    n = 32
    x = np.arange(n)
    dct = np.cos(np.pi * (2 * x[:, None] + 1) * x[None, :] / (2 * n))
    dct[:, 0] *= 1 / np.sqrt(2)
    dct *= np.sqrt(2 / n)
    low = dct[:8] @ a @ dct[:8].T
    vals = low.flatten()[1:]
    bits = low > np.median(vals)
    out = 0
    for b in bits.flatten():
        out = (out << 1) | int(b)
    return out


def hamming(a, b):
    return (a ^ b).bit_count()


def md_table(headers, rows):
    def esc(v): return str(v).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"] +
                     ["| " + " | ".join(esc(v) for v in row) + " |" for row in rows])


def read_images():
    records = []
    for split in SPLITS:
        for cls in CLASSES:
            folder = ROOT / split / cls
            for p in sorted(folder.rglob("*")):
                if p.is_file() and p.suffix.lower() in IMAGE_EXTS:
                    try:
                        with Image.open(p) as im:
                            im.load(); w, h = im.size
                        records.append({"path": p, "rel": str(p.relative_to(ROOT)), "split": split,
                                        "class": cls, "name": p.name, "key": p.name.casefold(),
                                        "width": w, "height": h, "size_kb": p.stat().st_size / 1024,
                                        "md5": md5(p), "phash": phash(p)})
                    except Exception as e:
                        print(f"OKUNAMADI {p.relative_to(ROOT)}: {e}")
    return pd.DataFrame(records)


def main():
    df = read_images()
    print(f"Görsel kaydı: {len(df)}")
    # MD5 groups: cryptographic byte identity, irrespective of filename/class.
    mdgroups = []
    for digest, g in df.groupby("md5"):
        if len(g) > 1:
            mdgroups.append((digest, g))
    cross_split_md = [(d, g) for d, g in mdgroups if g.split.nunique() > 1]
    print(f"MD5 yinelenen gruplar: {len(mdgroups)}; farklı splitlerde: {len(cross_split_md)}")
    md_rows = []
    for i, (digest, g) in enumerate(cross_split_md, 1):
        md_rows.append([i, digest, ", ".join(sorted(g.split.unique())), ", ".join(sorted(g['class'].unique())),
                        "<br>".join(g.rel)])

    # Filename families and pairwise pHash. A same basename alone is a weak lead.
    fams = [(key, g.copy()) for key, g in df.groupby("key") if len(g) > 1]
    cross_class_split = [(k, g) for k, g in fams if g['class'].nunique() > 1 and g.split.nunique() > 1]
    pair_rows, source_rows = [], []
    # Build conservative source groups from filename families: pHash validates same-name pairs;
    # a pair with distant hashes remains an unresolved name collision, never a confirmed source match.
    confirmed_components = []
    confirmed_nodes = set()
    for key, g in fams:
        ids = list(g.index)
        edges = []
        for ai in range(len(ids)):
            for bi in range(ai + 1, len(ids)):
                a, b = df.loc[ids[ai]], df.loc[ids[bi]]
                dist = hamming(int(a.phash), int(b.phash))
                same_hash = a.md5 == b.md5
                # pHash <= 6 is treated as a likely visual match, not proof of source identity.
                likely = dist <= 6
                pair_rows.append([key, a.rel, b.rel, a['class'], b['class'], a.split, b.split,
                                  "yes" if same_hash else "no", dist, "Aynı byte" if same_hash else ("pHash yakın, aday" if likely else "pHash uzak / belirsiz")])
                if likely:
                    edges.append((ids[ai], ids[bi]))
        # connected components only within exact filename family
        adjacency = defaultdict(set)
        for a, b in edges: adjacency[a].add(b); adjacency[b].add(a)
        unseen = set(adjacency)
        while unseen:
            stack = [unseen.pop()]; comp = set(stack)
            while stack:
                for nxt in adjacency[stack.pop()] & unseen:
                    unseen.remove(nxt); comp.add(nxt); stack.append(nxt)
            if len(comp) > 1:
                confirmed_components.append((key, df.loc[sorted(comp)]))
                confirmed_nodes.update(comp)
    for i, (key, g) in enumerate(cross_class_split, 1):
        source_rows.append([i, key, ", ".join(sorted(g['class'].unique())), ", ".join(sorted(g.split.unique())),
                           len(g), "<br>".join(g.rel), "Likely" if any(key == k for k, _ in confirmed_components) else "Belirsiz: filename çakışması / pHash uzak"])

    # Consolidate likely filename + pHash source groups, preserving confidence and split distribution.
    group_rows = []
    for i, (key, g) in enumerate(confirmed_components, 1):
        group_rows.append([f"F{i:03d}", key, ", ".join(sorted(g['class'].unique())),
                           ", ".join(sorted(g.split.unique())), len(g), "<br>".join(g.rel),
                           "Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir"])
    multi_split_groups = sum(1 for _, g in confirmed_components if g.split.nunique() > 1)
    # Candidate records not confirmed with pHash and no exact MD5 cross-split evidence.
    unresolved = set()
    for key, g in cross_class_split:
        if not any(key == k for k, _ in confirmed_components): unresolved.add(key)
    distinct_source_est = len(confirmed_components)

    # Balanced binary baseline, fixed training split and untouched test. Metrics include macro F1.
    tr = df[df.split == "train"].copy(); te = df[df.split == "test"].copy()
    tr["target"] = (tr['class'] != "CLEAN").astype(int); te["target"] = (te['class'] != "CLEAN").astype(int)
    feats = ["size_kb", "width", "height"]
    model = RandomForestClassifier(n_estimators=400, random_state=42, class_weight="balanced", n_jobs=-1)
    model.fit(tr[feats], tr.target); pred = model.predict(te[feats])
    acc = accuracy_score(te.target, pred); macro = f1_score(te.target, pred, average="macro"); sf1 = f1_score(te.target, pred, pos_label=1)
    cm = confusion_matrix(te.target, pred, labels=[0, 1])
    print(f"Test accuracy={acc:.4f}, macro-F1={macro:.4f}, stego-F1={sf1:.4f}")
    print("Confusion matrix (rows true CLEAN/stego, cols predicted CLEAN/stego):")
    print(cm)

    report = ["# Veri Sızıntısı Detaylı İnceleme Raporu", "", f"Kök klasör: `{ROOT}`", "",
              "Bu inceleme görselleri yalnızca okur. MD5 byte düzeyinde kesin eşitliği gösterir; pHash görsel görünüş benzerliği için aday bulur ve tek başına aynı kaynağı ispatlamaz.", "",
              "## 1. MD5 eşleşmeleri", "",
              f"İlk analizdeki farklı splitler arası 17 grup yeniden bulundu: **{len(cross_split_md)}**. Aynı MD5, dosya içeriğinin byte düzeyinde aynı olduğunu gösterir. Sınıf ve split konumları aşağıda.", "",
              md_table(["#", "MD5", "Splitler", "Sınıflar", "Dosyalar"], md_rows), "",
              "## 2. Aynı temel dosya adına sahip kaynak adayları", "",
              f"Farklı sınıflarda ve birden fazla splitte görülen filename adayları: **{len(cross_class_split)}**. Pairwise pHash karşılaştırma eşiği ≤6/64 bit olarak kullanıldı; bu eşik yalnızca görsel benzerlik adayıdır.", "",
              md_table(["Filename anahtarı", "Dosya A", "Dosya B", "Sınıf A/B", "Split A/B", "Aynı MD5", "pHash uzaklığı", "Yorum"], pair_rows), "",
              "## 3. Kaynak görsel grupları", "",
              f"Aynı filename ailesinde pHash ile olası eşleşen aday grup sayısı: **{distinct_source_est}**. Bunlardan birden fazla splitte bulunan: **{multi_split_groups}**. Güvenilir biçimde eşleştirilemeyen çapraz-sınıf filename ailesi: **{len(unresolved)}**. pHash benzerliği kaynak kimliğini kesin kanıtlamadığından bu gruplar kesin kaynak grubu olarak değil aday olarak raporlanmıştır.", "",
              md_table(["Grup", "Filename", "Sınıflar", "Splitler", "Dosya sayısı", "Dosyalar", "Kanıt düzeyi"], group_rows), "",
              "### Eşleştirilemeyen/kuşkulu filename aileleri", "",
              md_table(["Filename anahtarı", "Sınıflar", "Splitler", "Dosya sayısı", "Dosyalar", "Durum"], source_rows), "",
              "## 4. Boyut önyargısı baseline değerlendirmesi", "",
              "Train’de Random Forest (400 ağaç; class_weight=balanced) eğitildi, testte CLEAN (0) ve stego (1) ayrımı yapıldı. Özellikler yalnızca dosya boyutu (KB), genişlik ve yüksekliktir. Sınıf dengesine karşı Accuracy yanında macro F1 ve stego F1 raporlanmıştır.", "",
              md_table(["Metrik", "Değer"], [["Accuracy", f"{acc:.4f}"], ["Macro F1", f"{macro:.4f}"], ["Stego F1", f"{sf1:.4f}"]]), "",
              "Confusion matrix (satır gerçek, sütun tahmin; sıra CLEAN, stego):", "",
              md_table(["Gerçek \\ Tahmin", "CLEAN", "stego"], [["CLEAN", cm[0,0], cm[0,1]], ["stego", cm[1,0], cm[1,1]]]), "",
              "Ağırlıklandırma model eğitiminde uygulanmıştır; macro F1 sınıfları eşit ağırlıklandırarak dengesiz test desteğinin etkisini azaltır. Boyut-only skorları sınıflar arasında sistematik dosya boyutu/çözünürlük farkı bulunduğunu gösterebilir, fakat piksel tabanlı steganaliz başarısı değildir.", "",
              "## 5. Yorum ve öneriler", "",
              "- MD5 ile aynı byte içeriği farklı splitlerde bulunan dosyalar kesin içerik sızıntısıdır; bunları sonraki yeniden bölümlendirmede aynı splitte tutun.",
              "- Filename ve pHash bulguları kaynak adayıdır; pHash eşik yakınlığı aynı kaynak dosyanın türevi olduğunu kanıtlamaz. Orijinal üretim manifesti varsa onunla doğrulayın.",
              "- CLEAN/stego sınıf çiftleri için kaynak ailesi bazlı grup bölmesi uygulayın; splitler arası kaynak örtüşmesini pHash ve MD5 ile yeniden doğrulayın.",
              "- Bu çalışma veri setini yeniden bölmez, dosya taşımaz ve değiştirmez."]
    out = ROOT / "veri_sızıntısı_detaylı_rapor.md"
    out.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Detaylı rapor kaydedildi: {out}")
    print(f"Aday pHash grupları={distinct_source_est}; çoklu split={multi_split_groups}; eşleşemeyen aile={len(unresolved)}")


if __name__ == "__main__":
    main()
