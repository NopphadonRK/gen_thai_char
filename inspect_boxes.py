#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Detailed inspection of bounding boxes and text positioning
"""

from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os

def inspect_bounding_boxes(dataset_dir="dataset_small", num_images=5):
    """Inspect bounding boxes accuracy"""
    
    print(f"Inspecting bounding boxes in {dataset_dir}...")
    print("=" * 60)
    
    for i in range(num_images):
        img_path = f'{dataset_dir}/images/plate_{i:06d}.png'
        gt_path = f'{dataset_dir}/ground_truth/plate_{i:06d}.gt.txt'
        box_path = f'{dataset_dir}/box/plate_{i:06d}.box'
        
        if not all(os.path.exists(p) for p in [img_path, gt_path, box_path]):
            print(f"❌ Missing files for image {i}")
            continue
            
        # Load image and data
        img = Image.open(img_path)
        
        with open(gt_path, 'r', encoding='utf-8') as f:
            gt_text = f.read().strip()
            
        with open(box_path, 'r', encoding='utf-8') as f:
            box_lines = f.readlines()
        
        print(f"\nImage {i}: {img.size}")
        print(f"Ground truth: '{gt_text}'")
        print(f"Box file has {len(box_lines)} lines")
        
        # Parse box file
        boxes = []
        for line in box_lines:
            parts = line.strip().split()
            if len(parts) >= 5:
                char = parts[0]
                left, bottom, right, top = map(int, parts[1:5])
                boxes.append({
                    'char': char,
                    'left': left,
                    'bottom': bottom,
                    'right': right,
                    'top': top
                })
        
        print(f"Parsed {len(boxes)} character boxes:")
        
        # Check each box
        problems = []
        for j, box in enumerate(boxes):
            char = box['char']
            left, bottom, right, top = box['left'], box['bottom'], box['right'], box['top']
            
            # Convert from Tesseract coordinates (bottom-left origin) to PIL (top-left)
            pil_top = img.size[1] - top
            pil_bottom = img.size[1] - bottom
            
            width = right - left
            height = top - bottom
            
            print(f"  {j+1}. '{char}': ({left},{bottom},{right},{top}) -> PIL:({left},{pil_top},{right},{pil_bottom}) size:{width}x{height}")
            
            # Check if box is within image bounds
            if left < 0 or right > img.size[0] or bottom < 0 or top > img.size[1]:
                problems.append(f"Box {j+1} ('{char}') is outside image bounds")
            
            # Check if box has reasonable size
            if width <= 0 or height <= 0:
                problems.append(f"Box {j+1} ('{char}') has invalid size: {width}x{height}")
            
            # Check if box is too small or too large
            if width < 5 or height < 5:
                problems.append(f"Box {j+1} ('{char}') is too small: {width}x{height}")
            elif width > img.size[0] * 0.8 or height > img.size[1] * 0.8:
                problems.append(f"Box {j+1} ('{char}') is too large: {width}x{height}")
        
        if problems:
            print("⚠️  PROBLEMS FOUND:")
            for problem in problems:
                print(f"    - {problem}")
        else:
            print("✅ Bounding boxes look reasonable")
        
        # Check overall text coverage
        gray = img.convert('L')
        arr = np.array(gray)
        non_white = np.sum(arr < 250)
        coverage = (non_white / arr.size) * 100
        
        if coverage > 50:
            print(f"⚠️  High text coverage: {coverage:.2f}% (possible overflow)")
        elif coverage < 1:
            print(f"⚠️  Very low text coverage: {coverage:.2f}% (text may be missing)")
        else:
            print(f"✅ Text coverage: {coverage:.2f}%")

def create_debug_overlay(dataset_dir="dataset_small", image_idx=0):
    """Create image with bounding box overlay for debugging"""
    
    img_path = f'{dataset_dir}/images/plate_{image_idx:06d}.png'
    box_path = f'{dataset_dir}/box/plate_{image_idx:06d}.box'
    
    if not os.path.exists(img_path) or not os.path.exists(box_path):
        print(f"❌ Files not found for image {image_idx}")
        return
    
    # Load image
    img = Image.open(img_path).copy()
    draw = ImageDraw.Draw(img)
    
    # Load boxes
    with open(box_path, 'r', encoding='utf-8') as f:
        box_lines = f.readlines()
    
    # Draw each bounding box
    colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray']
    
    for i, line in enumerate(box_lines):
        parts = line.strip().split()
        if len(parts) >= 5:
            char = parts[0]
            left, bottom, right, top = map(int, parts[1:5])
            
            # Convert from Tesseract coordinates to PIL coordinates
            pil_top = img.size[1] - top
            pil_bottom = img.size[1] - bottom
            
            # Draw bounding box
            color = colors[i % len(colors)]
            draw.rectangle([left, pil_top, right, pil_bottom], outline=color, width=2)
            
            # Add label
            draw.text((left, pil_top-15), f"{i+1}:{char}", fill=color)
    
    # Draw image border
    draw.rectangle([(0, 0), (img.size[0]-1, img.size[1]-1)], outline='black', width=3)
    
    # Save debug image
    debug_path = f'debug_images/bbox_debug_{image_idx}.png'
    os.makedirs('debug_images', exist_ok=True)
    img.save(debug_path)
    
    print(f"Debug overlay saved: {debug_path}")

if __name__ == "__main__":
    import sys
    dataset_dir = sys.argv[1] if len(sys.argv) > 1 else "dataset_small"
    num_images = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    
    inspect_bounding_boxes(dataset_dir, num_images)
    
    print("\n" + "="*60)
    print("Creating debug overlays...")
    
    for i in range(3):
        create_debug_overlay(dataset_dir, i)
