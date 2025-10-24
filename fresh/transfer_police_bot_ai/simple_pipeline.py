#!/usr/bin/env python3
"""
Simple Combined SadTalker + Wav2Lip Pipeline
Uses existing working scripts in sequence
"""

import os
import sys
import argparse
import subprocess
import shutil
from pathlib import Path
import time

# Add current directory to Python path for mock modules
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🚀 {description}...")
    print(f"Command: {' '.join(command)}")
    
    try:
        # Use the system python (conda base) instead of venv
        if command[0] == 'python':
            command[0] = 'python'  # Use conda base python
        
        # Set PYTHONPATH to include current directory for mock modules
        env = os.environ.copy()
        env['PYTHONPATH'] = current_dir + (';' + env.get('PYTHONPATH', ''))
        
        result = subprocess.run(command, check=True, capture_output=True, text=True, shell=True, env=env)
        print(f"✅ {description} completed successfully!")
        if result.stdout:
            print("Output:", result.stdout[-200:])  # Show last 200 chars
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed!")
        print(f"Error: {e.stderr}")
        if e.stdout:
            print(f"Output: {e.stdout}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Simple Combined SadTalker + Wav2Lip Pipeline')
    
    parser.add_argument('--source_image', type=str, required=True,
                       help='Path to source image (avatar)')
    parser.add_argument('--audio', type=str, required=True,
                       help='Path to audio file')
    parser.add_argument('--output', type=str, required=True,
                       help='Path for final output video')
    parser.add_argument('--temp_dir', type=str, default='temp_pipeline',
                       help='Temporary directory for intermediate files')
    
    args = parser.parse_args()
    
    # Validate inputs
    if not os.path.exists(args.source_image):
        raise FileNotFoundError(f"Source image not found: {args.source_image}")
    if not os.path.exists(args.audio):
        raise FileNotFoundError(f"Audio file not found: {args.audio}")
    
    # Create temp directory
    temp_dir = os.path.abspath(args.temp_dir)
    os.makedirs(temp_dir, exist_ok=True)
    
    print("🚀 Starting Simple Combined Video Generation Pipeline...")
    print(f"📸 Source Image: {args.source_image}")
    print(f"🎵 Audio File: {args.audio}")
    print(f"🎬 Final Output: {args.output}")
    
    # Get current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Paths to the local working scripts in transfer folder
    sadtalker_script = os.path.join(current_dir, 'sadtalker', 'inference.py')
    wav2lip_script = os.path.join(current_dir, 'wav2lip', 'inference.py')
    wav2lip_model = os.path.join(current_dir, 'wav2lip', 'Wav2Lip-SD-NOGAN.pt')
    
    # Step 1: Run SadTalker
    sadtalker_output_dir = os.path.join(temp_dir, 'sadtalker_output')
    sadtalker_checkpoints = os.path.join(current_dir, 'sadtalker', 'checkpoints')
    sadtalker_cmd = [
        'python', sadtalker_script,
        '--driven_audio', args.audio,
        '--source_image', args.source_image,
        '--result_dir', sadtalker_output_dir,
        '--checkpoint_dir', sadtalker_checkpoints,
        '--size', '256',
        '--preprocess', 'crop'
    ]
    
    if not run_command(sadtalker_cmd, "SadTalker video generation"):
        print("⚠️ SadTalker returned an error, but let's check for output files...")
    
    # Find the generated video file (try .mp4 first, then .gif as fallback)
    sadtalker_video = None
    for root, dirs, files in os.walk(sadtalker_output_dir):
        for file in files:
            if file.endswith('.mp4') and 'temp_' in file:  # Look for temp_*.mp4 files
                sadtalker_video = os.path.join(root, file)
                print(f"✅ Found SadTalker output: {sadtalker_video}")
                break
        if sadtalker_video:
            break
    
    # If no .mp4 found, look for .gif and convert it
    if not sadtalker_video:
        print("🔄 No .mp4 found, looking for .gif to convert...")
        for root, dirs, files in os.walk(sadtalker_output_dir):
            for file in files:
                if file.endswith('.gif'):
                    gif_path = os.path.join(root, file)
                    sadtalker_video = os.path.join(root, file.replace('.gif', '.mp4'))
                    
                    # Convert GIF to MP4 using ffmpeg
                    convert_cmd = [
                        'ffmpeg', '-i', gif_path, '-vcodec', 'libx264', '-pix_fmt', 'yuv420p', 
                        '-y', sadtalker_video
                    ]
                    print(f"🔄 Converting {gif_path} to MP4...")
                    
                    try:
                        subprocess.run(convert_cmd, check=True, capture_output=True, shell=True)
                        print(f"✅ Converted to: {sadtalker_video}")
                        break
                    except subprocess.CalledProcessError as e:
                        print(f"❌ Conversion failed: {e}")
                        sadtalker_video = None
            if sadtalker_video and os.path.exists(sadtalker_video):
                break
    
    if not sadtalker_video:
        print("❌ Could not find SadTalker output video")
        sys.exit(1)
    
    print(f"✅ SadTalker video found: {sadtalker_video}")
    
    # Step 2: Run Wav2Lip
    wav2lip_cmd = [
        'python', wav2lip_script,
        '--checkpoint_path', wav2lip_model,
        '--face', sadtalker_video,
        '--audio', args.audio,
        '--outfile', args.output
    ]
    
    if not run_command(wav2lip_cmd, "Wav2Lip lip sync enhancement"):
        print("❌ Wav2Lip failed, exiting...")
        sys.exit(1)
    
    print(f"\n🎉 Pipeline completed successfully!")
    print(f"📽️ Final video saved to: {args.output}")
    
    # Cleanup temp directory
    try:
        shutil.rmtree(temp_dir)
        print("🧹 Cleaned up temporary files")
    except:
        print("⚠️ Could not clean up temporary files")

if __name__ == "__main__":
    main()
