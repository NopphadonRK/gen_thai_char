# Thai License Plate OCR Dataset Generator

ระบบสร้าง dataset สำหรับ train Tesseract OCR model ให้อ่านป้ายทะเบียนรถไทยได้

## รูปแบบป้ายทะเบียนที่รองรับ

- **ccnnnn**: ตัวอักษรไทย 2 ตัว + เลข 4 ตัว (เช่น กข1234)
- **nccnnnn**: เลข 1 ตัว + ตัวอักษรไทย 2 ตัว + เลข 4 ตัว (เช่น 1กข2345)
- **cc nnnn**: แบบมีช่องว่าง (เช่น กข 1234)
- **ncc nnnn**: แบบมีช่องว่าง (เช่น 1กข 2345)

## การติดตั้ง

### 1. สร้าง Virtual Environment (แนะนำ)
```bash
# สร้าง virtual environment
./run.sh venv

# เปิดใช้งาน virtual environment  
source venv/bin/activate

# ติดตั้ง Python dependencies
./run.sh install
```

### 2. ทางเลือกอื่น (หากไม่ต้องการใช้ virtual environment)
```bash
# ติดตั้งด้วย --user flag
pip3 install --user -r requirements.txt

# หรือใช้ pipx
brew install pipx
pipx install pillow opencv-python numpy pytesseract matplotlib
```

### 2. ติดตั้ง Tesseract OCR
```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt-get install tesseract-ocr tesseract-ocr-dev

# Windows
# ดาวน์โหลดจาก https://github.com/UB-Mannheim/tesseract/wiki
```

## การใช้งาน

**สำคัญ**: ทุกครั้งที่ใช้งาน ให้เปิด virtual environment ก่อน:
```bash
source venv/bin/activate
```

### 1. สร้าง Dataset
```bash
python generate_dataset.py --num_images 10000 --font ThangLuang.ttf --output dataset

# หรือใช้ helper script
./run.sh small   # สร้าง 1000 รูป
./run.sh full    # สร้าง 10000 รูป
```

พารามิเตอร์:
- `--num_images`: จำนวนรูปภาพที่ต้องการสร้าง (default: 10000)
- `--font`: path ไปยังไฟล์ฟอนต์ไทย (default: ThangLuang.ttf)
- `--output`: โฟลเดอร์ output (default: dataset)
- `--font_sizes`: ขนาดฟอนต์ที่ต้องการ (default: [60,70,80,90,100])

### 2. เตรียมข้อมูลสำหรับ Training
```bash
python prepare_training.py --dataset_dir dataset --lang_code thai_plate
```

### 3. Train Tesseract Model
ทำตามคำแนะนำในไฟล์ `dataset/train_data/TRAINING_INSTRUCTIONS.md`

### 4. ทดสอบ Model
```bash
# ทดสอบรูปเดียว
python test_model.py --image test_image.png --lang_code thai_plate

# ทดสอบ dataset
python test_model.py --test_dir dataset/images --ground_truth_dir dataset/ground_truth --lang_code thai_plate --report test_report.md
```

## โครงสร้างไฟล์

```
gen_thai_char/
├── ThangLuang.ttf              # ฟอนต์ไทย
├── generate_dataset.py         # สคริปต์สร้าง dataset
├── prepare_training.py         # เตรียมข้อมูลสำหรับ training
├── test_model.py              # ทดสอบ model
├── requirements.txt           # Python dependencies
├── README.md                  # คำแนะนำ
└── dataset/                   # ผลลัพธ์ dataset
    ├── images/                # รูปภาพป้ายทะเบียน
    ├── ground_truth/          # ข้อความที่ถูกต้อง (.gt.txt)
    ├── box/                   # bounding box ของตัวอักษร (.box)
    └── train_data/            # ข้อมูลสำหรับ training
```

## ลองทดสอบ

### Quick Start (แนะนำสำหรับมือใหม่)
```bash
# ตั้งค่าครั้งเดียว
./run.sh venv                    # สร้าง virtual environment
source venv/bin/activate         # เปิดใช้งาน virtual environment
./run.sh install                 # ติดตั้ง dependencies

# ทดสอบระบบ
./run.sh test                    # ทดสอบการทำงานพื้นฐาน

# สร้าง dataset เล็ก
./run.sh small                   # สร้าง 1000 รูปสำหรับทดสอบ

# ดูผลลัพธ์
./run.sh preview                 # ดูสถิติและตัวอย่าง

# ปิด virtual environment เมื่อใช้เสร็จ
deactivate
```

### สร้าง dataset ขนาดเล็กเพื่อทดสอบ
```bash
# เปิด virtual environment (ถ้ายังไม่เปิด)
source venv/bin/activate

# สร้าง dataset ทดสอบ
python generate_dataset.py --num_images 100 --font ThangLuang.ttf --output test_dataset
```

### ดูตัวอย่างรูปภาพที่สร้าง
รูปภาพจะถูกสร้างในโฟลเดอร์ `dataset/images/`

### ดูข้อความ ground truth
```bash
cat dataset/ground_truth/plate_000001.gt.txt
```

### ดูข้อมูล bounding box
```bash
cat dataset/box/plate_000001.box
```

## การปรับแต่ง

### เพิ่มตัวอักษรหรือรูปแบบใหม่
แก้ไขในไฟล์ `generate_dataset.py`:
- `self.thai_chars`: รายการตัวอักษรไทย
- `self.patterns`: รูปแบบป้ายทะเบียน
- `self.pattern_weights`: น้ำหนักของแต่ละรูปแบบ

### ปรับการ augmentation
แก้ไขในฟังก์ชัน `apply_augmentations()`:
- การหมุน (rotation)
- การเบลอ (blur) 
- ความสว่าง/คอนทราสต์
- สัญญาณรบกวน (noise)

### เปลี่ยนขนาดรูปภาพ
แก้ไขพารามิเตอร์ `image_sizes` ในฟังก์ชัน `generate_dataset()`

## การแก้ไขปัญหา

### ปัญหา "externally-managed-environment"
```
error: externally-managed-environment
× This environment is externally managed
```

**วิธีแก้ไข:**
```bash
# สร้าง virtual environment
./run.sh venv

# เปิดใช้งาน virtual environment
source venv/bin/activate

# ติดตั้ง dependencies
./run.sh install
```

### ไม่สามารถโหลดฟอนต์ได้
- ตรวจสอบ path ของไฟล์ฟอนต์
- ให้แน่ใจว่าไฟล์ฟอนต์รองรับตัวอักษรไทย

### Tesseract ไม่พบ
- ติดตั้ง Tesseract ใหม่
- ตรวจสอบ PATH environment variable

### Model ให้ผลลัพธ์ไม่ดี
- เพิ่มจำนวน training data
- ปรับการ preprocessing รูปภาพ
- เพิ่มความหลากหลายของ augmentation

## ข้อมูลเพิ่มเติม

- [Tesseract Documentation](https://tesseract-ocr.github.io/)
- [Thai Language Support](https://github.com/tesseract-ocr/tessdata)
- [Training Tesseract](https://tesseract-ocr.github.io/tessdoc/Training-Tesseract.html)
