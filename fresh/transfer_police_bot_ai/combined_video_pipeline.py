#!/usr/bin/env python3
"""
Combined SadTalker + Wav2Lip Pipeline
Generates talking head video and enhances lip sync in one command
"""

import os
import sys
import argparse
import shutil
import tempfile
from pathlib import Path

# Add paths for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sadtalker_dir = os.path.join(current_dir, 'sadtalker')
wav2lip_dir = os.path.join(current_dir, 'wav2lip')

sys.path.append(sadtalker_dir)
sys.path.append(wav2lip_dir)

def run_sadtalker(source_image, audio_file, output_dir, device='cuda'):
    """Run SadTalker to generate initial talking head video"""
    print("🎭 Step 1: Running SadTalker for talking head generation...")
    
    # Import SadTalker modules
    from glob import glob
    import torch
    from time import strftime
    
    sys.path.append(os.path.join(sadtalker_dir, 'src'))
    from src.utils.preprocess import CropAndExtract
    from src.test_audio2coeff import Audio2Coeff  
    from src.facerender.animate import AnimateFromCoeff
    from src.utils.init_path import init_path
    
    # Create timestamped output directory
    timestamp = strftime("%Y_%m_%d_%H.%M.%S")
    save_dir = os.path.join(output_dir, f"sadtalker_{timestamp}")
    os.makedirs(save_dir, exist_ok=True)
    
    # SadTalker parameters
    checkpoint_dir = os.path.join(sadtalker_dir, 'checkpoints')
    config_dir = os.path.join(sadtalker_dir, 'src', 'config')
    size = 256
    
    # Initialize paths and models
    sadtalker_paths = init_path(checkpoint_dir, config_dir, size, False, 'crop')
    
    preprocess_model = CropAndExtract(sadtalker_paths, device)
    audio_to_coeff = Audio2Coeff(sadtalker_paths, device)
    animate_from_coeff = AnimateFromCoeff(sadtalker_paths, device)
    
    # Process image
    first_frame_dir = os.path.join(save_dir, 'first_frame_dir')
    os.makedirs(first_frame_dir, exist_ok=True)
    
    print('📸 Extracting 3DMM from source image...')
    first_coeff_path, crop_pic_path, crop_info = preprocess_model.generate(
        source_image, first_frame_dir, 'crop', source_image_flag=True, pic_size=size
    )
    
    if first_coeff_path is None:
        raise ValueError("❌ Cannot extract coefficients from input image")
    
    # Process audio
    print('🎵 Processing audio coefficients...')
    batch = {'coeff_3dmm': first_coeff_path, 'audio_path': audio_file, 'length': 1}
    coeff_path = audio_to_coeff.generate(batch, save_dir, 0, None)
    
    # Generate video
    print('🎬 Generating talking head video...')
    batch = {
        'coeff_3dmm_path': coeff_path, 
        'crop_pic_path': crop_pic_path,
        'first_coeff_path': first_coeff_path,
        'crop_info': crop_info
    }
    
    gen_path = animate_from_coeff.generate(batch, save_dir, crop_pic_path, crop_info, 
                                         enhancer='gfpgan', background_enhancer=None, 
                                         preprocess='crop', img_size=size)
    
    print(f"✅ SadTalker completed! Video saved to: {gen_path}")
    return gen_path

def run_wav2lip(face_video, audio_file, output_file, device='cuda'):
    """Run Wav2Lip to enhance lip synchronization"""
    print("👄 Step 2: Running Wav2Lip for lip sync enhancement...")
    
    # Import Wav2Lip modules
    import numpy as np
    import cv2
    import torch
    from tqdm import tqdm
    
    sys.path.append(wav2lip_dir)
    import audio
    from models import Wav2Lip
    import face_detection
    
    # Wav2Lip parameters
    checkpoint_path = os.path.join(wav2lip_dir, 'Wav2Lip-SD-NOGAN.pt')
    img_size = 96
    face_det_batch_size = 16
    wav2lip_batch_size = 128
    pads = [0, 10, 0, 0]
    resize_factor = 1
    crop = [0, -1, 0, -1]
    
    # Create temp directory
    temp_dir = os.path.join(wav2lip_dir, 'temp')
    os.makedirs(temp_dir, exist_ok=True)
    
    def _load(checkpoint_path):
        if device == 'cuda':
            checkpoint = torch.load(checkpoint_path)
        else:
            checkpoint = torch.load(checkpoint_path, map_location=lambda storage, loc: storage)
        return checkpoint

    def load_model(path):
        model = Wav2Lip()
        print(f"Loading checkpoint from: {path}")
        checkpoint = _load(path)
        
        if hasattr(checkpoint, 'forward'):
            model = checkpoint
        else:
            s = checkpoint["state_dict"]
            new_s = {}
            for k, v in s.items():
                new_s[k.replace('module.', '')] = v
            model.load_state_dict(new_s)
        
        model = model.to(device)
        return model.eval()

    def face_detect(images):
        detector = face_detection.FaceAlignment(face_detection.LandmarksType._2D, 
                                              flip_input=False, device=device)
        batch_size = face_det_batch_size
        
        while True:
            predictions = []
            try:
                for i in tqdm(range(0, len(images), batch_size)):
                    predictions.extend(detector.get_detections_for_batch(np.array(images[i:i + batch_size])))
            except RuntimeError:
                if batch_size == 1: 
                    raise RuntimeError('Image too big for face detection. Try --resize_factor')
                batch_size //= 2
                print(f'Reducing batch size to: {batch_size}')
                continue
            break

        results = []
        pady1, pady2, padx1, padx2 = pads
        for rect, image in zip(predictions, images):
            if rect is None:
                raise ValueError('Face not detected! Ensure video contains faces in all frames.')

            y1 = max(0, rect[1] - pady1)
            y2 = min(image.shape[0], rect[3] + pady2)
            x1 = max(0, rect[0] - padx1)
            x2 = min(image.shape[1], rect[2] + padx2)
            
            results.append([x1, y1, x2, y2])

        boxes = np.array(results)
        results = [[image[y1: y2, x1:x2], (y1, y2, x1, x2)] for image, (x1, y1, x2, y2) in zip(images, boxes)]
        
        del detector
        return results

    # Load video
    if not os.path.isfile(face_video):
        raise ValueError(f'Video file not found: {face_video}')
    
    video_stream = cv2.VideoCapture(face_video)
    fps = video_stream.get(cv2.CAP_PROP_FPS)
    
    print('🎬 Reading video frames...')
    full_frames = []
    while True:
        still_reading, frame = video_stream.read()
        if not still_reading:
            video_stream.release()
            break
        if resize_factor > 1:
            frame = cv2.resize(frame, (frame.shape[1]//resize_factor, frame.shape[0]//resize_factor))

        y1, y2, x1, x2 = crop
        if x2 == -1: x2 = frame.shape[1]
        if y2 == -1: y2 = frame.shape[0]

        frame = frame[y1:y2, x1:x2]
        full_frames.append(frame)

    print(f"📊 Loaded {len(full_frames)} frames for processing")

    # Load audio
    if not audio_file.endswith('.wav'):
        print('🎵 Converting audio to WAV...')
        temp_audio = os.path.join(temp_dir, 'temp.wav')
        command = f'ffmpeg -y -i "{audio_file}" -strict -2 "{temp_audio}"'
        os.system(command)
        audio_file = temp_audio

    wav = audio.load_wav(audio_file, 16000)
    mel = audio.melspectrogram(wav)
    
    if np.isnan(mel.reshape(-1)).sum() > 0:
        raise ValueError('Mel spectrogram contains NaN values')

    mel_chunks = []
    mel_step_size = 16
    i = 0
    while True:
        start_idx = i * mel_step_size
        if start_idx + mel_step_size > len(mel[0]):
            mel_chunks.append(mel[:, len(mel[0]) - mel_step_size:])
            break
        mel_chunks.append(mel[:, start_idx:start_idx + mel_step_size])
        i += 1

    print(f"🎵 Audio chunks: {len(mel_chunks)}, Video frames: {len(full_frames)}")

    # Prepare data generator
    def datagen(frames, mels):
        img_batch, mel_batch, frame_batch, coords_batch = [], [], [], []
        
        face_det_results = face_detect(frames)

        for i, m in enumerate(mels):
            idx = i % len(frames)
            frame_to_save = frames[idx].copy()
            face, coords = face_det_results[idx].copy()

            face = cv2.resize(face, (img_size, img_size))
                
            img_batch.append(face)
            mel_batch.append(m)
            frame_batch.append(frame_to_save)
            coords_batch.append(coords)

            if len(img_batch) >= wav2lip_batch_size:
                img_batch, mel_batch = np.asarray(img_batch), np.asarray(mel_batch)

                img_masked = img_batch.copy()
                img_masked[:, img_size//2:] = 0

                img_batch = np.concatenate((img_masked, img_batch), axis=3) / 255.
                mel_batch = np.reshape(mel_batch, [len(mel_batch), mel_batch.shape[1], mel_batch.shape[2], 1])

                yield img_batch, mel_batch, frame_batch, coords_batch
                img_batch, mel_batch, frame_batch, coords_batch = [], [], [], []

        if len(img_batch) > 0:
            img_batch, mel_batch = np.asarray(img_batch), np.asarray(mel_batch)

            img_masked = img_batch.copy()
            img_masked[:, img_size//2:] = 0

            img_batch = np.concatenate((img_masked, img_batch), axis=3) / 255.
            mel_batch = np.reshape(mel_batch, [len(mel_batch), mel_batch.shape[1], mel_batch.shape[2], 1])

            yield img_batch, mel_batch, frame_batch, coords_batch

    # Process video
    gen = datagen(full_frames.copy(), mel_chunks)
    
    frame_h, frame_w = full_frames[0].shape[:-1]
    temp_output = os.path.join(temp_dir, 'result.avi')
    out = cv2.VideoWriter(temp_output, cv2.VideoWriter.fourcc(*'DIVX'), fps, (frame_w, frame_h))

    print('🚀 Processing with Wav2Lip model...')
    for i, (img_batch, mel_batch, frames, coords) in enumerate(tqdm(gen, 
                                            total=int(np.ceil(float(len(mel_chunks))/wav2lip_batch_size)))):
        if i == 0:
            model = load_model(checkpoint_path)
            print("✅ Model loaded successfully")

        img_batch = torch.FloatTensor(np.transpose(img_batch, (0, 3, 1, 2))).to(device)
        mel_batch = torch.FloatTensor(np.transpose(mel_batch, (0, 3, 1, 2))).to(device)

        with torch.no_grad():
            pred = model(mel_batch, img_batch)

        pred = pred.cpu().numpy().transpose(0, 2, 3, 1) * 255.
        
        for p, f, c in zip(pred, frames, coords):
            y1, y2, x1, x2 = c
            p = p.astype(np.uint8)

            f[y1:y2, x1:x2] = p
            out.write(f)

    out.release()

    # Convert to final format
    print('🎬 Converting to final video format...')
    command = f'ffmpeg -y -i "{temp_output}" -i "{audio_file}" -strict -2 -q:v 1 "{output_file}"'
    os.system(command)
    
    # Cleanup
    if os.path.exists(temp_output):
        os.remove(temp_output)
    
    print(f"✅ Wav2Lip completed! Enhanced video saved to: {output_file}")
    return output_file

def main():
    parser = argparse.ArgumentParser(description='Combined SadTalker + Wav2Lip Pipeline')
    
    parser.add_argument('--source_image', type=str, required=True,
                       help='Path to source image (avatar)')
    parser.add_argument('--audio', type=str, required=True,
                       help='Path to audio file')
    parser.add_argument('--output', type=str, required=True,
                       help='Path for final output video')
    parser.add_argument('--device', type=str, default='cuda',
                       help='Device to use (cuda/cpu)')
    parser.add_argument('--temp_dir', type=str, default='temp',
                       help='Temporary directory for intermediate files')
    
    args = parser.parse_args()
    
    # Validate inputs
    if not os.path.exists(args.source_image):
        raise FileNotFoundError(f"Source image not found: {args.source_image}")
    if not os.path.exists(args.audio):
        raise FileNotFoundError(f"Audio file not found: {args.audio}")
    
    # Create output directory
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    # Create temp directory
    temp_dir = os.path.abspath(args.temp_dir)
    os.makedirs(temp_dir, exist_ok=True)
    
    print("🚀 Starting Combined Video Generation Pipeline...")
    print(f"📸 Source Image: {args.source_image}")
    print(f"🎵 Audio File: {args.audio}")
    print(f"🎬 Output Video: {args.output}")
    print(f"💻 Device: {args.device}")
    
    try:
        # Step 1: Run SadTalker
        sadtalker_output = run_sadtalker(args.source_image, args.audio, temp_dir, args.device)
        
        # Step 2: Run Wav2Lip
        final_output = run_wav2lip(sadtalker_output, args.audio, args.output, args.device)
        
        print(f"\n🎉 Pipeline completed successfully!")
        print(f"📽️ Final video: {final_output}")
        
        # Cleanup intermediate files
        if os.path.exists(sadtalker_output):
            sadtalker_dir = os.path.dirname(sadtalker_output)
            if 'sadtalker_' in sadtalker_dir:
                shutil.rmtree(sadtalker_dir, ignore_errors=True)
                print("🧹 Cleaned up intermediate files")
        
    except Exception as e:
        print(f"❌ Pipeline failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
