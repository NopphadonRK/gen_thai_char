#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for trained Tesseract model
"""

import os
import cv2
import numpy as np
from PIL import Image
import pytesseract
import argparse
from pathlib import Path

class LicensePlateOCR:
    """OCR for Thai license plates using trained Tesseract model"""
    
    def __init__(self, lang_code: str = "thai_plate"):
        self.lang_code = lang_code
        
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """Preprocess image for better OCR results"""
        
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # Apply threshold to get binary image
        _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Morphological operations to clean up
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    def extract_text(self, image_path: str, preprocess: bool = True) -> str:
        """Extract text from license plate image"""
        
        if preprocess:
            processed_img = self.preprocess_image(image_path)
            # Convert back to PIL Image
            img = Image.fromarray(processed_img)
        else:
            img = Image.open(image_path)
        
        # Configure Tesseract
        custom_config = f'--oem 3 --psm 8 -l {self.lang_code}'
        
        try:
            text = pytesseract.image_to_string(img, config=custom_config)
            return text.strip()
        except Exception as e:
            print(f"Error during OCR: {e}")
            return ""
    
    def test_dataset(self, test_dir: str, ground_truth_dir: str) -> dict:
        """Test model on a directory of images with ground truth"""
        
        test_path = Path(test_dir)
        gt_path = Path(ground_truth_dir)
        
        results = {
            'total': 0,
            'correct': 0,
            'errors': []
        }
        
        # Test each image
        for img_file in test_path.glob("*.png"):
            gt_file = gt_path / f"{img_file.stem}.gt.txt"
            
            if not gt_file.exists():
                continue
            
            # Read ground truth
            with open(gt_file, 'r', encoding='utf-8') as f:
                ground_truth = f.read().strip()
            
            # Extract text
            predicted = self.extract_text(str(img_file))
            
            results['total'] += 1
            
            if predicted == ground_truth:
                results['correct'] += 1
            else:
                results['errors'].append({
                    'file': img_file.name,
                    'predicted': predicted,
                    'ground_truth': ground_truth
                })
        
        # Calculate accuracy
        if results['total'] > 0:
            results['accuracy'] = results['correct'] / results['total']
        else:
            results['accuracy'] = 0.0
        
        return results
    
    def generate_test_report(self, results: dict, output_file: str = None):
        """Generate detailed test report"""
        
        report = f"""
# Tesseract Model Test Report

## Summary
- Total images tested: {results['total']}
- Correct predictions: {results['correct']}
- Accuracy: {results['accuracy']:.2%}

## Errors ({len(results['errors'])} total)
"""
        
        for error in results['errors'][:20]:  # Show first 20 errors
            report += f"\n### {error['file']}\n"
            report += f"- **Predicted:** `{error['predicted']}`\n"
            report += f"- **Ground Truth:** `{error['ground_truth']}`\n"
        
        if len(results['errors']) > 20:
            report += f"\n... and {len(results['errors']) - 20} more errors\n"
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"Test report saved to: {output_file}")
        else:
            print(report)

def main():
    parser = argparse.ArgumentParser(description='Test Thai License Plate OCR Model')
    parser.add_argument('--image', type=str, help='Single image to test')
    parser.add_argument('--test_dir', type=str, help='Directory of test images')
    parser.add_argument('--ground_truth_dir', type=str, help='Directory of ground truth files')
    parser.add_argument('--lang_code', type=str, default='thai_plate', 
                       help='Tesseract language code')
    parser.add_argument('--report', type=str, help='Output file for test report')
    parser.add_argument('--preprocess', action='store_true', default=True,
                       help='Apply image preprocessing')
    
    args = parser.parse_args()
    
    ocr = LicensePlateOCR(args.lang_code)
    
    if args.image:
        # Test single image
        result = ocr.extract_text(args.image, args.preprocess)
        print(f"OCR Result: {result}")
        
    elif args.test_dir and args.ground_truth_dir:
        # Test dataset
        print("Testing model on dataset...")
        results = ocr.test_dataset(args.test_dir, args.ground_truth_dir)
        
        print(f"Accuracy: {results['accuracy']:.2%} ({results['correct']}/{results['total']})")
        
        # Generate report
        ocr.generate_test_report(results, args.report)
        
    else:
        print("Please provide either --image or both --test_dir and --ground_truth_dir")

if __name__ == "__main__":
    main()
