"""
Create Empty Dataset Structure
Sets up the required folder structure for YOLO training
"""

from pathlib import Path


def create_dataset_structure(base_path='dataset'):
    """Create standard YOLO dataset folder structure"""
    
    base = Path(base_path)
    
    folders = [
        'images/train',
        'images/val',
        'images/test',
        'labels/train',
        'labels/val',
        'labels/test',
    ]
    
    print("\n" + "="*80)
    print("📁 Creating Dataset Structure")
    print("="*80)
    print(f"\nBase path: {base.absolute()}\n")
    
    for folder in folders:
        folder_path = base / folder
        folder_path.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created: {folder}")
    
    # Create README in each folder
    readmes = {
        'images/train': "# Training Images\n\nPlace training images here (.jpg, .png, .jpeg)",
        'images/val': "# Validation Images\n\nPlace validation images here (.jpg, .png, .jpeg)",
        'images/test': "# Test Images\n\nPlace test images here (.jpg, .png, .jpeg)",
        'labels/train': "# Training Labels\n\nPlace training label files here (.txt)\nOne label file per image with same name",
        'labels/val': "# Validation Labels\n\nPlace validation label files here (.txt)\nOne label file per image with same name",
        'labels/test': "# Test Labels\n\nPlace test label files here (.txt)\nOne label file per image with same name",
    }
    
    for folder, content in readmes.items():
        readme_path = base / folder / 'README.md'
        readme_path.write_text(content)
    
    # Create example label file
    example_label = base / 'labels' / 'LABEL_FORMAT.txt'
    example_label.write_text("""# YOLO Label Format Example

# Each line in label file represents one object:
# <class_id> <x_center> <y_center> <width> <height>

# All values are normalized to 0-1 range
# class_id: 0-based integer (0 for first class, 1 for second, etc.)
# x_center, y_center: center point of bounding box (0-1)
# width, height: box dimensions (0-1)

# Example labels for an image:
0 0.5 0.3 0.2 0.15    # crack at center-left
1 0.7 0.6 0.1 0.1    # spalling at bottom-right
2 0.2 0.8 0.15 0.12  # corrosion at bottom-left

# Guidelines:
# - One .txt file per image
# - Same filename as image (image.jpg -> image.txt)
# - No empty lines
# - No comments in actual label files
# - All values must be 0-1
""")
    
    print(f"\n✓ Created label format guide: labels/LABEL_FORMAT.txt")
    
    # Create .gitkeep files to preserve empty directories
    for folder in folders:
        gitkeep = base / folder / '.gitkeep'
        gitkeep.touch()
    
    print("\n" + "="*80)
    print("✅ Dataset Structure Created!")
    print("="*80)
    print(f"\n📊 Structure:")
    print(f"{base}/")
    print(f"├── images/")
    print(f"│   ├── train/      # Training images")
    print(f"│   ├── val/        # Validation images")
    print(f"│   └── test/       # Test images")
    print(f"└── labels/")
    print(f"    ├── train/      # Training labels")
    print(f"    ├── val/        # Validation labels")
    print(f"    └── test/       # Test labels")
    
    print(f"\n🎯 Next Steps:")
    print(f"1. Add images to {base}/images/train/")
    print(f"2. Add corresponding labels to {base}/labels/train/")
    print(f"3. Add validation images and labels")
    print(f"4. Verify config.yaml points to: {base.absolute()}")
    print(f"5. Start training: python train.py")
    print()


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Create YOLO dataset structure')
    parser.add_argument('--path', type=str, default='dataset',
                       help='Base path for dataset (default: dataset)')
    
    args = parser.parse_args()
    
    create_dataset_structure(args.path)
