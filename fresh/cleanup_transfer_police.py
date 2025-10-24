#!/usr/bin/env python3
"""
Cleanup and rename transfer_police_bot_ai to sadtalker+wav2lip
Keep only essential files for F5-TTS integration
"""

import os
import shutil
import glob

def cleanup_transfer_police_bot():
    """Clean up transfer_police_bot_ai folder and rename to sadtalker+wav2lip"""
    
    source_dir = r"C:\Users\Samarth Kadam\Sadtalker\fresh\transfer_police_bot_ai"
    target_dir = r"C:\Users\Samarth Kadam\Sadtalker\fresh\sadtalker+wav2lip"
    
    print("🧹 Cleaning up transfer_police_bot_ai folder...")
    print(f"📁 Source: {source_dir}")
    print(f"📁 Target: {target_dir}")
    
    # Remove target directory if it exists
    if os.path.exists(target_dir):
        print("🗑️ Removing existing target directory...")
        shutil.rmtree(target_dir)
    
    # Create target directory
    os.makedirs(target_dir)
    print("✅ Created target directory")
    
    # Essential files and directories to keep
    essential_items = [
        # Main working scripts
        "simple_single_command.py",
        "simple_single_command_ascii.py",
        "simple_pipeline.py",
        
        # Avatar assets (input files)
        "avatar_assets/",
        
        # SadTalker core
        "sadtalker/inference.py",
        "sadtalker/src/",
        "sadtalker/checkpoints/",
        "sadtalker/gfpgan/",
        
        # Working example videos
        "final_police_video.mp4",
        "sadtalker_output.mp4",
        
        # Documentation
        "README_POLICE_BOT_AI.md",
        "requirements.txt",
    ]
    
    # Files/directories to exclude
    exclude_patterns = [
        "__pycache__",
        "*.pyc",
        ".git",
        "temp_pipeline",
        "final_output/temp_",
        "*.log",
        "*.tmp",
        ".DS_Store",
        "Thumbs.db",
    ]
    
    copied_files = []
    total_size = 0
    
    # Copy essential items
    for item in essential_items:
        source_path = os.path.join(source_dir, item)
        
        if item.endswith('/'):
            # Directory
            item_name = item.rstrip('/')
            if os.path.exists(source_path.rstrip('/')):
                target_path = os.path.join(target_dir, item_name)
                print(f"📁 Copying directory: {item_name}")
                
                # Copy directory recursively, excluding unwanted files
                def copy_directory(src, dst):
                    if not os.path.exists(dst):
                        os.makedirs(dst)
                    
                    for root, dirs, files in os.walk(src):
                        # Filter out excluded directories
                        dirs[:] = [d for d in dirs if not any(pattern in d for pattern in exclude_patterns)]
                        
                        # Create corresponding directory structure
                        rel_path = os.path.relpath(root, src)
                        if rel_path != '.':
                            dst_dir = os.path.join(dst, rel_path)
                            if not os.path.exists(dst_dir):
                                os.makedirs(dst_dir)
                        
                        # Copy files
                        for file in files:
                            if not any(pattern in file for pattern in exclude_patterns):
                                src_file = os.path.join(root, file)
                                rel_file_path = os.path.relpath(src_file, src)
                                dst_file = os.path.join(dst, rel_file_path)
                                
                                # Ensure destination directory exists
                                os.makedirs(os.path.dirname(dst_file), exist_ok=True)
                                
                                shutil.copy2(src_file, dst_file)
                                file_size = os.path.getsize(dst_file)
                                copied_files.append(rel_file_path)
                                return file_size
                    return 0
                
                dir_size = copy_directory(source_path.rstrip('/'), target_path)
                total_size += dir_size
                
        else:
            # File
            if os.path.exists(source_path):
                target_path = os.path.join(target_dir, item)
                
                # Ensure target directory exists
                os.makedirs(os.path.dirname(target_path), exist_ok=True)
                
                shutil.copy2(source_path, target_path)
                file_size = os.path.getsize(target_path)
                total_size += file_size
                copied_files.append(item)
                print(f"📄 Copied file: {item} ({file_size/1024:.1f}KB)")
    
    # Create minimal requirements.txt
    requirements_content = """# SadTalker + Wav2Lip Pipeline Requirements
# Core dependencies for talking avatar generation

# Deep Learning
torch>=1.8.0
torchvision
torchaudio

# Computer Vision & Image Processing
opencv-python
pillow
imageio
moviepy
ffmpeg-python

# Face Enhancement
gfpgan
basicsr
facexlib

# Audio Processing  
librosa
soundfile
scipy

# Utilities
numpy
matplotlib
tqdm
"""
    
    with open(os.path.join(target_dir, "requirements.txt"), "w", encoding='utf-8') as f:
        f.write(requirements_content)
    
    # Create integration-ready README
    readme_content = """# SadTalker + Wav2Lip Pipeline

Clean pipeline for talking avatar generation, ready for F5-TTS integration.

## Purpose
This pipeline converts a reference image + audio into a talking head video with synchronized lip movements.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Basic usage
python simple_single_command.py --source_image avatar_assets/officer.png --audio avatar_assets/voice.wav --output result.mp4

# ASCII-safe version (no special characters)
python simple_single_command_ascii.py --source_image avatar_assets/officer.png --audio avatar_assets/voice.wav --output result.mp4
```

## File Structure

```
sadtalker+wav2lip/
├── simple_single_command.py       # Main generation script
├── simple_single_command_ascii.py # ASCII-safe version
├── simple_pipeline.py             # Pipeline utilities
├── avatar_assets/                 # Input images and audio
├── sadtalker/                     # SadTalker model files
├── requirements.txt               # Dependencies
└── README.md                      # This file
```

## F5-TTS Integration

This pipeline is designed to work with F5-TTS:

1. **F5-TTS**: Text → Audio (speech synthesis)
2. **This Pipeline**: Image + Audio → Talking Video

Combined workflow:
```
Text → [F5-TTS] → Audio → [SadTalker+Wav2Lip] → Talking Video
```

## Requirements

- Python 3.8+
- CUDA GPU (recommended for faster processing)
- 4GB+ GPU memory
- FFmpeg for video processing

## Example Usage

```python
# Integration example with F5-TTS
text = "Hello, I am a police officer. How can I help you today?"
image = "avatar_assets/officer.png"

# Step 1: Generate speech with F5-TTS
audio_file = f5_tts_generate(text)

# Step 2: Generate talking video
video_file = sadtalker_generate(image, audio_file)
```

## Ready for Production

This cleaned pipeline contains only essential files and is optimized for:
- Fast processing
- Minimal dependencies
- Easy integration
- Reliable output

Perfect for integration with F5-TTS or other text-to-speech systems.
"""
    
    with open(os.path.join(target_dir, "README.md"), "w", encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"\n📊 Cleanup Summary:")
    print(f"   ✅ Files copied: {len(copied_files)}")
    print(f"   💾 Total size: {total_size/(1024*1024):.1f}MB")
    print(f"   📁 Clean directory: {target_dir}")
    print(f"   🎯 Ready for F5-TTS integration!")
    
    return target_dir

if __name__ == "__main__":
    target_dir = cleanup_transfer_police_bot()
    print(f"\n🎉 Cleanup complete!")
    print(f"📁 New directory: {target_dir}")
    print(f"🚀 Ready to move to F5-TTS folder for integration!")
