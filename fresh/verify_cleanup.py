#!/usr/bin/env python3
"""
Verify the cleaned sadtalker+wav2lip directory
"""

import os

def verify_cleanup():
    """Verify the cleaned up sadtalker+wav2lip directory"""
    
    target_dir = r"C:\Users\Samarth Kadam\Sadtalker\fresh\sadtalker+wav2lip"
    
    print("🔍 Verifying cleaned sadtalker+wav2lip directory...")
    print("=" * 60)
    
    if not os.path.exists(target_dir):
        print(f"❌ Directory not found: {target_dir}")
        return
    
    total_size = 0
    file_count = 0
    
    def show_tree(directory, prefix="", max_depth=3, current_depth=0):
        nonlocal total_size, file_count
        
        if current_depth > max_depth:
            return
            
        items = sorted(os.listdir(directory))
        
        for i, item in enumerate(items):
            item_path = os.path.join(directory, item)
            is_last = i == len(items) - 1
            
            current_prefix = "└── " if is_last else "├── "
            print(f"{prefix}{current_prefix}{item}", end="")
            
            if os.path.isdir(item_path):
                print("/")
                next_prefix = prefix + ("    " if is_last else "│   ")
                show_tree(item_path, next_prefix, max_depth, current_depth + 1)
            else:
                file_size = os.path.getsize(item_path)
                total_size += file_size
                file_count += 1
                
                # Format file size
                if file_size > 1024 * 1024:
                    size_str = f" ({file_size / (1024 * 1024):.1f}MB)"
                elif file_size > 1024:
                    size_str = f" ({file_size / 1024:.1f}KB)"
                else:
                    size_str = f" ({file_size}B)"
                
                print(size_str)
    
    print(f"📁 {os.path.basename(target_dir)}/")
    show_tree(target_dir)
    
    print(f"\n📊 Summary:")
    print(f"   📁 Total files: {file_count}")
    print(f"   💾 Total size: {total_size / (1024 * 1024):.1f}MB")
    
    # Check key files
    key_files = [
        "simple_single_command.py",
        "simple_single_command_ascii.py", 
        "requirements.txt",
        "README.md",
        "avatar_assets/officer.png",
        "sadtalker/inference.py"
    ]
    
    print(f"\n✅ Key Files Check:")
    for file in key_files:
        file_path = os.path.join(target_dir, file)
        if os.path.exists(file_path):
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file}")
    
    print(f"\n🎯 Ready for F5-TTS Integration!")
    print(f"📋 Usage:")
    print(f"   1. Move this folder to your F5-TTS directory")
    print(f"   2. Install dependencies: pip install -r requirements.txt")
    print(f"   3. Test: python simple_single_command.py --source_image avatar_assets/officer.png --audio your_audio.wav")

if __name__ == "__main__":
    verify_cleanup()
