# SadTalker 2025 Quick Start Guide

This guide will help you set up and test SadTalker quickly with your image and audio files.

## 🚀 Quick Setup (Choose One)

### Option 1: Windows (Recommended)
```bash
# Run the setup script
setup.bat
```

### Option 2: PowerShell
```powershell
# Run the PowerShell setup script
.\setup.ps1
```

### Option 3: Manual Setup
```bash
# Create virtual environment
python -m venv sadtalker_env

# Activate environment (Windows)
sadtalker_env\Scripts\activate

# Activate environment (Linux/Mac)
source sadtalker_env/bin/activate

# Install PyTorch (choose one)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118  # GPU
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu   # CPU

# Install requirements
pip install -r requirements.txt
```

## 📥 Download Models

After setup, download the required models:

```bash
# Download all models automatically
bash SadTalker/scripts/download_models.sh
```

**Note**: This will download ~2GB of model files. Make sure you have a stable internet connection.

## 🧪 Test Your Setup

1. **Verify installation:**
   ```bash
   python test_setup.py
   ```

2. **Place your test files in the current directory:**
   - Put your image file (`.jpg`, `.png`, etc.) in the root folder
   - Put your audio file (`.wav`, `.mp3`, etc.) in the root folder

3. **Run the test:**
   ```bash
   # Automatic detection of image and audio files
   python test_sadtalker.py
   
   # Or specify files manually
   python test_sadtalker.py --image your_image.jpg --audio your_audio.wav
   ```

## 🎯 Example Commands

### Basic Usage
```bash
python SadTalker/inference.py \
    --driven_audio your_audio.wav \
    --source_image your_image.jpg
```

### High Quality Output
```bash
python SadTalker/inference.py \
    --driven_audio your_audio.wav \
    --source_image your_image.jpg \
    --size 512 \
    --enhancer gfpgan \
    --expression_scale 1.2
```

### Web Interface
```bash
python SadTalker/launcher.py
```
Then open your browser to `http://localhost:7860`

## 📁 File Structure

After setup, your directory should look like:
```
fresh/
├── SadTalker/                 # Main SadTalker code
│   ├── checkpoints/          # Downloaded models
│   ├── src/                  # Source code
│   ├── inference.py          # Command line interface
│   └── launcher.py           # Web interface
├── requirements.txt          # Python dependencies
├── setup.bat                # Windows setup script
├── setup.ps1                # PowerShell setup script
├── test_setup.py            # Setup verification
├── test_sadtalker.py        # Test runner
├── your_image.jpg           # Your test image
└── your_audio.wav           # Your test audio
```

## ⚙️ Configuration Options

### Video Quality
- `--size 256`: Standard quality (faster)
- `--size 512`: High quality (slower)

### Face Enhancement
- `--enhancer gfpgan`: Best quality (slower)
- `--enhancer RestoreFormer`: Alternative enhancer
- No enhancer: Fastest processing

### Expression Control
- `--expression_scale 0.5`: Subtle expressions
- `--expression_scale 1.0`: Normal expressions
- `--expression_scale 2.0`: Exaggerated expressions

### Pose Styles
- `--pose_style 0-45`: Different head poses
- Try different values for variety

## 🔧 Troubleshooting

### Common Issues

1. **"CUDA out of memory"**
   ```bash
   # Reduce batch size
   python SadTalker/inference.py --batch_size 1
   ```

2. **"FFmpeg not found"**
   ```bash
   # Install FFmpeg
   conda install ffmpeg
   ```

3. **"Model files not found"**
   ```bash
   # Re-download models
   bash SadTalker/scripts/download_models.sh
   ```

4. **"Face detection failed"**
   ```bash
   # Try different preprocessing
   python SadTalker/inference.py --preprocess resize
   ```

### Performance Tips

- **GPU**: Use CUDA for 5-10x faster processing
- **Memory**: Use `--size 256` if you have limited VRAM
- **Quality**: Enable `--enhancer gfpgan` for best results
- **Speed**: Disable enhancer for fastest processing

## 📊 Expected Results

With a good quality image and clear audio, you should get:
- **Processing time**: 30 seconds - 5 minutes (depending on hardware)
- **Output**: MP4 video file with synchronized lip movements
- **Quality**: Realistic talking face animation

## 🆘 Need Help?

1. Run the test script: `python test_setup.py`
2. Check the [FAQ](SadTalker/docs/FAQ.md)
3. Join the [Discord community](https://discord.gg/rrayYqZ4tf)
4. Open an issue on GitHub

## 🎉 Success!

Once everything is working, you can:
- Use the web interface for easy experimentation
- Batch process multiple files
- Integrate SadTalker into your own projects
- Share your results with the community

Happy talking face generation! 🎭 