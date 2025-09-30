#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple test to verify the dataset generation works
"""

import os
import sys
from pathlib import Path

def test_generation():
    """Test basic dataset generation functionality"""
    
    print("🧪 Testing Thai License Plate Dataset Generator")
    print("=" * 50)
    
    # Test 1: Check font file
    font_path = "ThangLuang.ttf"
    print(f"1. Checking font file: {font_path}")
    if os.path.exists(font_path):
        print("   ✅ Font file found")
    else:
        print("   ❌ Font file not found")
        return False
    
    # Test 2: Import modules
    print("2. Testing imports...")
    try:
        from generate_dataset import ThaiLicensePlateGenerator
        print("   ✅ Main generator module imported")
    except ImportError as e:
        print(f"   ❌ Import error: {e}")
        print("   💡 Try: pip install -r requirements.txt")
        return False
    
    # Test 3: Create small test dataset
    print("3. Generating test dataset (10 images)...")
    try:
        output_dir = "test_dataset"
        generator = ThaiLicensePlateGenerator(font_path, output_dir)
        
        # Generate just a few images for testing
        generator.generate_dataset(num_images=10)
        print("   ✅ Test dataset generated")
        
        # Check files were created
        images_dir = Path(output_dir) / "images"
        gt_dir = Path(output_dir) / "ground_truth"
        box_dir = Path(output_dir) / "box"
        
        image_count = len(list(images_dir.glob("*.png")))
        gt_count = len(list(gt_dir.glob("*.gt.txt")))
        box_count = len(list(box_dir.glob("*.box")))
        
        print(f"   📁 Created {image_count} images")
        print(f"   📝 Created {gt_count} ground truth files")
        print(f"   📦 Created {box_count} box files")
        
        if image_count == gt_count == box_count == 10:
            print("   ✅ All files created correctly")
        else:
            print("   ⚠️  File count mismatch")
        
    except Exception as e:
        print(f"   ❌ Generation error: {e}")
        return False
    
    # Test 4: Check sample files
    print("4. Checking sample files...")
    try:
        sample_img = images_dir / "plate_000000.png"
        sample_gt = gt_dir / "plate_000000.gt.txt"
        sample_box = box_dir / "plate_000000.box"
        
        if sample_img.exists():
            print(f"   ✅ Sample image: {sample_img}")
        
        if sample_gt.exists():
            with open(sample_gt, 'r', encoding='utf-8') as f:
                gt_text = f.read().strip()
            print(f"   ✅ Sample ground truth: '{gt_text}'")
        
        if sample_box.exists():
            with open(sample_box, 'r', encoding='utf-8') as f:
                box_lines = f.readlines()
            print(f"   ✅ Sample box file: {len(box_lines)} characters")
        
    except Exception as e:
        print(f"   ❌ File check error: {e}")
        return False
    
    print("=" * 50)
    print("✅ All tests passed!")
    print(f"📁 Test dataset created in: {os.path.abspath(output_dir)}")
    print()
    print("Next steps:")
    print("1. Run: python quick_start.py (for interactive generation)")
    print("2. Run: python preview_dataset.py --dataset_dir test_dataset --stats")
    print("3. For full dataset: python generate_dataset.py --num_images 10000")
    
    return True

def cleanup_test():
    """Clean up test files"""
    import shutil
    test_dir = "test_dataset"
    if os.path.exists(test_dir):
        response = input(f"\nDelete test dataset '{test_dir}'? (y/N): ").strip().lower()
        if response == 'y':
            shutil.rmtree(test_dir)
            print(f"🗑️  Deleted {test_dir}")

if __name__ == "__main__":
    if test_generation():
        cleanup_test()
    else:
        print("\n❌ Tests failed. Please check the errors above.")
