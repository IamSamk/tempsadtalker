#!/usr/bin/env python3
"""
Simple Single Command Video Generation (ASCII version)
Generates talking avatar videos using SadTalker + ffmpeg conversion
Compatible with Windows console encoding
"""

import os
import sys
import subprocess
import argparse
import glob
from datetime import datetime

def main():
    parser = argparse.ArgumentParser(description='Generate talking avatar video with single command')
    parser.add_argument('--source_image', required=True, help='Path to source image')
    parser.add_argument('--audio', required=True, help='Path to audio file')
    parser.add_argument('--output', required=True, help='Output video file path')
    parser.add_argument('--cleanup', action='store_true', help='Clean up temporary files')
    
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
    
    # Create output directory structure
    base_output_dir = os.path.join(current_dir, 'final_output')
    timestamp = datetime.now().strftime('%Y_%m_%d_%H.%M.%S')
    temp_output_dir = os.path.join(base_output_dir, timestamp)
    os.makedirs(temp_output_dir, exist_ok=True)
    
    # Paths to the local working scripts
    sadtalker_script = os.path.join(current_dir, 'sadtalker', 'inference.py')
    sadtalker_checkpoints = os.path.join(current_dir, 'sadtalker', 'checkpoints')
    
    print("Running SadTalker to generate talking avatar...")
    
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
        print("SadTalker completed!")
        
        # The command might "fail" due to the return_path bug, but still generate output
        if "The generated video is named" in result.stderr:
            print("Video generated successfully (ignoring return path error)")
        elif result.returncode != 0:
            print(f"SadTalker had issues: {result.stderr}")
        
    except Exception as e:
        print(f"Error running SadTalker: {e}")
    
    # Find the most recent output directory
    output_dirs = glob.glob(os.path.join(base_output_dir, '*'))
    if not output_dirs:
        print("No output directory found!")
        return False
    
    latest_dir = max(output_dirs, key=os.path.getctime)
    print(f"Checking output directory: {latest_dir}")
    
    # Find the generated GIF file
    gif_files = glob.glob(os.path.join(latest_dir, '*.gif'))
    
    if not gif_files:
        print("No GIF output found!")
        return False
    
    gif_file = gif_files[0]  # Take the first GIF found
    print(f"Found output: {gif_file}")
    
    # Convert GIF to MP4 with audio using ffmpeg
    print("Converting to final MP4 with audio...")
    ffmpeg_cmd = [
        'ffmpeg', '-y',  # Overwrite output file
        '-i', gif_file,  # Input GIF
        '-i', args.audio,  # Input audio
        '-c:v', 'libx264',  # Video codec
        '-c:a', 'aac',  # Audio codec
        '-strict', 'experimental',
        '-b:a', '128k',  # Audio bitrate
        '-pix_fmt', 'yuv420p',  # Pixel format for compatibility
        '-shortest',  # Match shortest stream
        args.output
    ]
    
    try:
        ffmpeg_result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
        if ffmpeg_result.returncode == 0:
            print(f"Final video created: {args.output}")
            print("Single command pipeline completed successfully!")
        else:
            print(f"FFmpeg conversion failed: {ffmpeg_result.stderr}")
            return False
            
        # Optional cleanup
        if args.cleanup:
            try:
                import shutil
                shutil.rmtree(temp_output_dir)
                print("Cleaned up temporary files")
            except Exception as e:
                print("Could not clean up temporary files")
        
        return True
        
    except Exception as e:
        print(f"Error during ffmpeg conversion: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("Process completed successfully!")
    else:
        print("Process failed!")
        sys.exit(1)
