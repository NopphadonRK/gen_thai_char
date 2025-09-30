#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive bounding box accuracy testing system
"""

from PIL import Image, ImageDraw, ImageFont
from generate_dataset import ThaiLicensePlateGenerator
import numpy as np
import os

class BBoxTester:
    """Comprehensive bounding box testing system"""
    
    def __init__(self, font_path='ThangLuang.ttf'):
        self.font_path = font_path
        self.generator = ThaiLicensePlateGenerator(font_path, 'bbox_test')
        
    def create_test_grid(self):
        """Create a visual test grid showing multiple test cases"""
        
        test_cases = [
            ('กข12', 'Simple case'),
            ('1กข23', 'Leading number'),
            ('ผญ56', 'Complex Thai'),
            ('กข 12', 'With space'),
            ('ฌญ789', 'Difficult chars'),
            ('1ฮอ23', 'Mixed complex')
        ]
        
        # Create large canvas
        grid_width = 3
        grid_height = 2
        cell_width = 300
        cell_height = 150
        
        canvas_width = grid_width * cell_width
        canvas_height = grid_height * cell_height
        
        canvas = Image.new('RGB', (canvas_width, canvas_height), color='white')
        canvas_draw = ImageDraw.Draw(canvas)
        
        print("Creating comprehensive bbox test grid...")
        
        for i, (text, description) in enumerate(test_cases):
            row = i // grid_width
            col = i % grid_width
            
            cell_x = col * cell_width
            cell_y = row * cell_height
            
            print(f"  Test {i+1}: '{text}' - {description}")
            
            # Generate image with bboxes
            img, char_boxes = self.generator.create_plate_image(
                text, font_size=24, image_size=(cell_width-20, cell_height-40)
            )
            
            # Add bboxes to image
            draw = ImageDraw.Draw(img)
            colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown']
            
            for j, box in enumerate(char_boxes):
                color = colors[j % len(colors)]
                bbox = box['bbox']
                
                # Draw bbox
                draw.rectangle(bbox, outline=color, width=2)
                
                # Add character label
                char = box['char']
                draw.text((bbox[0], max(0, bbox[1]-15)), f'{char}', fill=color)
            
            # Draw cell border
            draw.rectangle([(0, 0), (img.size[0]-1, img.size[1]-1)], 
                          outline='black', width=1)
            
            # Paste into canvas
            canvas.paste(img, (cell_x + 10, cell_y + 20))
            
            # Add title
            canvas_draw.text((cell_x + 10, cell_y + 5), 
                           f"{i+1}. {text} - {description}", fill='black')
            
            # Add bbox count
            canvas_draw.text((cell_x + 10, cell_y + cell_height - 15), 
                           f"Boxes: {len(char_boxes)}", fill='gray')
        
        # Save test grid
        canvas.save('bbox_test_grid.png')
        print(f"\n✅ Test grid saved: bbox_test_grid.png")
        return test_cases
    
    def analyze_bbox_accuracy(self, text='กข1234'):
        """Analyze bbox accuracy for a specific text"""
        
        print(f"\n🔍 Analyzing bbox accuracy for: '{text}'")
        
        # Create image with large font for detailed analysis
        img, char_boxes = self.generator.create_plate_image(
            text, font_size=48, image_size=(600, 200)
        )
        
        # Analyze each character
        draw = ImageDraw.Draw(img)
        
        print(f"Image size: {img.size}")
        print(f"Characters detected: {len(char_boxes)}")
        print(f"Expected characters: {len([c for c in text if c != ' '])}")
        
        if len(char_boxes) != len([c for c in text if c != ' ']):
            print("❌ Character count mismatch!")
            return False
        
        # Check each bounding box
        colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown']
        analysis_results = []
        
        for i, box in enumerate(char_boxes):
            color = colors[i % len(colors)]
            bbox = box['bbox']
            char = box['char']
            
            # Draw bbox
            draw.rectangle(bbox, outline=color, width=3)
            
            # Add detailed labels
            draw.text((bbox[0], bbox[1]-25), f'{i+1}:{char}', fill=color)
            draw.text((bbox[0], bbox[3]+5), 
                     f'{box["width"]}x{box["height"]}', fill=color)
            
            # Analyze bbox properties
            char_analysis = {
                'char': char,
                'bbox': bbox,
                'width': box['width'],
                'height': box['height'],
                'area': box['width'] * box['height'],
                'aspect_ratio': box['width'] / box['height'] if box['height'] > 0 else 0
            }
            
            analysis_results.append(char_analysis)
            
            print(f"  {i+1}. '{char}': ({bbox[0]},{bbox[1]}) to ({bbox[2]},{bbox[3]})")
            print(f"      Size: {box['width']}x{box['height']} (area: {char_analysis['area']})")
            print(f"      Aspect ratio: {char_analysis['aspect_ratio']:.2f}")
        
        # Draw image border
        draw.rectangle([(0, 0), (img.size[0]-1, img.size[1]-1)], 
                      outline='black', width=3)
        
        # Add analysis title
        draw.text((10, 10), f"Bbox Analysis: '{text}'", fill='black')
        
        # Save analysis image
        filename = f'bbox_analysis_{text.replace(" ", "_")}.png'
        img.save(filename)
        print(f"\n📊 Analysis saved: {filename}")
        
        return analysis_results
    
    def check_bbox_coverage(self, text='กข1234'):
        """Check if bboxes actually cover the text pixels"""
        
        print(f"\n🎯 Checking pixel coverage for: '{text}'")
        
        # Create text image
        img, char_boxes = self.generator.create_plate_image(
            text, font_size=36, image_size=(400, 120)
        )
        
        # Convert to grayscale for analysis
        gray = img.convert('L')
        arr = np.array(gray)
        
        # Find all text pixels (non-white)
        text_pixels = np.where(arr < 250)
        text_pixel_coords = list(zip(text_pixels[1], text_pixels[0]))  # (x, y)
        
        print(f"Total text pixels found: {len(text_pixel_coords)}")
        
        # Check coverage for each bbox
        total_covered = 0
        
        for i, box in enumerate(char_boxes):
            bbox = box['bbox']
            char = box['char']
            
            # Count pixels inside this bbox
            covered_pixels = 0
            for px, py in text_pixel_coords:
                if bbox[0] <= px < bbox[2] and bbox[1] <= py < bbox[3]:
                    covered_pixels += 1
            
            coverage_percent = (covered_pixels / len(text_pixel_coords) * 100) if text_pixel_coords else 0
            total_covered += covered_pixels
            
            print(f"  {i+1}. '{char}': covers {covered_pixels} pixels ({coverage_percent:.1f}%)")
        
        total_coverage = (total_covered / len(text_pixel_coords) * 100) if text_pixel_coords else 0
        print(f"\nTotal coverage: {total_coverage:.1f}%")
        
        if total_coverage > 90:
            print("✅ Excellent coverage!")
        elif total_coverage > 70:
            print("⚠️  Good coverage, but could be better")
        else:
            print("❌ Poor coverage - bboxes not aligned properly")
        
        return total_coverage
    
    def run_comprehensive_test(self):
        """Run all tests"""
        
        print("🧪 Running Comprehensive Bounding Box Tests")
        print("=" * 60)
        
        # Test 1: Visual grid
        test_cases = self.create_test_grid()
        
        # Test 2: Detailed analysis
        for text, _ in test_cases[:3]:  # Test first 3 cases in detail
            self.analyze_bbox_accuracy(text)
            coverage = self.check_bbox_coverage(text)
            print(f"Coverage for '{text}': {coverage:.1f}%")
            print("-" * 40)
        
        print("\n🎯 Test Summary:")
        print("Files created:")
        print("  📁 bbox_test_grid.png - Visual comparison of all test cases")
        for text, _ in test_cases[:3]:
            filename = f'bbox_analysis_{text.replace(" ", "_")}.png'
            print(f"  📁 {filename} - Detailed analysis")
        
        print("\n👀 Please check these images to verify bbox accuracy!")
        print("Bounding boxes should:")
        print("  ✅ Tightly surround each character")
        print("  ✅ Not overlap unless characters actually touch")
        print("  ✅ Not leave gaps around characters")
        print("  ✅ Have reasonable aspect ratios")

if __name__ == "__main__":
    tester = BBoxTester()
    tester.run_comprehensive_test()
