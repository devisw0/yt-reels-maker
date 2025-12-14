import os
import sys
from dotenv import load_dotenv
from processors.youtube_finder import YouTubeVideoFinder
from main import main as process_video
import argparse

load_dotenv()

def auto_find_and_process():
    """Automatically find trending videos and create shorts"""
    
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        print("❌ Error: YOUTUBE_API_KEY not found in .env file")
        print("\nTo get an API key:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a project")
        print("3. Enable YouTube Data API v3")
        print("4. Create credentials (API key)")
        print("5. Add to .env: YOUTUBE_API_KEY=your_key_here")
        return 1
    
    print("\n🔍 Searching for viral video candidates...\n")
    
    finder = YouTubeVideoFinder(api_key)
    
    # Search trending videos
    videos = finder.find_best_video([
        "podcast funny moments",
        "podcast highlights",
        "comedy clips",
        "funny moments compilation"
    ])
    
    if not videos:
        print("❌ No videos found. Try adjusting search criteria.")
        return 1
    
    # Display results
    finder.display_results(videos)
    
    # Let user choose
    print("\nSelect a video to process (1-10) or 0 to exit: ", end="")
    choice = input().strip()
    
    if choice == "0":
        print("👋 Exiting...")
        return 0
    
    try:
        index = int(choice) - 1
        if index < 0 or index >= len(videos):
            print("❌ Invalid selection")
            return 1
        
        selected = videos[index]
        print(f"\n✅ Selected: {selected['title']}")
        print(f"📹 Processing {selected['url']}...\n")
        
        # Process the video using main pipeline
        sys.argv = ['auto_find.py', selected['url'], '-o', f"viral_{selected['video_id']}.mp4"]
        return process_video()
        
    except ValueError:
        print("❌ Invalid input")
        return 1

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Auto-find and process viral videos")
    parser.add_argument("--search", "-s", help="Custom search query", default=None)
    parser.add_argument("--auto", "-a", action="store_true", help="Automatically process top result")
    
    args = parser.parse_args()
    
    sys.exit(auto_find_and_process())