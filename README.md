# MiaForensics – Adli Bilişim AI Steganaliz Platformu

**MiaForensics**, dijital görüntülerde steganografik veri gizleme izlerini piksel düzeyinde incelemek için geliştirilmiş çift motorlu bir adli bilişim web platformudur. Görseller yeniden boyutlandırılmadan veya interpolasyon uygulanmadan `64×64` yamalar (`stride64_edge`) üzerinden analiz edilir.

## Mimari Özeti

- **Backend (`webapp/backend/`):** Python, FastAPI, Uvicorn, PyTorch, Pillow
  - `POST /api/analyze` → **EXP3-v4** (`SRMStegNet`, `groups=3`, `Norm-LSE tau=1.0`, ikili `RAW / STEGO`)
  - `POST /api/analyze/exp5` → **EXP5** (`Exp5SRMStegNet`, `groups=3`, `Norm-LSE tau=1.0`, 4 sınıflı `RAW / LSB / BPCS / PVD`)
  - `GET /health` → Her iki modelin bağımsız yükleme ve checkpoint durumunu raporlar.
- **Frontend (`webapp/frontend/`):** React, TypeScript, Vite, Tailwind CSS, IndexedDB, jsPDF
  - İkili ve 4 sınıflı analiz ekranı, yerel IndexedDB analiz geçmişi, A4 Türkçe adli PDF raporlama.
- **Model Ağırlıkları (`webapp/backend/weights/`):**
  - `best_model.pt` (EXP3-v4, Epoch 19)
  - `best_model_exp5.pt` (EXP5, Epoch 19)

## Kurulum ve Çalıştırma

### 1. Backend (FastAPI)
Gerekli Python paketleri: `fastapi`, `uvicorn`, `python-multipart`, `torch`, `numpy`, `pillow`

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --app-dir webapp\backend
```

### 2. Frontend (React + Vite)
```powershell
cd webapp\frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

Opsiyonel ortam değişkeni için `webapp/frontend/.env.example` dosyasını `.env` olarak kopyalayabilirsiniz (`VITE_API_BASE_URL=http://localhost:8000`).

## Analiz Modları

1. **İkili Tespit (EXP3-v4):** Görseli `RAW` veya `STEGO` olarak sınıflandırır (`0.50` karar eşiği).
2. **Yöntem Sınıflandırma (EXP5):** Görseli `RAW`, `LSB`, `BPCS` veya `PVD` yöntemlerinden biri olarak sınıflandırır ve 4 sınıf için modelin softmax skorlarını üretir. *Gizli mesajın içeriğini çözmez veya okumaz.*

---

# Steganography Dataset - Train/Test/Validation Split

## Dataset Information

- **Total Images**: 2835
- **Train Set**: 1984 images (70.0%)
- **Test Set**: 425 images (15.0%)
- **Validation Set**: 426 images (15.0%)

## Methods
- BPCS
- LSB
- PVD

## Directory Structure
```
DATASET_SPLIT/
├── train/
│   ├── BPCS/
│   ├── LSB/
│   └── PVD/
├── test/
│   ├── BPCS/
│   ├── LSB/
│   └── PVD/
└── validation/
    ├── BPCS/
    ├── LSB/
    └── PVD/
```

## Split Details

### Train Set
- BPCS: 672 files
- LSB: 672 files
- PVD: 640 files

### Test Set
- BPCS: 144 files
- LSB: 144 files
- PVD: 137 files

### Validation Set
- BPCS: 144 files
- LSB: 144 files
- PVD: 138 files

## Configuration
- **Train Ratio**: 70%
- **Test Ratio**: 15%
- **Validation Ratio**: 15%
- **Random Seed**: 42
- **Preserve Structure**: True

## Usage

### PyTorch
```python
from torchvision import datasets, transforms

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

train_dataset = datasets.ImageFolder('DATASET_SPLIT/train', transform=transform)
test_dataset = datasets.ImageFolder('DATASET_SPLIT/test', transform=transform)
val_dataset = datasets.ImageFolder('DATASET_SPLIT/validation', transform=transform)
```

### TensorFlow/Keras
```python
from tensorflow.keras.preprocessing.image import ImageDataGenerator

datagen = ImageDataGenerator(rescale=1./255)

train_generator = datagen.flow_from_directory(
    'DATASET_SPLIT/train',
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical'
)

test_generator = datagen.flow_from_directory(
    'DATASET_SPLIT/test',
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical'
)

val_generator = datagen.flow_from_directory(
    'DATASET_SPLIT/validation',
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical'
)
```
