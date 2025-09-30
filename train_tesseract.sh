#!/bin/bash
# Automated Tesseract Training Script for Thai License Plates

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_step() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if we're in the right directory
if [ ! -f "thai_plate.font_properties" ]; then
    print_error "Not in tesseract training directory!"
    echo "Please cd to the directory containing .tif and .box files"
    exit 1
fi

# Check required tools
print_step "Checking Required Tools"
required_tools=("tesseract" "unicharset_extractor" "shapeclustering" "mftraining" "cntraining" "combine_tessdata")

for tool in "${required_tools[@]}"; do
    if command -v "$tool" &> /dev/null; then
        print_success "$tool found"
    else
        print_error "$tool not found"
        echo "Please install tesseract development tools"
        exit 1
    fi
done

# Count files
tif_count=$(ls *.tif 2>/dev/null | wc -l)
box_count=$(ls *.box 2>/dev/null | wc -l)

print_step "Checking Training Data"
echo "TIF files: $tif_count"
echo "BOX files: $box_count"

if [ "$tif_count" -eq 0 ] || [ "$box_count" -eq 0 ]; then
    print_error "No training files found!"
    exit 1
fi

if [ "$tif_count" -ne "$box_count" ]; then
    print_warning "TIF and BOX file counts don't match"
fi

print_success "Found $tif_count training samples"

# Start training
print_step "Step 1: Generating .tr Files"
tr_generated=0
tr_failed=0

for file in *.tif; do
    base=$(basename "$file" .tif)
    
    if [ -f "$base.box" ]; then
        if tesseract "$base.tif" "$base" box.train 2>/dev/null; then
            tr_generated=$((tr_generated + 1))
        else
            tr_failed=$((tr_failed + 1))
            print_warning "Failed to generate .tr for $base"
        fi
    else
        print_warning "Missing .box file for $base"
    fi
    
    # Progress indicator
    if [ $((tr_generated % 500)) -eq 0 ] && [ $tr_generated -gt 0 ]; then
        echo "Generated $tr_generated .tr files..."
    fi
done

print_success "Generated $tr_generated .tr files ($tr_failed failed)"

if [ $tr_generated -eq 0 ]; then
    print_error "No .tr files generated!"
    exit 1
fi

# Step 2: Create unicharset
print_step "Step 2: Creating Unicharset"
if unicharset_extractor *.box; then
    char_count=$(wc -l < unicharset)
    print_success "Created unicharset with $char_count characters"
else
    print_error "Failed to create unicharset"
    exit 1
fi

# Step 3: Shape clustering
print_step "Step 3: Creating Shape Table"
if shapeclustering -F thai_plate.font_properties -U unicharset *.tr; then
    print_success "Shape clustering completed"
else
    print_error "Shape clustering failed"
    exit 1
fi

# Step 4: Feature training
print_step "Step 4: Training Character Features"
if mftraining -F thai_plate.font_properties -U unicharset -O thai_plate.unicharset *.tr; then
    print_success "Feature training completed"
else
    print_error "Feature training failed"
    exit 1
fi

# Step 5: Normalization training
print_step "Step 5: Training Normalization"
if cntraining *.tr; then
    print_success "Normalization training completed"
else
    print_error "Normalization training failed"
    exit 1
fi

# Step 6: Rename files
print_step "Step 6: Organizing Training Files"
files_to_rename=("shapetable" "normproto" "inttemp" "pffmtable")

for file in "${files_to_rename[@]}"; do
    if [ -f "$file" ]; then
        mv "$file" "thai_plate.$file"
        print_success "Renamed $file to thai_plate.$file"
    else
        print_warning "$file not found"
    fi
done

# Step 7: Combine training data
print_step "Step 7: Creating Final Model"
if combine_tessdata thai_plate.; then
    print_success "Training model created: thai_plate.traineddata"
else
    print_error "Failed to create training model"
    exit 1
fi

# Verify the model
if [ -f "thai_plate.traineddata" ]; then
    model_size=$(du -h thai_plate.traineddata | cut -f1)
    print_success "Model size: $model_size"
else
    print_error "Model file not created"
    exit 1
fi

# Installation instructions
print_step "Training Complete!"
echo ""
echo "🎉 Thai license plate OCR model successfully trained!"
echo ""
echo "📁 Generated files:"
echo "   - thai_plate.traineddata (the trained model)"
echo "   - thai_plate.unicharset"
echo "   - thai_plate.shapetable"
echo "   - thai_plate.normproto"
echo "   - thai_plate.inttemp"
echo "   - thai_plate.pffmtable"
echo ""
echo "🚀 To install the model:"
echo "   1. Find tessdata directory:"
echo "      tesseract --print-parameters | grep tessdata"
echo ""
echo "   2. Copy model (choose appropriate path):"
echo "      sudo cp thai_plate.traineddata /opt/homebrew/share/tessdata/"
echo "      # or"
echo "      sudo cp thai_plate.traineddata /usr/local/share/tessdata/"
echo "      # or" 
echo "      sudo cp thai_plate.traineddata /usr/share/tesseract-ocr/4.00/tessdata/"
echo ""
echo "🧪 To test the model:"
echo "   tesseract test_image.jpg output -l thai_plate"
echo ""
echo "🐍 Python usage:"
echo "   import pytesseract"
echo "   text = pytesseract.image_to_string(image, lang='thai_plate')"

# Clean up intermediate files
read -p "Delete intermediate training files (.tr, etc.)? [y/N]: " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_step "Cleaning Up"
    rm -f *.tr
    print_success "Cleaned up intermediate files"
fi

print_success "Training completed successfully!"
