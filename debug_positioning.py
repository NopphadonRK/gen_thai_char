#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug script to identify and fix text positioning issues
"""

from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os

def test_text_positioning():
    """Test text positioning with various scenarios"""
    
    font_path = 'ThangLuang.ttf'
    test_texts = ['กข1234', '1กข2345', 'กข 1234', 'สวย9876', 'ฌญ5432']
    image_sizes = [(400, 110), (450, 120), (500, 140)]
    font_sizes = [48, 56, 64, 72, 80]
    
    print("Testing text positioning...")
    print("=" * 60)
    
    problems = []
    
    for text in test_texts:
        for img_size in image_sizes:
            for font_size in font_sizes:
                result = test_single_image(text, img_size, font_size, font_path)
                if not result['fits']:
                    problems.append(result)
    
    if problems:
        print(f"\n❌ Found {len(problems)} problematic combinations:")
        for prob in problems:
            print(f"  Text: '{prob['text']}', Size: {prob['img_size']}, Font: {prob['font_size']}")
            print(f"     Text dims: {prob['text_dims']}, Position: {prob['position']}")
    else:
        print("✅ All combinations should work properly")

def test_single_image(text, img_size, font_size, font_path):
    """Test a single image configuration"""
    
    img = Image.new('RGB', img_size, color='white')
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype(font_path, font_size)
    except:
        font = ImageFont.load_default()
    
    # Get text dimensions
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Add padding
    padding_x = 20
    padding_y = 10
    
    # Check if we need to adjust font size
    max_width = img_size[0] - (2 * padding_x)
    max_height = img_size[1] - (2 * padding_y)
    
    adjusted_font_size = font_size
    while text_width > max_width or text_height > max_height:
        adjusted_font_size = int(adjusted_font_size * 0.9)
        if adjusted_font_size < 20:
            break
        try:
            font = ImageFont.truetype(font_path, adjusted_font_size)
        except:
            font = ImageFont.load_default()
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    
    # Calculate position
    x = (img_size[0] - text_width) // 2
    y = (img_size[1] - text_height) // 2
    
    # Ensure within bounds
    x = max(padding_x, min(x, img_size[0] - text_width - padding_x))
    y = max(padding_y, min(y, img_size[1] - text_height - padding_y))
    
    # Check if text fits
    fits = (x >= 0 and y >= 0 and 
            x + text_width <= img_size[0] and 
            y + text_height <= img_size[1])
    
    return {
        'text': text,
        'img_size': img_size,
        'font_size': font_size,
        'adjusted_font_size': adjusted_font_size,
        'text_dims': (text_width, text_height),
        'position': (x, y),
        'fits': fits
    }

def create_test_images():
    """Create a few test images to verify visually"""
    
    print("\nCreating test images...")
    
    font_path = 'ThangLuang.ttf'
    test_cases = [
        ('กข1234', (450, 120), 64),
        ('1กข2345', (400, 110), 56),
        ('สวย 9876', (500, 140), 72),
        ('ฌญ5432', (450, 120), 48)
    ]
    
    os.makedirs('debug_images', exist_ok=True)
    
    for i, (text, img_size, font_size) in enumerate(test_cases):
        img = Image.new('RGB', img_size, color='white')
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype(font_path, font_size)
        except:
            font = ImageFont.load_default()
        
        # Get text dimensions
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Calculate position with padding
        padding_x = 20
        padding_y = 10
        x = (img_size[0] - text_width) // 2
        y = (img_size[1] - text_height) // 2
        
        # Ensure within bounds
        x = max(padding_x, min(x, img_size[0] - text_width - padding_x))
        y = max(padding_y, min(y, img_size[1] - text_height - padding_y))
        
        # Draw text
        draw.text((x, y), text, font=font, fill='black')
        
        # Draw border for reference
        draw.rectangle([(0, 0), (img_size[0]-1, img_size[1]-1)], outline='red', width=2)
        
        # Draw text bounding box
        text_bbox = (x, y, x + text_width, y + text_height)
        draw.rectangle(text_bbox, outline='blue', width=1)
        
        # Save image
        img_path = f'debug_images/test_{i}_{text.replace(" ", "_")}.png'
        img.save(img_path)
        
        print(f"Saved: {img_path}")
        print(f"  Text: '{text}' at ({x}, {y})")
        print(f"  Dimensions: {text_width}x{text_height} in {img_size}")
        
        # Check coverage
        gray = img.convert('L')
        arr = np.array(gray)
        non_white = np.sum(arr < 250)
        coverage = (non_white / arr.size) * 100
        print(f"  Coverage: {coverage:.2f}%")
        print()

if __name__ == "__main__":
    test_text_positioning()
    create_test_images()
    print("\nCheck the debug_images/ folder to see the test results visually")
