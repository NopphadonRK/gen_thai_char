#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tesseract Training Data Preparation Script
Converts generated dataset to Tesseract training format
"""

import os
import shutil
import subprocess
from pathlib import Path

class TesseractTrainingPrep:
    """Prepare dataset for Tesseract training"""
    
    def __init__(self, dataset_dir: str, lang_code: str = "thai_plate"):
        self.dataset_dir = Path(dataset_dir)
        self.lang_code = lang_code
        self.train_dir = self.dataset_dir / "train_data"
        
    def convert_to_tiff(self):
        """Convert PNG images to TIFF format (preferred by Tesseract)"""
        print("Converting images to TIFF format...")
        
        images_dir = self.dataset_dir / "images"
        tiff_dir = self.train_dir / "tiff_images"
        tiff_dir.mkdir(exist_ok=True)
        
        for png_file in images_dir.glob("*.png"):
            tiff_file = tiff_dir / f"{png_file.stem}.tif"
            
            # Convert using PIL
            from PIL import Image
            img = Image.open(png_file)
            img.save(tiff_file, format='TIFF')
        
        print(f"Converted {len(list(images_dir.glob('*.png')))} images to TIFF")
    
    def create_training_files(self):
        """Create files needed for Tesseract training"""
        print("Creating Tesseract training files...")
        
        # Copy box files to training directory
        box_dir = self.dataset_dir / "box"
        for box_file in box_dir.glob("*.box"):
            shutil.copy2(box_file, self.train_dir)
        
        # Copy TIFF images to training directory
        tiff_dir = self.train_dir / "tiff_images"
        for tiff_file in tiff_dir.glob("*.tif"):
            shutil.copy2(tiff_file, self.train_dir)
        
        print("Training files prepared")
    
    def create_font_properties(self):
        """Create font properties file"""
        font_props_path = self.train_dir / f"{self.lang_code}.font_properties"
        
        with open(font_props_path, 'w') as f:
            # Font properties: fontname italic bold fixed serif fraktur
            f.write("ThangLuang 0 0 0 0 0\n")
        
        print(f"Created font properties: {font_props_path}")
    
    def generate_tr_files(self):
        """Generate .tr files using tesseract"""
        print("Generating .tr files...")
        
        os.chdir(self.train_dir)
        
        # Get list of image files
        tiff_files = list(self.train_dir.glob("*.tif"))
        
        for tiff_file in tiff_files[:10]:  # Process first 10 for testing
            base_name = tiff_file.stem
            box_file = self.train_dir / f"{base_name}.box"
            
            if box_file.exists():
                cmd = [
                    "tesseract", 
                    str(tiff_file), 
                    base_name, 
                    "box.train"
                ]
                
                try:
                    subprocess.run(cmd, check=True, capture_output=True)
                    print(f"Generated .tr file for {base_name}")
                except subprocess.CalledProcessError as e:
                    print(f"Error generating .tr file for {base_name}: {e}")
        
        print("Finished generating .tr files")
    
    def create_unicharset(self):
        """Create unicharset file"""
        print("Creating unicharset...")
        
        os.chdir(self.train_dir)
        
        # Find all .box files
        box_files = list(self.train_dir.glob("*.box"))
        
        if box_files:
            cmd = ["unicharset_extractor"] + [str(f) for f in box_files[:100]]
            
            try:
                subprocess.run(cmd, check=True)
                print("Unicharset created successfully")
            except subprocess.CalledProcessError as e:
                print(f"Error creating unicharset: {e}")
    
    def create_training_instructions(self):
        """Create instructions for manual training"""
        instructions_path = self.train_dir / "TRAINING_INSTRUCTIONS.md"
        
        instructions = f"""# Tesseract Training Instructions for {self.lang_code}

## Prerequisites
Make sure you have Tesseract development tools installed:
```bash
# On macOS
brew install tesseract

# On Ubuntu/Debian
sudo apt-get install tesseract-ocr tesseract-ocr-dev
```

## Training Steps

### 1. Generate .tr files (if not already done)
```bash
cd {self.train_dir}

# For each image
tesseract [imagename].tif [imagename] box.train
```

### 2. Create unicharset
```bash
unicharset_extractor *.box
```

### 3. Create shape table
```bash
shapeclustering -F {self.lang_code}.font_properties -U unicharset *.tr
```

### 4. Create clustering
```bash
mftraining -F {self.lang_code}.font_properties -U unicharset -O {self.lang_code}.unicharset *.tr
```

### 5. Create normproto
```bash
cntraining *.tr
```

### 6. Rename files
```bash
mv shapetable {self.lang_code}.shapetable
mv normproto {self.lang_code}.normproto
mv inttemp {self.lang_code}.inttemp
mv pffmtable {self.lang_code}.pffmtable
```

### 7. Combine into traineddata
```bash
combine_tessdata {self.lang_code}.
```

### 8. Install the trained model
```bash
# Copy to Tesseract data directory
sudo cp {self.lang_code}.traineddata /usr/local/share/tessdata/
# or
sudo cp {self.lang_code}.traineddata /usr/share/tesseract-ocr/4.00/tessdata/
```

### 9. Test the model
```bash
tesseract test_image.png output -l {self.lang_code}
```

## Notes
- This training data is specifically for Thai license plates
- The model works best with images similar to the training data
- You may need to adjust image preprocessing for optimal results
"""
        
        with open(instructions_path, 'w', encoding='utf-8') as f:
            f.write(instructions)
        
        print(f"Training instructions created: {instructions_path}")
    
    def prepare_all(self):
        """Run all preparation steps"""
        self.convert_to_tiff()
        self.create_training_files()
        self.create_font_properties()
        self.create_unicharset()
        self.create_training_instructions()
        
        print(f"\nTraining preparation complete!")
        print(f"Training data directory: {self.train_dir}")
        print(f"Next steps: Follow instructions in {self.train_dir}/TRAINING_INSTRUCTIONS.md")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Prepare dataset for Tesseract training')
    parser.add_argument('--dataset_dir', type=str, default='dataset',
                       help='Dataset directory')
    parser.add_argument('--lang_code', type=str, default='thai_plate',
                       help='Language code for the model')
    
    args = parser.parse_args()
    
    prep = TesseractTrainingPrep(args.dataset_dir, args.lang_code)
    prep.prepare_all()

if __name__ == "__main__":
    main()
