import sys
import os

print("Testing imports...")

try:
    import yt_dlp
    print("✅ yt-dlp installed")
except ImportError:
    print("❌ yt-dlp not found")

try:
    import moviepy
    print("✅ moviepy installed")
except ImportError:
    print("❌ moviepy not found")

try:
    import cv2
    print("✅ opencv-python installed")
except ImportError:
    print("❌ opencv-python not found")

try:
    import ollama
    print("✅ ollama installed")
    # Test ollama connection
    try:
        models = ollama.list()
        print(f"   Available models: {[m['name'] for m in models['models']]}")
    except:
        print("   ⚠️ Ollama server not running. Start with: ollama serve")
except ImportError:
    print("❌ ollama not found")

# Test faster-whisper
sys.path.insert(0, r'C:\Users\Devan\Desktop\062425_UB')
try:
    from faster_whisper import WhisperModel
    print("✅ faster-whisper found at specified path")
except ImportError:
    print("❌ faster-whisper not found at C:\\Users\\Devan\\Desktop\\062425_UB")

# Check folders
for folder in ['backgrounds', 'downloads', 'output']:
    if os.path.exists(folder):
        print(f"✅ /{folder} folder exists")
    else:
        print(f"⚠️ /{folder} folder missing - will be created on first run")

print("\n🎮 IMPORTANT: Add MP4 gameplay videos to /backgrounds folder!")
print("💡 Start Ollama with: ollama serve")
print("🚀 Run with: python main.py <youtube-url>")