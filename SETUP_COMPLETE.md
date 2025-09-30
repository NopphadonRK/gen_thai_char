# Thai License Plate OCR Dataset - Setup Complete! 🎉

## ✅ สิ่งที่เสร็จแล้ว:

### 1. ระบบสร้าง Dataset
- ✅ แก้ไข bounding boxes ให้ถูกต้องแม่นยำ
- ✅ รองรับรูปแบบป้ายทะเบียนไทย 4 แบบ (ccnnnn, nccnnnn, cc nnnn, ncc nnnn)
- ✅ ขนาดฟอนต์และภาพเหมาะสม (ไม่หลุดเฟรม)
- ✅ สร้างไฟล์ .png, .gt.txt, .box ครบถ้วน

### 2. ข้อมูลที่สร้าง
- 🖼️ **Images**: รูปภาพป้ายทะเบียนจำลอง
- 📝 **Ground Truth**: ข้อความที่ถูกต้อง (.gt.txt)
- 📦 **Bounding Boxes**: ตำแหน่งแต่ละตัวอักษร (.box)
- 📋 **Training List**: รายการไฟล์สำหรับ training

## 🚀 ขั้นตอนต่อไป:

### 1. เตรียมข้อมูลสำหรับ Tesseract
```bash
source venv/bin/activate
python prepare_training.py --dataset_dir final_dataset --lang_code thai_plate
```

### 2. Train Tesseract Model
ทำตามคำแนะนำในไฟล์:
```
final_dataset/train_data/TRAINING_INSTRUCTIONS.md
```

### 3. ทดสอบ Model
```bash
python test_model.py --test_dir final_dataset/images --ground_truth_dir final_dataset/ground_truth --lang_code thai_plate
```

## 📋 โครงสร้างไฟล์

```
final_dataset/
├── images/           # รูปภาพป้ายทะเบียน (1000 รูป)
├── ground_truth/     # ข้อความที่ถูกต้อง (.gt.txt)
├── box/             # bounding boxes (.box)
└── train_data/      # ข้อมูลสำหรับ training
    ├── TRAINING_INSTRUCTIONS.md
    ├── thai_plate.font_properties
    └── thai_plate.training_files.txt
```

## 🎯 คุณสมบัติ Dataset

### รูปแบบป้ายทะเบียนที่รองรับ:
- **กข1234** (40%) - ตัวอักษรไทย 2 ตัว + เลข 4 ตัว
- **1กข2345** (40%) - เลข 1 ตัว + ตัวอักษรไทย 2 ตัว + เลข 4 ตัว
- **กข 1234** (10%) - แบบมีช่องว่าง
- **1กข 2345** (10%) - แบบมีช่องว่างและเลขนำหน้า

### ตัวอักษรไทยที่ใช้:
ก ข ค ง จ ฉ ช ซ ฌ ญ ด ต ถ ท ธ น บ ป ผ ฝ พ ฟ ภ ม ย ร ล ว ศ ษ ส ห ฬ อ ฮ

### ขนาดและคุณภาพ:
- **ขนาดภาพ**: 400x110, 450x120, 500x140 pixels
- **ขนาดฟอนต์**: 16-24 points
- **Text coverage**: 0.5-3% (ไม่หลุดเฟรม)
- **Bounding boxes**: แม่นยำระดับ pixel

## 💡 การใช้งาน

### สำหรับ Training:
1. Dataset นี้พร้อมใช้ train Tesseract OCR model
2. ใช้ language code: `thai_plate`
3. Trained model จะอ่านป้ายทะเบียนไทยได้

### สำหรับ Testing:
```python
import pytesseract
from PIL import Image

img = Image.open('license_plate.jpg')
text = pytesseract.image_to_string(img, lang='thai_plate')
print(text)
```

## 🔧 Troubleshooting

หากมีปัญหา:
1. ตรวจสอบ virtual environment: `source venv/bin/activate`
2. ตรวจสอบ dependencies: `pip list`
3. ดู log การ training ในไฟล์ TRAINING_INSTRUCTIONS.md

---

**Dataset สำหรับ Thai License Plate OCR พร้อมใช้งานแล้ว!** 🎉
