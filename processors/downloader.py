import yt_dlp
import os
from pathlib import Path

class VideoDownloader:
    def __init__(self, download_folder="downloads"):
        self.download_folder = Path(download_folder)
        self.download_folder.mkdir(exist_ok=True)
        
    def download_video(self, url):
        """Download video and audio from YouTube URL"""
        output_path = self.download_folder / "%(title)s.%(ext)s"
        
        ydl_opts = {
            'format': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
            'outtmpl': str(output_path),
            'merge_output_format': 'mp4',
            'quiet': False,
            'no_warnings': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            # Replace extension with mp4
            filename = filename.rsplit('.', 1)[0] + '.mp4'
            return filename, info.get('duration', 0)