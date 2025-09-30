#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate clear bounding box demonstration images
"""

from generate_dataset import ThaiLicensePlateGenerator
from PIL import ImageDraw, ImageFont
import os

def create_bbox_demo():
    """Create demonstration images showing bounding boxes"""
    
    print("Creating bounding box demonstration images...")
    
    # Create a generator
    generator = ThaiLicensePlateGenerator('ThangLuang.ttf', 'demo')
    
    # Test cases that match typical license plates
    test_cases = [
        ('กข1234', (450, 120), 'Standard format'),
        ('1กข2345', (500, 140), 'Leading number format'), 
        ('ผญ5432', (400, 110), 'Complex Thai characters'),
        ('กข 1234', (450, 120), 'Format with space')
    ]
    
    os.makedirs('demo_bbox', exist_ok=True)
    
    for i, (text, size, description) in enumerate(test_cases):
        print(f'\nCreating demo {i+1}: "{text}" - {description}')
        print(f'Image size: {size}')
        
        # Generate image with bounding boxes
        img, char_boxes = generator.create_plate_image(text, font_size=28, image_size=size)
        
        # Draw bounding boxes
        draw = ImageDraw.Draw(img)
        colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'cyan']
        
        print(f'Characters detected: {len(char_boxes)}')
        
        for j, box in enumerate(char_boxes):
            color = colors[j % len(colors)]
            bbox = box['bbox']
            
            # Draw bounding box
            draw.rectangle(bbox, outline=color, width=2)
            
            # Add character label above the box
            char = box['char']
            label_x = bbox[0]
            label_y = max(5, bbox[1] - 18)
            
            try:
                font = ImageFont.truetype('ThangLuang.ttf', 12)
            except:
                font = ImageFont.load_default()
                
            draw.text((label_x, label_y), f'{j+1}:{char}', fill=color, font=font)
            
            # Print character details
            print(f'  {j+1}. "{char}": position({box["x"]},{box["y"]}) size({box["width"]}x{box["height"]})')
        
        # Draw image border
        draw.rectangle([(0, 0), (size[0]-1, size[1]-1)], outline='black', width=3)
        
        # Add title at top
        try:
            title_font = ImageFont.truetype('ThangLuang.ttf', 14)
        except:
            title_font = ImageFont.load_default()
            
        draw.text((10, 10), f'Demo {i+1}: "{text}"', fill='black', font=title_font)
        draw.text((10, 25), description, fill='gray', font=title_font)
        
        # Save image
        filename = f'demo_bbox/demo_{i+1}_{text.replace(" ", "_")}.png'
        img.save(filename)
        
        print(f'Saved: {filename}')
    
    print(f'\n✅ Demo bounding box images created in demo_bbox/ folder')
    
    # List created files
    files = [f for f in os.listdir('demo_bbox') if f.endswith('.png')]
    print(f'\nFiles created:')
    for f in sorted(files):
        print(f'  📁 {f}')
    
    return files

if __name__ == "__main__":
    create_bbox_demo()
