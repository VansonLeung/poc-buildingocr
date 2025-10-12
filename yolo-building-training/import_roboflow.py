"""
Import Dataset from Roboflow
Automatically download and organize dataset from Roboflow workspace
"""

import argparse
import os
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description='Import dataset from Roboflow')
    
    parser.add_argument('--api-key', type=str, required=True,
                       help='Roboflow API key')
    parser.add_argument('--workspace', type=str, required=True,
                       help='Roboflow workspace name')
    parser.add_argument('--project', type=str, required=True,
                       help='Roboflow project name')
    parser.add_argument('--version', type=int, default=1,
                       help='Dataset version')
    parser.add_argument('--format', type=str, default='yolov11',
                       help='Export format (yolov11, yolov8, yolov5)')
    parser.add_argument('--location', type=str, default='./dataset',
                       help='Download location')
    
    args = parser.parse_args()
    
    print("\n" + "="*80)
    print("📥 Importing Dataset from Roboflow")
    print("="*80)
    print(f"\n📊 Configuration:")
    print(f"  Workspace: {args.workspace}")
    print(f"  Project: {args.project}")
    print(f"  Version: {args.version}")
    print(f"  Format: {args.format}")
    print(f"  Location: {args.location}")
    
    try:
        from roboflow import Roboflow
    except ImportError:
        print("\n❌ Error: roboflow package not installed")
        print("Install with: pip install roboflow")
        return
    
    # Initialize Roboflow
    print(f"\n🔐 Authenticating with Roboflow...")
    rf = Roboflow(api_key=args.api_key)
    
    # Get workspace and project
    print(f"📦 Loading project...")
    workspace = rf.workspace(args.workspace)
    project = workspace.project(args.project)
    
    # Get specific version
    version = project.version(args.version)
    
    # Download dataset
    print(f"\n📥 Downloading dataset...")
    dataset = version.download(
        model_format=args.format,
        location=args.location
    )
    
    print("\n" + "="*80)
    print("✅ Dataset Import Complete!")
    print("="*80)
    print(f"\n📁 Dataset Location: {dataset.location}")
    
    # Update config.yaml path
    config_path = Path('config.yaml')
    if config_path.exists():
        with open(config_path, 'r') as f:
            content = f.read()
        
        # Update path
        content = content.replace('path: ./dataset', f'path: {dataset.location}')
        
        with open(config_path, 'w') as f:
            f.write(content)
        
        print(f"✓ Updated config.yaml with dataset path")
    
    print(f"\n🎯 Next Steps:")
    print("  1. Review dataset: ls -la " + dataset.location)
    print("  2. Verify config.yaml has correct path")
    print("  3. Start training: python train.py")
    print()


if __name__ == '__main__':
    main()
