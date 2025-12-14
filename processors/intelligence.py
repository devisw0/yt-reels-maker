import sys
import os
import json
import ollama
from pathlib import Path
import re

# Multiple path attempts for faster-whisper
whisper_paths = [
    r'C:\Users\Devan\Desktop\062425_UB',
    r'C:\Users\Devan\Desktop\062425_UB\faster-whisper-large-v2',
]

for path in whisper_paths:
    if os.path.exists(path):
        sys.path.insert(0, path)

try:
    from faster_whisper import WhisperModel
except ImportError:
    print("ERROR: Cannot import faster_whisper")
    print("Attempted paths:", whisper_paths)
    print("Please ensure faster-whisper is installed or the path is correct")
    raise

class ViralSegmentFinder:
    def __init__(self, model_path=r"C:\Users\Devan\Desktop\062425_UB\faster-whisper-large-v2"):
        if not os.path.exists(model_path):
            print(f"WARNING: Model path does not exist: {model_path}")
            print("Attempting to load anyway...")
        
        print(f"Loading Whisper model from {model_path}")
        # Try different compute types if int8 fails
        try:
            self.whisper_model = WhisperModel(model_path, device="cpu", compute_type="int8")
        except:
            print("int8 failed, trying float16...")
            self.whisper_model = WhisperModel(model_path, device="cpu", compute_type="float16")
        
        self.ollama_model = "llama3.2:3b"
    
    def transcribe_video(self, video_path):
        """Transcribe video using faster-whisper"""
        print(f"Transcribing: {video_path}")
        segments, info = self.whisper_model.transcribe(video_path, beam_size=5)
        
        transcript = []
        for segment in segments:
            transcript.append({
                'start': segment.start,
                'end': segment.end,
                'text': segment.text
            })
        
        return transcript
    
    def find_viral_segment(self, transcript, target_duration=30):
        """Use Ollama to find the most viral segment"""
        
        # Combine transcript into text
        full_text = "\n".join([
            f"[{seg['start']:.1f}s - {seg['end']:.1f}s]: {seg['text']}"
            for seg in transcript
        ])
        
        prompt = f"""Analyze this video transcript and identify the most viral/funny/engaging {target_duration}-second segment.

Transcript:
{full_text}

Return ONLY a JSON object with this exact format:
{{
    "start_time": <start_seconds>,
    "end_time": <end_seconds>,
    "reason": "<brief reason why this segment is viral>"
}}

The segment should be approximately {target_duration} seconds long."""

        try:
            response = ollama.chat(
                model=self.ollama_model,
                messages=[{'role': 'user', 'content': prompt}]
            )
            
            result_text = response['message']['content']
            
            # Extract JSON from response
            json_match = re.search(r'\{[^}]+\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result['start_time'], result['end_time'], result['reason']
            
        except Exception as e:
            print(f"Ollama error: {e}, using fallback")
        
        # Fallback: use middle segment
        if transcript:
            total_duration = transcript[-1]['end']
            start = max(0, (total_duration - target_duration) / 2)
            end = start + target_duration
            return start, end, "Fallback: middle segment selected"
        
        return 0, target_duration, "Fallback: start of video"