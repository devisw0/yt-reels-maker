import sys
import os
import json
import ollama
from pathlib import Path
import re
import json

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
    # ... rest of the class remains the same