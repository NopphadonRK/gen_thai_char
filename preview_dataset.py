#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Preview generated license plate images
"""

import os
import random
from pathlib import Path
try:
    import matplotlib.pyplot as plt
    from PIL import Image
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

def show_samples(dataset_dir: str = "dataset", num_samples: int = 9):
    """Show sample images from the dataset"""
    
    if not HAS_MATPLOTLIB:
        print("❌ matplotlib not installed. Install with: pip install matplotlib")
        return
    
    images_dir = Path(dataset_dir) / "images"
    gt_dir = Path(dataset_dir) / "ground_truth"
    
    if not images_dir.exists():
        print(f"❌ Images directory not found: {images_dir}")
        print("Run generate_dataset.py first to create the dataset")
        return
    
    # Get list of image files
    image_files = list(images_dir.glob("*.png"))
    
    if not image_files:
        print(f"❌ No images found in {images_dir}")
        return
    
    # Select random samples
    sample_files = random.sample(image_files, min(num_samples, len(image_files)))
    
    # Create subplot layout
    rows = int(num_samples ** 0.5)
    cols = (num_samples + rows - 1) // rows
    
    fig, axes = plt.subplots(rows, cols, figsize=(15, 10))
    if rows == 1:
        axes = [axes]
    if cols == 1:
        axes = [[ax] for ax in axes]
    
    fig.suptitle('Thai License Plate Dataset Samples', fontsize=16)
    
    for i, img_file in enumerate(sample_files):
        row = i // cols
        col = i % cols
        
        # Load image
        img = Image.open(img_file)
        
        # Load ground truth
        gt_file = gt_dir / f"{img_file.stem}.gt.txt"
        if gt_file.exists():
            with open(gt_file, 'r', encoding='utf-8') as f:
                ground_truth = f.read().strip()
        else:
            ground_truth = "No GT"
        
        # Display image
        axes[row][col].imshow(img, cmap='gray')
        axes[row][col].set_title(f'{ground_truth}', fontsize=12, pad=10)
        axes[row][col].axis('off')
    
    # Hide empty subplots
    for i in range(len(sample_files), rows * cols):
        row = i // cols
        col = i % cols
        axes[row][col].axis('off')
    
    plt.tight_layout()
    plt.show()

def show_pattern_distribution(dataset_dir: str = "dataset"):
    """Show distribution of license plate patterns"""
    
    gt_dir = Path(dataset_dir) / "ground_truth"
    
    if not gt_dir.exists():
        print(f"❌ Ground truth directory not found: {gt_dir}")
        return
    
    patterns = {
        'ccnnnn': 0,    # กข1234
        'nccnnnn': 0,   # 1กข2345
        'cc nnnn': 0,   # กข 1234
        'ncc nnnn': 0   # 1กข 2345
    }
    
    # Count patterns
    gt_files = list(gt_dir.glob("*.gt.txt"))
    
    for gt_file in gt_files:
        with open(gt_file, 'r', encoding='utf-8') as f:
            text = f.read().strip()
        
        # Determine pattern
        if ' ' in text:
            if text[0].isdigit():
                patterns['ncc nnnn'] += 1
            else:
                patterns['cc nnnn'] += 1
        else:
            if text[0].isdigit():
                patterns['nccnnnn'] += 1
            else:
                patterns['ccnnnn'] += 1
    
    # Print statistics
    total = sum(patterns.values())
    print(f"📊 Pattern Distribution (Total: {total})")
    print("-" * 40)
    for pattern, count in patterns.items():
        percentage = (count / total * 100) if total > 0 else 0
        print(f"{pattern:10}: {count:6} ({percentage:5.1f}%)")

def show_character_distribution(dataset_dir: str = "dataset"):
    """Show distribution of Thai characters and numbers"""
    
    gt_dir = Path(dataset_dir) / "ground_truth"
    
    if not gt_dir.exists():
        print(f"❌ Ground truth directory not found: {gt_dir}")
        return
    
    char_count = {}
    
    # Count characters
    gt_files = list(gt_dir.glob("*.gt.txt"))
    
    for gt_file in gt_files:
        with open(gt_file, 'r', encoding='utf-8') as f:
            text = f.read().strip().replace(' ', '')
        
        for char in text:
            char_count[char] = char_count.get(char, 0) + 1
    
    # Separate Thai characters and numbers
    thai_chars = {k: v for k, v in char_count.items() if ord(k) >= 0x0E00}
    numbers = {k: v for k, v in char_count.items() if k.isdigit()}
    
    print("📊 Character Distribution")
    print("-" * 40)
    
    print("\nThai Characters:")
    for char in sorted(thai_chars.keys()):
        print(f"  {char}: {thai_chars[char]:4}")
    
    print("\nNumbers:")
    for num in sorted(numbers.keys()):
        print(f"  {num}: {numbers[num]:4}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Preview generated dataset')
    parser.add_argument('--dataset_dir', type=str, default='dataset',
                       help='Dataset directory')
    parser.add_argument('--samples', type=int, default=9,
                       help='Number of sample images to show')
    parser.add_argument('--stats', action='store_true',
                       help='Show statistics only')
    
    args = parser.parse_args()
    
    if args.stats:
        show_pattern_distribution(args.dataset_dir)
        print()
        show_character_distribution(args.dataset_dir)
    else:
        show_samples(args.dataset_dir, args.samples)

if __name__ == "__main__":
    main()
