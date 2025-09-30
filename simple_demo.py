#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create very simple bbox test for verification
"""

from generate_dataset import ThaiLicensePlateGenerator
from PIL import ImageDraw, ImageFont

def create_simple_demo():
    """Create a very simple demo for bbox verification"""
    
    print("Creating simple bbox verification...")
    
    # Create generator
    generator = ThaiLicensePlateGenerator('ThangLuang.ttf', 'simple_demo')
    
    # Very simple test case
    text = "กข12"
    size = (300, 80)
    
    # Generate with larger font for clarity
    img, char_boxes = generator.create_plate_image(text, font_size=36, image_size=size)
    
    # Draw bounding boxes
    draw = ImageDraw.Draw(img)
    colors = ['red', 'blue', 'green', 'orange']
    
    print(f'Text: "{text}"')
    print(f'Image size: {size}')
    print(f'Characters detected: {len(char_boxes)}')
    
    for i, box in enumerate(char_boxes):
        color = colors[i % len(colors)]
        bbox = box['bbox']
        
        # Draw thick bounding box
        draw.rectangle(bbox, outline=color, width=3)
        
        # Add character label
        char = box['char']
        draw.text((bbox[0], bbox[1] - 20), f'{char}', fill=color, 
                 font=ImageFont.load_default())
        
        print(f'  {i+1}. "{char}": ({bbox[0]}, {bbox[1]}) to ({bbox[2]}, {bbox[3]}) size: {box["width"]}x{box["height"]}')
    
    # Draw image border
    draw.rectangle([(0, 0), (size[0]-1, size[1]-1)], outline='black', width=2)
    
    # Save simple demo
    img.save('simple_demo_bbox.png')
    print(f'\nSaved: simple_demo_bbox.png')
    print('Please check if the colored rectangles align with the characters!')

if __name__ == "__main__":
    create_simple_demo()
