# Tesseract Training Instructions for Thai License Plates

## 📁 Dataset Structure (After Conversion)

```
tesseract_data/
├── plate_000001.tif           # TIF images (10,000 files)
├── plate_000001.box           # Bounding box files (10,000 files)
├── plate_000001.gt.txt        # Ground truth files (10,000 files)
├── thai_plate.font_properties # Font properties
└── thai_plate.training_files.txt # Training file list
```

## 🔧 Prerequisites

### 1. Install Tesseract Development Tools
```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt-get install tesseract-ocr tesseract-ocr-dev

# Check installation
tesseract --version
```

### 2. Verify Tools
```bash
# Check if training tools are available
which text2image
which tesseract
which unicharset_extractor
which shapeclustering
which mftraining
which cntraining
which combine_tessdata
```

## 🚀 Training Steps

### Step 1: Navigate to Training Directory
```bash
cd tesseract_data
```

### Step 2: Generate .tr Files
```bash
# Generate training files from box files
for file in *.tif; do
    base=$(basename "$file" .tif)
    echo "Processing $base..."
    tesseract "$base.tif" "$base" box.train
done
```

### Step 3: Create Character Set
```bash
# Extract unique characters from all box files
unicharset_extractor *.box
```

### Step 4: Create Shape Table
```bash
# Create shape clustering
shapeclustering -F thai_plate.font_properties -U unicharset *.tr
```

### Step 5: Create Character Features
```bash
# Create character features
mftraining -F thai_plate.font_properties -U unicharset -O thai_plate.unicharset *.tr
```

### Step 6: Create Normalization Prototype
```bash
# Create normalization prototype
cntraining *.tr
```

### Step 7: Rename Generated Files
```bash
# Rename files to match language code
mv shapetable thai_plate.shapetable
mv normproto thai_plate.normproto
mv inttemp thai_plate.inttemp
mv pffmtable thai_plate.pffmtable
```

### Step 8: Combine Training Data
```bash
# Combine all training data into final model
combine_tessdata thai_plate.
```

### Step 9: Install Trained Model
```bash
# Find Tesseract data directory
tesseract --print-parameters | grep tessdata

# Copy trained model (adjust path as needed)
sudo cp thai_plate.traineddata /opt/homebrew/share/tessdata/
# or
sudo cp thai_plate.traineddata /usr/local/share/tessdata/
# or
sudo cp thai_plate.traineddata /usr/share/tesseract-ocr/4.00/tessdata/
```

### Step 10: Test the Model
```bash
# Test with a sample image
tesseract sample_license_plate.jpg output -l thai_plate
cat output.txt
```

## 🐍 Python Usage

After training, use the model in Python:

```python
import pytesseract
from PIL import Image

# Load image
img = Image.open('license_plate.jpg')

# Use custom trained model
text = pytesseract.image_to_string(img, lang='thai_plate', config='--psm 8')

print(f"Detected text: {text}")
```

## 📊 Training Script (Automated)

```bash
#!/bin/bash
# automated_training.sh

echo "Starting Tesseract training for Thai license plates..."

# Step 1: Generate .tr files
echo "Generating .tr files..."
for file in *.tif; do
    base=$(basename "$file" .tif)
    tesseract "$base.tif" "$base" box.train 2>/dev/null
done

# Step 2: Create unicharset
echo "Creating unicharset..."
unicharset_extractor *.box

# Step 3: Shape clustering
echo "Creating shape table..."
shapeclustering -F thai_plate.font_properties -U unicharset *.tr

# Step 4: Feature training
echo "Training features..."
mftraining -F thai_plate.font_properties -U unicharset -O thai_plate.unicharset *.tr

# Step 5: Normalization training
echo "Training normalization..."
cntraining *.tr

# Step 6: Rename files
echo "Renaming files..."
mv shapetable thai_plate.shapetable
mv normproto thai_plate.normproto
mv inttemp thai_plate.inttemp
mv pffmtable thai_plate.pffmtable

# Step 7: Combine data
echo "Combining training data..."
combine_tessdata thai_plate.

echo "Training complete! Model saved as thai_plate.traineddata"
echo "Install with: sudo cp thai_plate.traineddata /path/to/tessdata/"
```

## 🔍 Troubleshooting

### Common Issues:

1. **"command not found" errors**
   - Install tesseract development package
   - Check PATH environment variable

2. **"Error opening data file" during training**
   - Verify all .box files are valid
   - Check file permissions

3. **Poor recognition results**
   - Increase training data
   - Verify bounding box accuracy
   - Adjust image preprocessing

4. **Memory issues**
   - Train with subset of data first
   - Increase system memory

### Validation:

```bash
# Check if training files were created
ls -la *.tr | wc -l  # Should match number of .tif files

# Verify unicharset contains Thai characters
cat unicharset | head -20

# Test model before installation
tesseract test_image.tif output -l thai_plate --tessdata-dir .
```

## 📈 Performance Tips

1. **Quality over quantity**: Better to have fewer high-quality images than many poor ones
2. **Consistent formatting**: All training images should have similar characteristics
3. **Balanced dataset**: Include all characters and patterns equally
4. **Validation set**: Keep some images for testing (not included in training)

---

**Training dataset for Thai license plate OCR is ready!** 🎯

Total training samples: 10,000 images with accurate bounding boxes
Supported patterns: กข1234, 1กข2345, กข 1234, 1กข 2345
