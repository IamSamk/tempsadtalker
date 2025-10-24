# SadTalker 2025 Setup

This repository contains an updated setup for SadTalker, optimized for 2025 with current Python and package versions.

## What is SadTalker?

SadTalker is a state-of-the-art talking face animation system that can generate realistic talking head videos from a single portrait image and audio input. It was originally developed by the OpenTalker team and published at CVPR 2023.

## Features

- **Single Image Input**: Works with just one portrait photo
- **Audio-Driven Animation**: Synchronizes lip movements with audio
- **High Quality Output**: Generates realistic talking face videos
- **Multiple Modes**: Supports still, reference, and resize modes
- **Face Enhancement**: Optional GFPGAN face enhancement
- **Full Body Support**: Can animate full body images

## Quick Setup for 2025

### Prerequisites

- Python 3.8 or higher
- CUDA-compatible GPU (recommended) or CPU
- FFmpeg installed on your system

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/OpenTalker/SadTalker.git
   cd SadTalker
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv sadtalker_env
   # On Windows:
   sadtalker_env\Scripts\activate
   # On Linux/Mac:
   source sadtalker_env/bin/activate
   ```

3. **Install PyTorch (with CUDA support if available):**
   ```bash
   # For CUDA 11.8+
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   
   # For CPU only:
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
   ```

4. **Install SadTalker requirements:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Install FFmpeg:**
   ```bash
   # On Windows (using conda):
   conda install ffmpeg
   
   # On Ubuntu/Debian:
   sudo apt update && sudo apt install ffmpeg
   
   # On macOS:
   brew install ffmpeg
   ```

### Download Models

Run the download script to get all required models:

```bash
# On Linux/macOS:
bash scripts/download_models.sh

# On Windows (using Git Bash or WSL):
bash scripts/download_models.sh
```

Alternatively, you can manually download models from:
- [GitHub Releases](https://github.com/OpenTalker/SadTalker/releases)
- [Hugging Face](https://huggingface.co/vinthony/SadTalker)

## Usage

### Command Line Interface

Basic usage with an image and audio file:

```bash
python inference.py --driven_audio path/to/audio.wav --source_image path/to/image.jpg
```

Advanced options:

```bash
python inference.py \
    --driven_audio path/to/audio.wav \
    --source_image path/to/image.jpg \
    --result_dir ./results \
    --enhancer gfpgan \
    --size 512 \
    --pose_style 0
```

### Web Interface

Launch the Gradio web interface:

```bash
python launcher.py
```

Then open your browser to the provided URL (usually `http://localhost:7860`).

### Python API

```python
from src.utils.preprocess import CropAndExtract
from src.test_audio2coeff import Audio2Coeff
from src.facerender.animate import AnimateFromCoeff

# Initialize models
preprocess_model = CropAndExtract(sadtalker_paths, device)
audio_to_coeff = Audio2Coeff(sadtalker_paths, device)
animate_from_coeff = AnimateFromCoeff(sadtalker_paths, device)

# Process image and audio
# ... (see inference.py for full example)
```

## Parameters

- `--driven_audio`: Path to the input audio file
- `--source_image`: Path to the source portrait image
- `--result_dir`: Directory to save results
- `--enhancer`: Face enhancement method (`gfpgan`, `RestoreFormer`)
- `--size`: Output video size (256 or 512)
- `--pose_style`: Pose style (0-45)
- `--expression_scale`: Expression intensity (0.0-2.0)
- `--preprocess`: Image preprocessing method (`crop`, `extcrop`, `resize`, `full`, `extfull`)

## Troubleshooting

### Common Issues

1. **CUDA out of memory**: Reduce batch size or use CPU mode
2. **FFmpeg not found**: Install FFmpeg and ensure it's in PATH
3. **Model download fails**: Check internet connection or download manually
4. **Face detection fails**: Try different preprocessing methods

### Performance Tips

- Use GPU for faster processing
- Reduce batch size if memory is limited
- Use smaller image sizes for faster generation
- Enable face enhancement for better quality

## Model Information

The system uses several pre-trained models:
- **MappingNet**: Generates motion coefficients from audio
- **Face Renderer**: Renders talking face videos
- **GFPGAN**: Face enhancement (optional)
- **Face Detection**: Extracts facial landmarks

## License

This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.

## Citation

If you use SadTalker in your research, please cite:

```bibtex
@inproceedings{zhang2023sadtalker,
  title={SadTalker: Learning Realistic 3D Motion Coefficients for Stylized Audio-Driven Single Image Talking Face Animation},
  author={Zhang, Wenxuan and Cun, Xiaodong and Wang, Xuan and Zhang, Yong and Shen, Xi and Guo, Yu and Shan, Ying and Wang, Fei},
  booktitle={Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition},
  year={2023}
}
```

## Acknowledgments

- Original SadTalker implementation by OpenTalker team
- Face enhancement models from GFPGAN
- Audio processing libraries (librosa, pydub)
- Computer vision libraries (OpenCV, face_alignment)

## Support

For issues and questions:
- Check the [FAQ](docs/FAQ.md)
- Open an issue on GitHub
- Join the [Discord community](https://discord.gg/rrayYqZ4tf) 