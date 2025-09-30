# การแก้ปัญหา Python Environment

## ปัญหา "externally-managed-environment"

หากคุณเจอข้อผิดพลาดนี้:
```
error: externally-managed-environment
× This environment is externally managed
```

## วิธีแก้ไข (แนะนำ)

### 1. สร้าง Virtual Environment
```bash
# สร้าง virtual environment
./run.sh venv

# เปิดใช้งาน virtual environment
source venv/bin/activate

# ติดตั้ง dependencies
./run.sh install

# รันโปรแกรม
./run.sh test
./run.sh small

# ปิด virtual environment เมื่อใช้เสร็จ
deactivate
```

### 2. การใช้งานแบบเต็ม
```bash
# เริ่มต้นครั้งเดียว
./run.sh venv
source venv/bin/activate
./run.sh install

# ทุกครั้งที่ใช้งาน
source venv/bin/activate
./run.sh small  # หรือคำสั่งอื่นๆ
deactivate
```

## วิธีอื่น (ไม่แนะนำ)

### ติดตั้งด้วย --user flag
```bash
pip3 install --user -r requirements.txt
```

### ติดตั้งด้วย --break-system-packages (อันตราย)
```bash
pip3 install --break-system-packages -r requirements.txt
```

## การใช้ pipx (ทางเลือก)
```bash
# ติดตั้ง pipx
brew install pipx

# ติดตั้งแพคเกจผ่าน pipx
pipx install pillow
pipx install opencv-python
pipx install numpy
pipx install pytesseract
pipx install matplotlib
```

## สรุป

**วิธีที่แนะนำที่สุด**: ใช้ virtual environment
1. `./run.sh venv`
2. `source venv/bin/activate` 
3. `./run.sh install`
4. ใช้งานตามปกติ
5. `deactivate` เมื่อเสร็จ
