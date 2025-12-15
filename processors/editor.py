from moviepy import VideoFileClip, ColorClip, TextClip, CompositeVideoClip, clips_array
import random
from pathlib import Path
import numpy as np

class VideoEditor:
    def __init__(self, backgrounds_folder="backgrounds", output_folder="output"):
        self.backgrounds_folder = Path(backgrounds_folder)
        self.output_folder = Path(output_folder)
        self.backgrounds_folder.mkdir(exist_ok=True)
        self.output_folder.mkdir(exist_ok=True)
        
    def create_viral_short(self, video_path, start_time, end_time, output_name="viral_short.mp4"):
        """Create a 9:16 split-screen vertical video"""
        
        # Load and clip the main video
        main_video = VideoFileClip(video_path).subclipped(start_time, end_time)
        
        # Speed up by 1.05x
        main_video = main_video.with_speed_scaled(1.05)
        
        # Get duration after speed change
        duration = main_video.duration
        
        # Target dimensions for vertical short (9:16)
        target_width = 1080
        target_height = 1920
        half_height = target_height // 2
        
        # Process main video for top half (crop to square, then resize)
        main_video_resized = self._crop_center_square(main_video)
        main_video_resized = main_video_resized.resized((target_width, half_height))
        
        # Get random background video
        background_video = self._get_random_background(duration)
        
        # Process background for bottom half
        if background_video:
            background_resized = background_video.resized((target_width, half_height))
            if background_resized.duration > duration:
                background_resized = background_resized.subclipped(0, duration)
            else:
                # Loop if too short
                background_resized = background_resized.loop(duration=duration)
        else:
            # Create a placeholder if no background available
            background_resized = ColorClip(size=(target_width, half_height), 
                                          color=(30, 30, 30), 
                                          duration=duration)
            # Add text overlay
            txt_clip = TextClip("Add gameplay videos to /backgrounds folder", 
                               fontsize=30, color='white', font='Arial')
            txt_clip = txt_clip.set_position('center').set_duration(duration)
            background_resized = CompositeVideoClip([background_resized, txt_clip])
        
        # Stack videos vertically
        final_video = clips_array([[main_video_resized], [background_resized]])
        
        # Set audio from main video only
        final_video = final_video.with_audio(main_video.audio)
        
        # Output path
        output_path = self.output_folder / output_name
        
        # Write video with optimized settings
        final_video.write_videofile(
            str(output_path),
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            fps=30,
            preset='medium',
            bitrate="8000k"
        )
        
        # Clean up
        main_video.close()
        if background_video:
            background_video.close()
        final_video.close()
        
        return str(output_path)
    
    def _crop_center_square(self, clip):
        """Crop video to square, focusing on center"""
        w, h = clip.size
        if w == h:
            return clip
        
        min_dim = min(w, h)
        if w > h:
            # Horizontal video - crop width
            x_center = w / 2
            x1 = int(x_center - min_dim / 2)
            return clip.cropped(x1=x1, x2=x1 + min_dim)
        else:
            # Vertical video - crop height  
            y_center = h / 2
            y1 = int(y_center - min_dim / 2)
            return clip.cropped(y1=y1, y2=y1 + min_dim)
    
    def _get_random_background(self, min_duration):
        """Select a random background video"""
        backgrounds = list(self.backgrounds_folder.glob("*.mp4"))
        if not backgrounds:
            print("Warning: No background videos found in /backgrounds folder")
            return None
        
        random.shuffle(backgrounds)
        for bg_path in backgrounds:
            try:
                clip = VideoFileClip(str(bg_path))
                # Skip first 15 seconds to avoid watermarks
                if clip.duration > 15:
                    clip = clip.subclipped(15)
                if clip.duration >= min_duration / 2:  # Allow for looping
                    return clip
                clip.close()
            except Exception as e:
                print(f"Error loading background {bg_path}: {e}")
                continue
        
        # If no suitable background found, try the first one anyway
        if backgrounds:
            clip = VideoFileClip(str(backgrounds[0]))
            if clip.duration > 15:
                clip = clip.subclipped(15)
            return clip
        return None