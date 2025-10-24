#!/usr/bin/env python3
"""
AI Avatar Chatbot Pipeline
Combines: Mistral (Ollama) → F5-TTS → SadTalker → Wav2Lip
"""

import os
import sys
import json
import time
import subprocess
import requests
from pathlib import Path
import tempfile
import shutil
from typing import Optional, Dict, Any

# Add paths to system
sys.path.append('SadTalker/src')
sys.path.append('Wav2Lip')

class AvatarPipeline:
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or self._default_config()
        self.setup_paths()
        self.setup_ollama()
        
    def _default_config(self) -> Dict[str, Any]:
        return {
            "ollama": {
                "base_url": "http://localhost:11434",
                "model": "mistral:7b",
                "timeout": 30
            },
            "f5_tts": {
                "enabled": True,
                "model_path": "f5_tts/models",
                "output_dir": "temp/audio"
            },
            "sadtalker": {
                "enabled": True,
                "checkpoint_path": "SadTalker/checkpoints",
                "output_dir": "temp/video",
                "source_image": "avatar_assets/default_avatar.png"
            },
            "wav2lip": {
                "enabled": True,
                "model_path": "Wav2Lip/checkpoints",
                "output_dir": "temp/final"
            },
            "output": {
                "final_dir": "output",
                "temp_dir": "temp"
            }
        }
    
    def setup_paths(self):
        """Create necessary directories"""
        for path in [
            self.config["f5_tts"]["output_dir"],
            self.config["sadtalker"]["output_dir"], 
            self.config["wav2lip"]["output_dir"],
            self.config["output"]["final_dir"],
            self.config["output"]["temp_dir"]
        ]:
            Path(path).mkdir(parents=True, exist_ok=True)
    
    def setup_ollama(self):
        """Verify Ollama is running and model is available"""
        try:
            # Check if Ollama is running
            response = requests.get(f"{self.config['ollama']['base_url']}/api/tags", timeout=5)
            if response.status_code != 200:
                raise Exception("Ollama is not running")
            
            # Check if model is available
            models = response.json().get("models", [])
            model_name = self.config["ollama"]["model"]
            if not any(model["name"] == model_name for model in models):
                print(f"Model {model_name} not found. Available models:")
                for model in models:
                    print(f"  - {model['name']}")
                print(f"\nTo install {model_name}, run: ollama pull {model_name}")
                raise Exception(f"Model {model_name} not available")
                
            print(f"✅ Ollama setup complete - using model: {model_name}")
            
        except Exception as e:
            print(f"❌ Ollama setup failed: {e}")
            print("Please ensure Ollama is running: ollama serve")
            raise
    
    def generate_response(self, user_input: str) -> str:
        """Generate response using Mistral via Ollama"""
        try:
            payload = {
                "model": self.config["ollama"]["model"],
                "prompt": f"You are a helpful AI assistant. Respond to: {user_input}",
                "stream": False
            }
            
            response = requests.post(
                f"{self.config['ollama']['base_url']}/api/generate",
                json=payload,
                timeout=self.config["ollama"]["timeout"]
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "I'm sorry, I couldn't generate a response.")
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error generating response: {e}")
            return "I'm sorry, there was an error processing your request."
    
    def text_to_speech(self, text: str) -> Optional[str]:
        """Convert text to speech using F5-TTS"""
        if not self.config["f5_tts"]["enabled"]:
            print("⚠️ F5-TTS disabled in config")
            return None
            
        try:
            # For now, we'll use a placeholder
            # TODO: Implement actual F5-TTS integration
            output_path = os.path.join(
                self.config["f5_tts"]["output_dir"], 
                f"tts_{int(time.time())}.wav"
            )
            
            # Placeholder: create a simple audio file
            # In real implementation, this would call F5-TTS
            print(f"🎵 Generating audio for: {text[:50]}...")
            
            # For testing, we'll create a dummy file
            with open(output_path, 'w') as f:
                f.write("placeholder")
            
            return output_path
            
        except Exception as e:
            print(f"❌ Error in text-to-speech: {e}")
            return None
    
    def generate_talking_head(self, audio_path: str, image_path: str) -> Optional[str]:
        """Generate talking head video using SadTalker"""
        if not self.config["sadtalker"]["enabled"]:
            print("⚠️ SadTalker disabled in config")
            return None
            
        try:
            output_path = os.path.join(
                self.config["sadtalker"]["output_dir"],
                f"sadtalker_{int(time.time())}.mp4"
            )
            
            # Import SadTalker inference
            from inference import SadTalker
            import torch
            
            # Initialize SadTalker
            sad_talker = SadTalker(
                checkpoint_path=self.config["sadtalker"]["checkpoint_path"],
                config_path="SadTalker/src/config",
                device="cuda" if torch.cuda.is_available() else "cpu"
            )
            
            # Generate video
            print(f"🎬 Generating talking head video...")
            result = sad_talker.animate(
                source_image=image_path,
                driven_audio=audio_path,
                output_path=output_path
            )
            
            return output_path if result else None
            
        except Exception as e:
            print(f"❌ Error in SadTalker: {e}")
            return None
    
    def enhance_lip_sync(self, video_path: str, audio_path: str) -> Optional[str]:
        """Enhance lip synchronization using Wav2Lip"""
        if not self.config["wav2lip"]["enabled"]:
            print("⚠️ Wav2Lip disabled in config")
            return video_path
            
        try:
            output_path = os.path.join(
                self.config["wav2lip"]["output_dir"],
                f"wav2lip_{int(time.time())}.mp4"
            )
            
            # Import Wav2Lip inference
            from inference import Wav2Lip
            
            # Initialize Wav2Lip
            wav2lip = Wav2Lip(
                model_path=self.config["wav2lip"]["model_path"],
                device="cuda" if torch.cuda.is_available() else "cpu"
            )
            
            # Enhance lip sync
            print(f"👄 Enhancing lip synchronization...")
            result = wav2lip.enhance(
                video_path=video_path,
                audio_path=audio_path,
                output_path=output_path
            )
            
            return output_path if result else video_path
            
        except Exception as e:
            print(f"❌ Error in Wav2Lip: {e}")
            return video_path
    
    def run_pipeline(self, user_input: str) -> Optional[str]:
        """Run the complete pipeline"""
        print(f"\n🤖 Processing: {user_input}")
        print("=" * 50)
        
        try:
            # Step 1: Generate response
            print("1️⃣ Generating AI response...")
            response = self.generate_response(user_input)
            print(f"Response: {response}")
            
            # Step 2: Text to Speech
            print("\n2️⃣ Converting to speech...")
            audio_path = self.text_to_speech(response)
            if not audio_path:
                print("❌ Failed to generate audio")
                return None
            
            # Step 3: Generate talking head
            print("\n3️⃣ Generating talking head video...")
            image_path = self.config["sadtalker"]["source_image"]
            video_path = self.generate_talking_head(audio_path, image_path)
            if not video_path:
                print("❌ Failed to generate video")
                return None
            
            # Step 4: Enhance lip sync
            print("\n4️⃣ Enhancing lip synchronization...")
            final_video = self.enhance_lip_sync(video_path, audio_path)
            
            # Step 5: Move to final output
            if final_video and final_video != video_path:
                final_output = os.path.join(
                    self.config["output"]["final_dir"],
                    f"avatar_response_{int(time.time())}.mp4"
                )
                shutil.move(final_video, final_output)
                final_video = final_output
            
            print(f"\n✅ Pipeline complete! Output: {final_video}")
            return final_video
            
        except Exception as e:
            print(f"❌ Pipeline failed: {e}")
            return None
    
    def cleanup_temp(self):
        """Clean up temporary files"""
        try:
            temp_dir = self.config["output"]["temp_dir"]
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
                os.makedirs(temp_dir)
            print("🧹 Temporary files cleaned up")
        except Exception as e:
            print(f"⚠️ Cleanup failed: {e}")


def main():
    """Main function for testing the pipeline"""
    print("🚀 AI Avatar Chatbot Pipeline")
    print("=" * 40)
    
    # Initialize pipeline
    pipeline = AvatarPipeline()
    
    # Test the pipeline
    while True:
        try:
            user_input = input("\n💬 Enter your message (or 'quit' to exit): ")
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
                
            if not user_input.strip():
                continue
                
            # Run pipeline
            result = pipeline.run_pipeline(user_input)
            
            if result:
                print(f"\n🎉 Success! Check the output video: {result}")
            else:
                print("\n❌ Pipeline failed. Check the logs above.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
    
    # Cleanup
    pipeline.cleanup_temp()


if __name__ == "__main__":
    main() 