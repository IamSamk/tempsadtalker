#!/usr/bin/env python3
"""
SadTalker Test Script
This script runs SadTalker with your test image and audio files.
"""

import os
import sys
import argparse
from pathlib import Path

def find_test_files():
    """Find test image and audio files in the current directory."""
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
    audio_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.ogg']
    
    # Look for image files
    image_files = []
    for ext in image_extensions:
        image_files.extend(Path('.').glob(f'*{ext}'))
        image_files.extend(Path('.').glob(f'*{ext.upper()}'))
    
    # Look for audio files
    audio_files = []
    for ext in audio_extensions:
        audio_files.extend(Path('.').glob(f'*{ext}'))
        audio_files.extend(Path('.').glob(f'*{ext.upper()}'))
    
    return image_files, audio_files

def main():
    parser = argparse.ArgumentParser(description='Test SadTalker with your files')
    parser.add_argument('--image', type=str, help='Path to source image')
    parser.add_argument('--audio', type=str, help='Path to audio file')
    parser.add_argument('--output', type=str, default='./test_output', help='Output directory')
    parser.add_argument('--size', type=int, default=256, choices=[256, 512], help='Output video size')
    parser.add_argument('--enhancer', type=str, default='gfpgan', choices=['gfpgan', 'RestoreFormer', None], help='Face enhancer')
    parser.add_argument('--pose_style', type=int, default=0, help='Pose style (0-45)')
    parser.add_argument('--expression_scale', type=float, default=1.0, help='Expression intensity')
    
    args = parser.parse_args()
    
    # Find test files if not provided
    if not args.image or not args.audio:
        print("Searching for test files...")
        image_files, audio_files = find_test_files()
        
        if not args.image:
            if image_files:
                args.image = str(image_files[0])
                print(f"Found image: {args.image}")
            else:
                print("ERROR: No image file found. Please provide --image")
                return 1
        
        if not args.audio:
            if audio_files:
                args.audio = str(audio_files[0])
                print(f"Found audio: {args.audio}")
            else:
                print("ERROR: No audio file found. Please provide --audio")
                return 1
    
    # Check if files exist
    if not os.path.exists(args.image):
        print(f"ERROR: Image file not found: {args.image}")
        return 1
    
    if not os.path.exists(args.audio):
        print(f"ERROR: Audio file not found: {args.audio}")
        return 1
    
    # Check if SadTalker is available
    if not os.path.exists('SadTalker/inference.py'):
        print("ERROR: SadTalker not found. Please run setup first.")
        return 1
    
    # Create output directory
    os.makedirs(args.output, exist_ok=True)
    
    # Build the command
    cmd = [
        sys.executable, 'SadTalker/inference.py',
        '--driven_audio', args.audio,
        '--source_image', args.image,
        '--result_dir', args.output,
        '--size', str(args.size),
        '--pose_style', str(args.pose_style),
        '--expression_scale', str(args.expression_scale),
    ]
    
    if args.enhancer:
        cmd.extend(['--enhancer', args.enhancer])
    
    print("=" * 60)
    print("SadTalker Test Run")
    print("=" * 60)
    print(f"Source Image: {args.image}")
    print(f"Audio File: {args.audio}")
    print(f"Output Directory: {args.output}")
    print(f"Video Size: {args.size}")
    print(f"Face Enhancer: {args.enhancer}")
    print(f"Pose Style: {args.pose_style}")
    print(f"Expression Scale: {args.expression_scale}")
    print("=" * 60)
    print()
    
    # Run SadTalker
    try:
        import subprocess
        print("Starting SadTalker...")
        print("Command:", ' '.join(cmd))
        print()
        
        result = subprocess.run(cmd, check=True, capture_output=False)
        
        print("\n" + "=" * 60)
        print("✅ SadTalker completed successfully!")
        print("=" * 60)
        print(f"Output video should be in: {args.output}")
        print("Look for files with .mp4 extension")
        
        # List output files
        output_files = list(Path(args.output).glob('*.mp4'))
        if output_files:
            print("\nGenerated files:")
            for file in output_files:
                size_mb = file.stat().st_size / (1024 * 1024)
                print(f"  {file.name} ({size_mb:.1f} MB)")
        
        return 0
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ SadTalker failed with error code: {e.returncode}")
        return 1
    except KeyboardInterrupt:
        print("\n⚠️  Process interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return 1

if __name__ == "__main__":
    exit(main()) 