#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick image inspection script
"""

from PIL import Image
import numpy as np
import os

def check_images(dataset_dir="test_dataset", num_images=5):
    """Check if text is visible in generated images"""
    
    print(f"Checking images in {dataset_dir}...")
    print("=" * 50)
    
    for i in range(num_images):
        img_path = f'{dataset_dir}/images/plate_{i:06d}.png'
        gt_path = f'{dataset_dir}/ground_truth/plate_{i:06d}.gt.txt'
        
        if not os.path.exists(img_path) or not os.path.exists(gt_path):
            continue
            
        # Load image and ground truth
        img = Image.open(img_path)
        with open(gt_path, 'r', encoding='utf-8') as f:
            text = f.read().strip()
        
        print(f"Image {i}: {img.size}")
        print(f"Text: '{text}'")
        
        # Convert to grayscale and analyze
        gray = img.convert('L')
        arr = np.array(gray)
        
        # Count non-white pixels (text)
        non_white_pixels = np.sum(arr < 250)
        total_pixels = arr.size
        text_coverage = (non_white_pixels / total_pixels) * 100
        
        print(f"Text coverage: {text_coverage:.2f}%")
        print(f"Pixel range: {arr.min()} - {arr.max()}")
        
        # Check if text is completely invisible
        if text_coverage < 0.1:
            print("⚠️  WARNING: Very little or no text visible!")
        elif text_coverage < 1.0:
            print("⚠️  WARNING: Text may be too small or cut off!")
        else:
            print("✅ Text appears to be visible")
        
        print("-" * 30)

if __name__ == "__main__":
    import sys
    dataset_dir = sys.argv[1] if len(sys.argv) > 1 else "test_dataset"
    num_images = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    check_images(dataset_dir, num_images)
