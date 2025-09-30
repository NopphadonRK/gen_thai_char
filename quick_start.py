#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick start script for generating Thai license plate dataset
"""

import os
import sys
from pathlib import Path

def main():
    print("=== Thai License Plate Dataset Generator ===")
    print()
    
    # Check if font file exists
    font_path = "ThangLuang.ttf"
    if not os.path.exists(font_path):
        print(f"❌ Font file not found: {font_path}")
        print("Please make sure ThangLuang.ttf is in the current directory")
        return
    
    print(f"✅ Found font file: {font_path}")
    
    # Ask user for number of images
    try:
        num_images = input("Enter number of images to generate (default: 1000): ").strip()
        if not num_images:
            num_images = 1000
        else:
            num_images = int(num_images)
    except ValueError:
        print("❌ Invalid number, using default 1000")
        num_images = 1000
    
    print(f"📊 Will generate {num_images} images")
    
    # Create output directory
    output_dir = "dataset"
    if os.path.exists(output_dir):
        response = input(f"Directory '{output_dir}' already exists. Overwrite? (y/N): ").strip().lower()
        if response != 'y':
            print("Cancelled.")
            return
    
    print(f"📁 Output directory: {output_dir}")
    print()
    
    # Import and run generator
    try:
        from generate_dataset import ThaiLicensePlateGenerator
        
        print("🚀 Starting dataset generation...")
        generator = ThaiLicensePlateGenerator(font_path, output_dir)
        generator.generate_dataset(num_images=num_images)
        generator.create_train_list()
        
        print()
        print("✅ Dataset generation completed!")
        print(f"📁 Generated files in: {os.path.abspath(output_dir)}")
        print(f"🖼️  Images: {output_dir}/images/")
        print(f"📝 Ground truth: {output_dir}/ground_truth/")
        print(f"📦 Box files: {output_dir}/box/")
        print()
        print("Next steps:")
        print("1. Install Tesseract OCR if not already installed")
        print("2. Run: python prepare_training.py")
        print("3. Follow training instructions in dataset/train_data/TRAINING_INSTRUCTIONS.md")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please install required packages: pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ Error during generation: {e}")

if __name__ == "__main__":
    main()
