#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate and visually verify sample images
"""

from PIL import Image, ImageDraw, ImageFont
import os
from generate_dataset import ThaiLicensePlateGenerator

def create_visual_samples():
    """Create sample images for visual verification"""
    
    print("Creating visual samples...")
    
    font_path = 'ThangLuang.ttf'
    generator = ThaiLicensePlateGenerator(font_path, 'visual_samples')
    
    # Test various scenarios
    test_cases = [
        'กข1234',     # Normal case
        '1กข2345',    # Leading number
        'กข 1234',    # With space
        '1กข 2345',   # Leading number with space
        'สวย9876',    # Long Thai characters
        'ฌญ5432',     # Complex Thai characters
        'แม็น8888',   # Thai with special chars
        '9ฮอ1111'     # Edge case
    ]
    
    for i, text in enumerate(test_cases):
        print(f"Creating sample {i+1}: '{text}'")
        
        # Create image
        img, char_boxes = generator.create_plate_image(
            text, 
            font_size=48, 
            image_size=(450, 120)
        )
        
        # Add visual indicators
        draw = ImageDraw.Draw(img)
        
        # Draw character bounding boxes
        for box in char_boxes:
            bbox = box['bbox']
            draw.rectangle(bbox, outline='red', width=1)
        
        # Draw image border
        draw.rectangle([(0, 0), (img.size[0]-1, img.size[1]-1)], outline='blue', width=2)
        
        # Save image
        img_path = f'visual_samples/sample_{i+1}_{text.replace(" ", "_")}.png'
        img.save(img_path)
        
        # Save ground truth
        gt_path = f'visual_samples/sample_{i+1}.gt.txt'
        with open(gt_path, 'w', encoding='utf-8') as f:
            f.write(text.replace(' ', ''))  # Remove spaces for OCR
        
        print(f"  Saved: {img_path}")
        print(f"  Characters: {len(char_boxes)}")

def verify_coverage():
    """Check text coverage in sample images"""
    
    print("\nVerifying text coverage...")
    
    import numpy as np
    
    for i in range(1, 9):
        img_path = f'visual_samples/sample_{i}.png' if i > 8 else None
        
        # Find the actual file
        sample_files = [f for f in os.listdir('visual_samples') if f.startswith(f'sample_{i}_') and f.endswith('.png')]
        if sample_files:
            img_path = f'visual_samples/{sample_files[0]}'
        
        if img_path and os.path.exists(img_path):
            img = Image.open(img_path)
            gray = img.convert('L')
            arr = np.array(gray)
            
            # Count text pixels (non-white, excluding borders)
            # Exclude border pixels (blue=255 in grayscale)
            inner_region = arr[2:-2, 2:-2]  # Exclude 2px border
            non_white = np.sum(inner_region < 250)
            total = inner_region.size
            coverage = (non_white / total) * 100
            
            print(f"Sample {i}: {coverage:.2f}% text coverage")

if __name__ == "__main__":
    create_visual_samples()
    verify_coverage()
