#!/usr/bin/env python3
"""
Simplified Single Command Pipeline
Uses SadTalker only, as it already provides good audio-visual synchronization
"""

import os
import sys
import argparse
import subprocess
import shutil
from pathlib import Path
import time

def main():
    parser = argparse.ArgumentParser(description='Single Command Video Generation using SadTalker')
    
    parser.add_argument('--source_image', type=str, required=True,
                       help='Path to source image (avatar)')
    parser.add_argument('--audio', type=str, required=True,
                       help='Path to audio file')
    parser.add_argument('--output', type=str, required=True,
                       help='Path for final output video')
    
    args = parser.parse_args()
    
    # Validate inputs
    if not os.path.exists(args.source_image):
        raise FileNotFoundError(f"Source image not found: {args.source_image}")
    if not os.path.exists(args.audio):
        raise FileNotFoundError(f"Audio file not found: {args.audio}")
    
    print("Starting Single Command Video Generation...")
    print(f"Source Image: {args.source_image}")
    print(f"Audio File: {args.audio}")
    print(f"Final Output: {args.output}")
    
    # Get current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Create temporary output directory
    temp_output_dir = os.path.join(current_dir, 'final_output')
    os.makedirs(temp_output_dir, exist_ok=True)
    
    # Paths to the local working scripts
    sadtalker_script = os.path.join(current_dir, 'sadtalker', 'inference.py')
    sadtalker_checkpoints = os.path.join(current_dir, 'sadtalker', 'checkpoints')
    
    print("🎭 Running SadTalker to generate talking avatar...")
    
    # Run SadTalker with proper environment
    env = os.environ.copy()
    env['PYTHONPATH'] = current_dir + (';' + env.get('PYTHONPATH', ''))
    
    sadtalker_cmd = [
        'python', sadtalker_script,
        '--driven_audio', args.audio,
        '--source_image', args.source_image,
        '--result_dir', temp_output_dir,
        '--checkpoint_dir', sadtalker_checkpoints,
        '--size', '256',
        '--preprocess', 'crop'
    ]
    
    print(f"Command: {' '.join(sadtalker_cmd)}")
    
    try:
        result = subprocess.run(sadtalker_cmd, env=env, shell=True, capture_output=True, text=True)
        print("✅ SadTalker completed!")
        
        # The command might "fail" due to the return_path bug, but still generate output
        if "The generated video is named" in result.stderr:
            print("🎉 Video generated successfully (ignoring return path error)")
        elif result.returncode != 0:
            print(f"⚠️ SadTalker had issues: {result.stderr}")
        
    except Exception as e:
        print(f"❌ Error running SadTalker: {e}")
    
    # Find the most recent output directory
    output_dirs = []
    for item in os.listdir(temp_output_dir):
        item_path = os.path.join(temp_output_dir, item)
        if os.path.isdir(item_path):
            output_dirs.append((item_path, os.path.getctime(item_path)))
    
    if not output_dirs:
        print("❌ No output directory found")
        sys.exit(1)
    
    # Get the most recent directory
    latest_dir = max(output_dirs, key=lambda x: x[1])[0]
    print(f"📁 Checking output directory: {latest_dir}")
    
    # Look for GIF files to convert
    gif_files = []
    for file in os.listdir(latest_dir):
        if file.endswith('.gif') and 'temp_' in file:
            gif_files.append(os.path.join(latest_dir, file))
    
    if not gif_files:
        print("❌ No GIF output found")
        sys.exit(1)
    
    gif_file = gif_files[0]
    print(f"🎬 Found output: {gif_file}")
    
    # Convert GIF to MP4 with audio
    print("🔄 Converting to final MP4 with audio...")
    
    convert_cmd = [
        'ffmpeg', '-i', gif_file, '-i', args.audio,
        '-c:v', 'libx264', '-c:a', 'aac', 
        '-vf', 'scale=256:256,fps=25', 
        '-pix_fmt', 'yuv420p',
        '-shortest', '-y', args.output
    ]
    
    try:
        result = subprocess.run(convert_cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Final video created: {args.output}")
            print(f"🎉 Single command pipeline completed successfully!")
            
            # Cleanup temp directory
            try:
                shutil.rmtree(temp_output_dir)
                print("🧹 Cleaned up temporary files")
            except:
                print("⚠️ Could not clean up temporary files")
                
        else:
            print(f"❌ Video conversion failed: {result.stderr}")
            print("📄 You can find the GIF output at:", gif_file)
            
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        print("📄 You can find the GIF output at:", gif_file)

if __name__ == "__main__":
    main()
