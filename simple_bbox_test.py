#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple test to verify bounding box accuracy
"""

from PIL import Image, ImageDraw, ImageFont
import numpy as np

def test_bbox_simple():
    """Create a simple test case"""
    
    # Create a simple test image
    img = Image.new('RGB', (400, 100), color='white')
    draw = ImageDraw.Draw(img)
    
    # Load font
    try:
        font = ImageFont.truetype('ThangLuang.ttf', 24)
    except:
        font = ImageFont.load_default()
    
    text = "กข12"
    
    # Draw text at known position
    text_x, text_y = 50, 30
    draw.text((text_x, text_y), text, font=font, fill='black')
    
    # Get individual character positions manually
    chars = []
    
    for i, char in enumerate(text):
        # Get the substring from start to current character
        text_before = text[:i]
        
        # Calculate character's X position
        if text_before:
            before_width = draw.textlength(text_before, font=font)
            char_x = text_x + before_width
        else:
            char_x = text_x
        
        # Get character width
        char_width = draw.textlength(char, font=font)
        
        # Get ACTUAL character height and offset
        char_bbox_test = draw.textbbox((0, 0), char, font=font)
        char_height = char_bbox_test[3] - char_bbox_test[1]
        char_top_offset = -char_bbox_test[1]  # Offset from baseline to character top
        
        # Calculate actual Y position
        char_y = text_y + char_top_offset
        
        # Store character info with actual dimensions
        chars.append({
            'char': char,
            'x': int(char_x),
            'y': int(char_y),
            'width': int(char_width),
            'height': int(char_height),
            'right': int(char_x + char_width),
            'bottom': int(char_y + char_height)
        })
    
    # Draw bounding boxes
    colors = ['red', 'blue', 'green', 'orange']
    for i, char_info in enumerate(chars):
        color = colors[i % len(colors)]
        bbox = (char_info['x'], char_info['y'], char_info['right'], char_info['bottom'])
        draw.rectangle(bbox, outline=color, width=2)
        
        # Add label
        draw.text((char_info['x'], char_info['y'] - 15), 
                 f"{char_info['char']}", fill=color)
    
    # Save test image
    img.save('simple_bbox_test.png')
    
    # Print debug info
    print("Simple bbox test created: simple_bbox_test.png")
    print(f"Text: '{text}' at position ({text_x}, {text_y})")
    print("Using actual character dimensions (not font metrics)")
    print("\nCharacter details:")
    for i, char_info in enumerate(chars):
        print(f"  {i+1}. '{char_info['char']}': ({char_info['x']}, {char_info['y']}) to ({char_info['right']}, {char_info['bottom']}) size: {char_info['width']}x{char_info['height']}")
    
    # Verify text is actually rendered
    gray = img.convert('L')
    arr = np.array(gray)
    text_pixels = np.sum(arr < 250)
    total_pixels = arr.size
    coverage = (text_pixels / total_pixels) * 100
    print(f"\nText coverage: {coverage:.2f}%")
    
    if coverage < 0.1:
        print("⚠️  Very little text rendered - check font loading")
    elif coverage > 20:
        print("⚠️  Too much text coverage - possible overflow")
    else:
        print("✅ Text coverage looks reasonable")

if __name__ == "__main__":
    test_bbox_simple()
