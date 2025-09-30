#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Thai License Plate Dataset Generator for Tesseract OCR Training
Generates synthetic license plate images with various patterns
"""

import os
import random
import string
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import cv2
from typing import List, Tuple, Dict
import argparse

class ThaiLicensePlateGenerator:
    """Generator for Thai license plate dataset"""
    
    def __init__(self, font_path: str, output_dir: str):
        self.font_path = font_path
        self.output_dir = output_dir
        
        # Thai characters used in license plates
        self.thai_chars = [
            'ก', 'ข', 'ค', 'ง', 'จ', 'ฉ', 'ช', 'ซ', 'ฌ', 'ญ', 
            'ด', 'ต', 'ถ', 'ท', 'ธ', 'น', 'บ', 'ป', 'ผ', 'ฝ', 
            'พ', 'ฟ', 'ภ', 'ม', 'ย', 'ร', 'ล', 'ว', 'ศ', 'ษ', 
            'ส', 'ห', 'ฬ', 'อ', 'ฮ'
        ]
        
        # Numbers
        self.numbers = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
        
        # License plate patterns
        self.patterns = [
            'ccnnnn',    # กข1234 (40%)
            'nccnnnn',   # 1กข2345 (40%)
            'cc nnnn',   # กข 1234 (10%)
            'ncc nnnn'   # 1กข 2345 (10%)
        ]
        
        self.pattern_weights = [0.4, 0.4, 0.1, 0.1]
        
        # Create output directories
        self.setup_directories()
        
    def setup_directories(self):
        """Create necessary output directories"""
        dirs = ['images', 'ground_truth', 'box', 'train_data']
        for dir_name in dirs:
            dir_path = os.path.join(self.output_dir, dir_name)
            os.makedirs(dir_path, exist_ok=True)
    
    def generate_plate_text(self) -> str:
        """Generate random license plate text based on patterns"""
        pattern = random.choices(self.patterns, weights=self.pattern_weights)[0]
        
        result = ""
        for char in pattern:
            if char == 'c':  # Thai character
                result += random.choice(self.thai_chars)
            elif char == 'n':  # Number
                result += random.choice(self.numbers)
            else:  # Space or other characters
                result += char
                
        return result
    
    def create_plate_image(self, text: str, font_size: int = 24, 
                          image_size: Tuple[int, int] = (450, 120)) -> Tuple[Image.Image, List[Dict]]:
        """Create license plate image with bounding box information"""
        
        # Create image with white background
        img = Image.new('RGB', image_size, color='white')
        draw = ImageDraw.Draw(img)
        
        # Very conservative padding to prevent overflow
        padding_x = 55  # Adjusted padding
        padding_y = 30  # Adjusted padding
        
        # Calculate available space
        max_width = image_size[0] - (2 * padding_x)
        max_height = image_size[1] - (2 * padding_y)
        
        # Start with a very conservative font size
        adjusted_font_size = min(font_size, 24)  # Cap at 24
        
        # Load font and measure text
        best_font = None
        best_width = 0
        best_height = 0
        
        # Try different font sizes to find the best fit
        for test_size in range(adjusted_font_size, 8, -1):  # Step down by 1, minimum 8
            try:
                test_font = ImageFont.truetype(self.font_path, test_size)
            except:
                test_font = ImageFont.load_default()
            
            # Measure text with this font size
            bbox = draw.textbbox((0, 0), text, font=test_font)
            width = bbox[2] - bbox[0]
            height = bbox[3] - bbox[1]
            
            # Check if this size fits very comfortably (with 30% margin)
            if width <= max_width * 0.7 and height <= max_height * 0.7:
                best_font = test_font
                best_width = width
                best_height = height
                adjusted_font_size = test_size
                break
        
        # If no good size found, use minimum
        if best_font is None:
            adjusted_font_size = 8
            try:
                best_font = ImageFont.truetype(self.font_path, adjusted_font_size)
            except:
                best_font = ImageFont.load_default()
            
            bbox = draw.textbbox((0, 0), text, font=best_font)
            best_width = bbox[2] - bbox[0]
            best_height = bbox[3] - bbox[1]
        
        # Final check - if still too big, skip this image
        if best_width > max_width or best_height > max_height:
            print(f"Warning: Text '{text}' too large even at minimum size")
            # Return a blank image with empty boxes
            return img, []
        
        # Calculate position (centered)
        x = (image_size[0] - best_width) // 2
        y = (image_size[1] - best_height) // 2
        
        # Ensure text is well within bounds
        x = max(padding_x, min(x, image_size[0] - padding_x - best_width))
        y = max(padding_y, min(y, image_size[1] - padding_y - best_height))
        
        # Final verification before drawing
        if (x + best_width > image_size[0] - padding_x or 
            y + best_height > image_size[1] - padding_y):
            print(f"Warning: Text '{text}' would overflow, skipping")
            return img, []
        
        # Draw text
        draw.text((x, y), text, font=best_font, fill='black')
        
        # Verify text coverage after drawing
        temp_gray = img.convert('L')
        temp_arr = np.array(temp_gray)
        text_pixels = np.sum(temp_arr < 250)
        total_pixels = temp_arr.size
        coverage = (text_pixels / total_pixels) * 100
        
        # If coverage is too high, the text likely overflowed
        if coverage > 10:  # More than 10% seems suspicious
            print(f"Warning: High text coverage {coverage:.1f}% for '{text}', using smaller font")
            # Try with an even smaller font
            smaller_size = max(8, adjusted_font_size - 4)
            try:
                smaller_font = ImageFont.truetype(self.font_path, smaller_size)
            except:
                smaller_font = ImageFont.load_default()
            
            # Clear and redraw
            img = Image.new('RGB', image_size, color='white')
            draw = ImageDraw.Draw(img)
            
            # Re-measure with smaller font
            bbox = draw.textbbox((0, 0), text, font=smaller_font)
            width = bbox[2] - bbox[0]
            height = bbox[3] - bbox[1]
            
            # Recalculate position
            x = max(padding_x, (image_size[0] - width) // 2)
            y = max(padding_y, (image_size[1] - height) // 2)
            
            # Draw with smaller font
            draw.text((x, y), text, font=smaller_font, fill='black')
            best_font = smaller_font  # Update for bounding box calculation
        
        # Generate bounding boxes for each character with EXACT positioning
        char_boxes = []
        
        # Measure the entire text to get the baseline
        full_bbox = draw.textbbox((x, y), text, font=best_font)
        text_baseline_y = y
        
        # Process each character using cumulative positioning
        cumulative_x = x
        
        for i, char in enumerate(text):
            if char == ' ':
                # Handle space - add space width
                space_width = draw.textlength(' ', font=best_font)
                cumulative_x += space_width
                continue
            
            # Get character width
            char_width = draw.textlength(char, font=best_font)
            
            # Get character bounding box at its actual position
            char_bbox = draw.textbbox((cumulative_x, text_baseline_y), char, font=best_font)
            
            # Extract actual bounds (PIL gives us absolute coordinates)
            char_left = char_bbox[0]
            char_top = char_bbox[1] 
            char_right = char_bbox[2]
            char_bottom = char_bbox[3]
            
            char_width_actual = char_right - char_left
            char_height_actual = char_bottom - char_top
            
            # Ensure character box is within image bounds and has valid size
            if (char_left >= 0 and char_right <= image_size[0] and
                char_top >= 0 and char_bottom <= image_size[1] and
                char_width_actual > 0 and char_height_actual > 0):
                
                # Store bounding box info with EXACT coordinates from PIL
                char_boxes.append({
                    'char': char,
                    'x': int(char_left),
                    'y': int(char_top),
                    'width': int(char_width_actual),
                    'height': int(char_height_actual),
                    'bbox': (int(char_left), int(char_top), int(char_right), int(char_bottom))
                })
            
            # Move to next character position
            cumulative_x += char_width
        
        return img, char_boxes
    
    def apply_augmentations(self, img: Image.Image) -> Image.Image:
        """Apply various augmentations to make data more realistic"""
        
        # Temporarily disable most augmentations to debug frame issues
        # Convert to numpy array for OpenCV operations
        img_array = np.array(img)
        
        # Very minimal rotation only (-2 to 2 degrees)
        if random.random() < 0.3:  # Reduced probability
            angle = random.uniform(-2, 2)  # Smaller angle
            rows, cols = img_array.shape[:2]
            rotation_matrix = cv2.getRotationMatrix2D((cols/2, rows/2), angle, 1)
            img_array = cv2.warpAffine(img_array, rotation_matrix, (cols, rows), 
                                     borderValue=(255, 255, 255))
        
        # Convert back to PIL
        img = Image.fromarray(img_array)
        
        # Very light blur only
        if random.random() < 0.1:  # Much reduced
            blur_radius = random.uniform(0.3, 0.8)  # Smaller blur
            img = img.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        
        # Minimal brightness adjustment
        if random.random() < 0.3:  # Reduced
            enhancer = ImageEnhance.Brightness(img)
            factor = random.uniform(0.85, 1.15)  # Smaller range
            img = enhancer.enhance(factor)
        
        # Minimal contrast adjustment
        if random.random() < 0.3:  # Reduced
            enhancer = ImageEnhance.Contrast(img)
            factor = random.uniform(0.9, 1.1)  # Smaller range
            img = enhancer.enhance(factor)
        
        # Very light noise
        if random.random() < 0.1:  # Much reduced
            img_array = np.array(img)
            noise = np.random.randint(0, 10, img_array.shape, dtype=np.uint8)  # Less noise
            img_array = np.clip(img_array.astype(np.int16) + noise - 5, 0, 255).astype(np.uint8)
            img = Image.fromarray(img_array)
        
        # Remove color inversion temporarily
        # if random.random() < 0.2:
        #     img_array = np.array(img)
        #     img_array = 255 - img_array
        #     img = Image.fromarray(img_array)
        
        return img
    
    def save_ground_truth(self, filename: str, text: str):
        """Save ground truth text file"""
        gt_path = os.path.join(self.output_dir, 'ground_truth', f"{filename}.gt.txt")
        with open(gt_path, 'w', encoding='utf-8') as f:
            f.write(text)
    
    def save_box_file(self, filename: str, char_boxes: List[Dict], img_height: int):
        """Save box file for Tesseract training"""
        box_path = os.path.join(self.output_dir, 'box', f"{filename}.box")
        with open(box_path, 'w', encoding='utf-8') as f:
            for box_info in char_boxes:
                char = box_info['char']
                bbox = box_info['bbox']
                # Tesseract box format: char left bottom right top page
                # Note: Tesseract uses bottom-left origin, PIL uses top-left
                left = bbox[0]
                bottom = img_height - bbox[3]  # Convert from top to bottom coordinate
                right = bbox[2]
                top = img_height - bbox[1]     # Convert from top to bottom coordinate
                
                f.write(f"{char} {left} {bottom} {right} {top} 0\n")
    
    def generate_dataset(self, num_images: int = 10000, 
                        font_sizes: List[int] = [16, 18, 20, 22, 24],
                        image_sizes: List[Tuple[int, int]] = [(450, 120), (500, 140), (400, 110)]):
        """Generate complete dataset"""
        
        print(f"Generating {num_images} license plate images...")
        
        for i in range(num_images):
            if i % 1000 == 0:
                print(f"Generated {i}/{num_images} images...")
            
            # Generate random parameters
            text = self.generate_plate_text()
            font_size = random.choice(font_sizes)
            image_size = random.choice(image_sizes)
            
            # Create base image
            img, char_boxes = self.create_plate_image(text, font_size, image_size)
            
            # Apply augmentations
            img = self.apply_augmentations(img)
            
            # Save files
            filename = f"plate_{i:06d}"
            
            # Save image
            img_path = os.path.join(self.output_dir, 'images', f"{filename}.png")
            img.save(img_path)
            
            # Save ground truth
            self.save_ground_truth(filename, text.replace(' ', ''))  # Remove spaces for OCR
            
            # Save box file
            if char_boxes:  # Only if we have character boxes
                self.save_box_file(filename, char_boxes, image_size[1])
        
        print(f"Dataset generation complete! Generated {num_images} images.")
        print(f"Files saved in: {self.output_dir}")
    
    def create_train_list(self):
        """Create training file list for Tesseract"""
        train_list_path = os.path.join(self.output_dir, 'train_data', 'thai_plate.training_files.txt')
        
        image_dir = os.path.join(self.output_dir, 'images')
        image_files = [f for f in os.listdir(image_dir) if f.endswith('.png')]
        
        with open(train_list_path, 'w') as f:
            for img_file in sorted(image_files):
                filename = os.path.splitext(img_file)[0]
                f.write(f"{filename}\n")
        
        print(f"Training file list created: {train_list_path}")

def main():
    parser = argparse.ArgumentParser(description='Generate Thai License Plate Dataset for Tesseract OCR')
    parser.add_argument('--font', type=str, default='ThangLuang.ttf', 
                       help='Path to Thai font file')
    parser.add_argument('--output', type=str, default='dataset', 
                       help='Output directory for dataset')
    parser.add_argument('--num_images', type=int, default=10000, 
                       help='Number of images to generate')
    parser.add_argument('--font_sizes', nargs='+', type=int, default=[16, 18, 20, 22, 24],
                       help='Font sizes to use')
    
    args = parser.parse_args()
    
    # Get absolute paths
    font_path = os.path.abspath(args.font)
    output_dir = os.path.abspath(args.output)
    
    if not os.path.exists(font_path):
        print(f"Error: Font file not found: {font_path}")
        return
    
    print(f"Font path: {font_path}")
    print(f"Output directory: {output_dir}")
    print(f"Number of images: {args.num_images}")
    
    # Create generator
    generator = ThaiLicensePlateGenerator(font_path, output_dir)
    
    # Generate dataset
    generator.generate_dataset(
        num_images=args.num_images,
        font_sizes=args.font_sizes
    )
    
    # Create training file list
    generator.create_train_list()
    
    print("Dataset generation completed successfully!")

if __name__ == "__main__":
    main()
