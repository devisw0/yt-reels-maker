import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import argparse

from processors.downloader import VideoDownloader
from processors.intelligence import ViralSegmentFinder
from processors.editor import VideoEditor

# Load environment variables
load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="Create viral YouTube Shorts from any video")
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument("--output", "-o", help="Output filename", default="viral_short.mp4")
    parser.add_argument("--duration", "-d", type=int, help="Target duration in seconds", default=30)
    
    args = parser.parse_args()
    
    print("\n🎬 Viral Video Pipeline Started\n" + "="*50)
    
    # Initialize components
    print("\n📥 Step 1: Initializing downloader...")
    downloader = VideoDownloader(os.getenv("DOWNLOADS_FOLDER", "downloads"))
    
    print("\n🧠 Step 2: Initializing AI models...")
    ai = ViralSegmentFinder(os.getenv("FASTER_WHISPER_MODEL_PATH"))
    
    print("\n✂️ Step 3: Initializing video editor...")
    editor = VideoEditor(
        os.getenv("BACKGROUNDS_FOLDER", "backgrounds"),
        os.getenv("OUTPUT_FOLDER", "output")
    )
    
    try:
        # Download video
        print(f"\n📥 Step 4: Downloading video from {args.url}")
        video_path, duration = downloader.download_video(args.url)
        print(f"✅ Downloaded: {video_path} (Duration: {duration:.1f}s)")
        
        # Transcribe video
        print("\n📝 Step 5: Transcribing video...")
        transcript = ai.transcribe_video(video_path)
        print(f"✅ Transcribed {len(transcript)} segments")
        
        # Find viral segment
        print("\n🔍 Step 6: Analyzing for viral content...")
        start_time, end_time, reason = ai.find_viral_segment(transcript, args.duration)
        print(f"✅ Found viral segment: {start_time:.1f}s - {end_time:.1f}s")
        print(f"   Reason: {reason}")
        
        # Create final video
        print("\n🎥 Step 7: Creating viral short...")
        output_path = editor.create_viral_short(
            video_path, 
            start_time, 
            end_time,
            args.output
        )
        
        print(f"\n✅ SUCCESS! Video created: {output_path}")
        print(f"   Duration: {(end_time - start_time) / 1.05:.1f}s (after 1.05x speed)")
        print("\n💡 Tip: Add gameplay videos to /backgrounds folder for better results!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if not os.path.exists("backgrounds"):
    os.makedirs("backgrounds")
    print("⚠️ Created 'backgrounds' folder. Please put .mp4 files inside it!")

if __name__ == "__main__":
    sys.exit(main())