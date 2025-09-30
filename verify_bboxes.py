#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create clear bounding box visualization for verification
"""

from PIL import Image, ImageDraw, ImageFont
import os
from generate_dataset import ThaiLicensePlateGenerator

def create_bbox_verification():
    """Create images specifically for bounding box verification"""
    
    print("Creating bounding box verification images...")
    
    font_path = 'ThangLuang.ttf'
    generator = ThaiLicensePlateGenerator(font_path, 'bbox_verification')
    
    test_texts = [
        'กข1234',     # Simple case
        '1กข2345',    # Leading number
        'กข 1234',    # With space
        'ผญ5432'      # Complex characters like in your image
    ]
    
    os.makedirs('bbox_verification', exist_ok=True)
    
    for i, text in enumerate(test_texts):
        print(f"Creating verification image {i+1}: '{text}'")
        
        # Create image with larger size for better visibility
        img, char_boxes = generator.create_plate_image(
            text, 
            font_size=32,  # Larger font for verification
            image_size=(600, 150)  # Larger image
        )
        
        # Create visualization
        draw = ImageDraw.Draw(img)
        
        # Draw character bounding boxes with different colors
        colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink']
        
        for j, box in enumerate(char_boxes):
            bbox = box['bbox']
            color = colors[j % len(colors)]
            
            # Draw bounding box
            draw.rectangle(bbox, outline=color, width=2)
            
            # Add character label above the box
            char = box['char']
            label_x = bbox[0]
            label_y = bbox[1] - 20
            draw.text((label_x, label_y), f"{j+1}:{char}", fill=color, 
                     font=ImageFont.load_default())
        
        # Draw image border
        draw.rectangle([(0, 0), (img.size[0]-1, img.size[1]-1)], outline='black', width=3)
        
        # Add title
        title = f"BBox Verification: '{text}'"
        draw.text((10, 10), title, fill='black', font=ImageFont.load_default())
        
        # Save image
        img_path = f'bbox_verification/verify_{i+1}_{text.replace(" ", "_")}.png'
        img.save(img_path)
        
        # Save detailed info
        info_path = f'bbox_verification/verify_{i+1}_info.txt'
        with open(info_path, 'w', encoding='utf-8') as f:
            f.write(f"Text: '{text}'\n")
            f.write(f"Image size: {img.size}\n")
            f.write(f"Number of characters: {len(char_boxes)}\n\n")
            
            for j, box in enumerate(char_boxes):
                f.write(f"Character {j+1}: '{box['char']}'\n")
                f.write(f"  Position: ({box['x']}, {box['y']})\n")
                f.write(f"  Size: {box['width']} x {box['height']}\n")
                f.write(f"  BBox: {box['bbox']}\n\n")
        
        print(f"  Saved: {img_path}")
        print(f"  Info: {info_path}")
        print(f"  Characters detected: {len(char_boxes)}")

def check_bbox_accuracy():
    """Check if bounding boxes make sense mathematically"""
    
    print("\nChecking bounding box accuracy...")
    
    for i in range(1, 5):
        info_path = f'bbox_verification/verify_{i}_info.txt'
        if os.path.exists(info_path):
            with open(info_path, 'r', encoding='utf-8') as f:
                content = f.read()
                print(f"\n--- Verification {i} ---")
                lines = content.split('\n')
                for line in lines[:6]:  # First few lines
                    print(line)

if __name__ == "__main__":
    create_bbox_verification()
    check_bbox_accuracy()
