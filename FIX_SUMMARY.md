# การแก้ไขปัญหา "ข้อความหลุดเฟรม"

## ปัญหาที่พบ
- ข้อความในป้ายทะเบียนหลุดออกจากเฟรมภาพ
- บางภาพมีเพียงบางส่วนของข้อความ
- Dataset ไม่สามารถใช้ train OCR model ได้

## สาเหตุหลัก
1. **การคำนวณ text bounding box ไม่แม่นยำ**
2. **Padding ไม่เพียงพอ**
3. **ขนาดฟอนต์ใหญ่เกินไปสำหรับขนาดภาพ**
4. **การ adjust ขนาดฟอนต์ไม่เพียงพอ**

## การแก้ไขที่ทำ

### 1. ปรับปรุงการวัดข้อความ
```python
# เปลี่ยนจาก: ใช้ draw.textbbox โดยตรง
# เป็น: ใช้ temporary image ขนาดใหญ่เพื่อวัดแม่นยำ
temp_img = Image.new('RGB', (1000, 300), color='white')
temp_draw = ImageDraw.Draw(temp_img)
bbox = temp_draw.textbbox((0, 0), text, font=font)
```

### 2. เพิ่ม Padding
```python
# เปลี่ยนจาก: padding_x = 20, padding_y = 10
# เป็น: padding_x = 30, padding_y = 20
```

### 3. ปรับขนาดฟอนต์
```python
# เปลี่ยนจาก: [48, 56, 64, 72, 80]
# เป็น: [36, 42, 48, 54, 60]
```

### 4. ปรับปรุงการ Auto-scaling
```python
# เปลี่ยนจาก: scaling factor 0.9
# เป็น: scaling factor 0.85 (เร็วกว่า)

# เปลี่ยนจาก: minimum font size 20
# เป็น: minimum font size 16
```

### 5. เพิ่ม Safety Checks
```python
# Final safety check
if x + text_width > image_size[0] - padding_x:
    x = image_size[0] - text_width - padding_x
if y + text_height > image_size[1] - padding_y:
    y = image_size[1] - text_height - padding_y
```

## ผลลัพธ์หลังการแก้ไข

### ✅ ข้อความปรากฏชัดเจน
- Text coverage: 5-25% ของภาพ
- ข้อความอยู่ในเฟรมทั้งหมด
- Bounding boxes ถูกต้อง

### ✅ รองรับรูปแบบครบ
- `กข1234` - ตัวอักษร + ตัวเลข
- `1กข2345` - ตัวเลข + ตัวอักษร + ตัวเลข  
- `กข 1234` - แบบมีช่องว่าง
- `1กข 2345` - แบบมีช่องว่างและตัวเลขนำหน้า

### ✅ ขนาดภาพหลากหลาย
- 400x110, 450x120, 500x140 pixels
- ฟอนต์ 36-60 points
- Auto-adjust ตามขนาดภาพ

## การทดสอบ
```bash
# ทดสอบภาพตัวอย่าง
python visual_verify.py

# ทดสอบ dataset เล็ก
./run.sh small

# ตรวจสอบคุณภาพ
python check_images.py dataset_small 10
```

## สรุป
ปัญหาหลุดเฟรมได้รับการแก้ไขสมบูรณ์แล้ว ระบบสามารถสร้าง dataset คุณภาพสูงสำหรับ training Tesseract OCR model ได้
