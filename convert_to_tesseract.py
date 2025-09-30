#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convert dataset to Tesseract training format
- Convert PNG to TIF
- Move all files to same directory
"""

import os
import shutil
from PIL import Image
from pathlib import Path

def convert_dataset_for_tesseract(dataset_dir='final_dataset', output_dir='tesseract_data'):
    """Convert dataset to proper Tesseract training format"""
    
    dataset_path = Path(dataset_dir)
    output_path = Path(output_dir)
    
    # Create output directory
    output_path.mkdir(exist_ok=True)
    
    # Paths to input directories
    images_dir = dataset_path / 'images'
    gt_dir = dataset_path / 'ground_truth'
    box_dir = dataset_path / 'box'
    
    if not all([images_dir.exists(), gt_dir.exists(), box_dir.exists()]):
        print("❌ Required directories not found!")
        return
    
    print(f"Converting dataset from {dataset_dir} to {output_dir}")
    print("=" * 60)
    
    # Get list of image files
    png_files = list(images_dir.glob('*.png'))
    total_files = len(png_files)
    
    print(f"Found {total_files} PNG images to convert")
    
    converted_count = 0
    
    for i, png_file in enumerate(png_files):
        base_name = png_file.stem  # e.g., "plate_000001"
        
        # Define file paths
        gt_file = gt_dir / f"{base_name}.gt.txt"
        box_file = box_dir / f"{base_name}.box"
        
        # Skip if required files don't exist
        if not gt_file.exists() or not box_file.exists():
            print(f"⚠️  Skipping {base_name} - missing gt or box file")
            continue
        
        try:
            # Convert PNG to TIF
            img = Image.open(png_file)
            tif_path = output_path / f"{base_name}.tif"
            img.save(tif_path, format='TIFF')
            
            # Copy box file
            shutil.copy2(box_file, output_path / f"{base_name}.box")
            
            # Copy ground truth file (optional for some Tesseract workflows)
            shutil.copy2(gt_file, output_path / f"{base_name}.gt.txt")
            
            converted_count += 1
            
            if converted_count % 100 == 0:
                print(f"Converted {converted_count}/{total_files} files...")
                
        except Exception as e:
            print(f"❌ Error converting {base_name}: {e}")
    
    print(f"\n✅ Conversion complete!")
    print(f"Converted {converted_count} files")
    print(f"Output directory: {output_path.absolute()}")
    
    # Create font properties file
    create_font_properties(output_path)
    
    # Create training file list
    create_training_list(output_path)
    
    print(f"\n📁 Files in {output_dir}:")
    for ext in ['.tif', '.box', '.gt.txt']:
        count = len(list(output_path.glob(f'*{ext}')))
        print(f"  {ext} files: {count}")

def create_font_properties(output_path):
    """Create font properties file for Tesseract"""
    
    font_props_path = output_path / 'thai_plate.font_properties'
    
    with open(font_props_path, 'w') as f:
        # Format: fontname italic bold fixed serif fraktur
        f.write("ThangLuang 0 0 0 0 0\n")
    
    print(f"✅ Created font properties: {font_props_path}")

def create_training_list(output_path):
    """Create training file list"""
    
    training_list_path = output_path / 'thai_plate.training_files.txt'
    
    # Get list of TIF files
    tif_files = sorted(output_path.glob('*.tif'))
    
    with open(training_list_path, 'w') as f:
        for tif_file in tif_files:
            base_name = tif_file.stem
            f.write(f"{base_name}\n")
    
    print(f"✅ Created training list: {training_list_path} ({len(tif_files)} files)")

def verify_conversion(output_dir='tesseract_data'):
    """Verify the conversion was successful"""
    
    output_path = Path(output_dir)
    
    print(f"\n🔍 Verifying conversion in {output_dir}")
    print("=" * 40)
    
    # Count files
    tif_count = len(list(output_path.glob('*.tif')))
    box_count = len(list(output_path.glob('*.box')))
    gt_count = len(list(output_path.glob('*.gt.txt')))
    
    print(f"TIF files: {tif_count}")
    print(f"BOX files: {box_count}")
    print(f"GT files: {gt_count}")
    
    if tif_count == box_count:
        print("✅ TIF and BOX file counts match")
    else:
        print("❌ TIF and BOX file counts don't match")
    
    # Check a sample file
    tif_files = list(output_path.glob('*.tif'))
    if tif_files:
        sample_tif = tif_files[0]
        sample_base = sample_tif.stem
        sample_box = output_path / f"{sample_base}.box"
        
        print(f"\n📋 Sample verification: {sample_base}")
        
        # Check TIF
        try:
            img = Image.open(sample_tif)
            print(f"  TIF: {img.size}, {img.mode}")
        except Exception as e:
            print(f"  TIF: ❌ Error - {e}")
        
        # Check BOX
        if sample_box.exists():
            with open(sample_box, 'r', encoding='utf-8') as f:
                box_lines = f.readlines()
            print(f"  BOX: {len(box_lines)} characters")
            
            # Show first few lines
            for i, line in enumerate(box_lines[:3]):
                print(f"    {i+1}. {line.strip()}")
        else:
            print(f"  BOX: ❌ Missing")
    
    # Check required files
    required_files = ['thai_plate.font_properties', 'thai_plate.training_files.txt']
    for req_file in required_files:
        file_path = output_path / req_file
        if file_path.exists():
            print(f"✅ {req_file} exists")
        else:
            print(f"❌ {req_file} missing")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Convert dataset for Tesseract training')
    parser.add_argument('--input', type=str, default='final_dataset', 
                       help='Input dataset directory')
    parser.add_argument('--output', type=str, default='tesseract_data',
                       help='Output directory for Tesseract training')
    
    args = parser.parse_args()
    
    # Convert dataset
    convert_dataset_for_tesseract(args.input, args.output)
    
    # Verify conversion
    verify_conversion(args.output)
    
    print(f"\n🎯 Next steps:")
    print(f"1. cd {args.output}")
    print(f"2. Follow Tesseract training instructions")
    print(f"3. Train model: tesseract *.tif *.box box.train")
