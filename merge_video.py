#!/usr/bin/env python3
"""
Automatically merge images with audio files into videos, then merge all videos into a single file
Usage: Copy script to folder containing images and audio, then run: python merge_video.py
"""

import os
import subprocess
import glob
from pathlib import Path
import tempfile
import shutil

# Supported image formats
IMAGE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp']
# Supported audio formats
AUDIO_EXTENSIONS = ['.mp3', '.wav', '.m4a', '.aac', '.mp4', '.mav']

def check_ffmpeg():
    """Check if ffmpeg is installed"""
    try:
        subprocess.run(['ffmpeg', '-version'], 
                      capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Error: ffmpeg is not installed!")
        print("Please install ffmpeg: brew install ffmpeg (macOS) or apt-get install ffmpeg (Linux)")
        return False

def get_base_name(filepath):
    """Get filename without extension"""
    return Path(filepath).stem

def find_matching_pairs():
    """Find image and audio pairs with matching names"""
    current_dir = Path('.')
    
    # Find all image files
    images = {}
    for ext in IMAGE_EXTENSIONS:
        for img_file in current_dir.glob(f'*{ext}'):
            base_name = get_base_name(img_file)
            if base_name not in images:
                images[base_name] = img_file
    
    # Find all audio files
    audios = {}
    for ext in AUDIO_EXTENSIONS:
        for audio_file in current_dir.glob(f'*{ext}'):
            base_name = get_base_name(audio_file)
            if base_name not in audios:
                audios[base_name] = audio_file
    
    # Find matching pairs
    pairs = []
    for base_name in images:
        if base_name in audios:
            pairs.append((images[base_name], audios[base_name], base_name))
        else:
            print(f"⚠️  Warning: No audio found for image '{images[base_name].name}'")
    
    return pairs

def create_video_from_image_audio(image_path, audio_path, output_path):
    """Create video from image and audio"""
    print(f"📹 Creating video: {output_path.name}...")
    
    # Get audio duration to set video duration
    cmd_get_duration = [
        'ffprobe', '-v', 'error', '-show_entries',
        'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1',
        str(audio_path)
    ]
    
    try:
        result = subprocess.run(cmd_get_duration, 
                              capture_output=True, 
                              text=True, 
                              check=True)
        duration = float(result.stdout.strip())
    except:
        duration = None
    
    # Create video from image and audio
    cmd = [
        'ffmpeg',
        '-y',  # Overwrite output file
        '-loop', '1',  # Loop image
        '-i', str(image_path),  # Input image
        '-i', str(audio_path),  # Input audio
        '-c:v', 'libx264',  # Video codec
        '-tune', 'stillimage',  # Optimize for still image
        '-c:a', 'aac',  # Audio codec
        '-b:a', '192k',  # Audio bitrate
        '-pix_fmt', 'yuv420p',  # Pixel format for compatibility
        '-shortest',  # Finish encoding when shortest input stream ends
        '-vf', 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2',  # Scale and pad to 1920x1080
        str(output_path)
    ]
    
    try:
        subprocess.run(cmd, 
                      stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL, 
                      check=True)
        print(f"✅ Completed: {output_path.name}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating video {output_path.name}: {e}")
        return False

def create_video_list_file(video_files, list_file):
    """Create list file for ffmpeg concat"""
    with open(list_file, 'w') as f:
        for video_file in video_files:
            # Escape single quotes and backslashes for ffmpeg concat
            video_path = str(video_file).replace('\\', '\\\\').replace("'", "\\'")
            f.write(f"file '{video_path}'\n")

def concatenate_videos(video_files, output_path):
    """Merge all videos into one file"""
    if len(video_files) == 0:
        print("❌ No videos to merge!")
        return False
    
    if len(video_files) == 1:
        # Only one video, just copy it
        print(f"📋 Only 1 video, copying to {output_path.name}...")
        shutil.copy2(video_files[0], output_path)
        print(f"✅ Completed: {output_path.name}")
        return True
    
    print(f"🔗 Merging {len(video_files)} videos into {output_path.name}...")
    
    # Create list file for concat
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as list_file:
        list_file_path = list_file.name
        for video_file in video_files:
            # Use absolute path to avoid errors
            abs_path = os.path.abspath(video_file)
            # Escape for Windows paths
            abs_path = abs_path.replace('\\', '/')
            list_file.write(f"file '{abs_path}'\n")
    
    try:
        cmd = [
            'ffmpeg',
            '-y',
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file_path,
            '-c', 'copy',  # Copy codec for faster processing
            str(output_path)
        ]
        
        subprocess.run(cmd, 
                      stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL, 
                      check=True)
        
        # Delete temporary list file
        os.unlink(list_file_path)
        
        print(f"✅ Completed merging video: {output_path.name}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error merging videos: {e}")
        if os.path.exists(list_file_path):
            os.unlink(list_file_path)
        return False

def main():
    print("=" * 60)
    print("🎬 Automatic Video Merge Script")
    print("=" * 60)
    
    # Check ffmpeg
    if not check_ffmpeg():
        return
    
    # Find image and audio pairs
    print("\n🔍 Searching for image and audio pairs...")
    pairs = find_matching_pairs()
    
    if len(pairs) == 0:
        print("❌ No image-audio pairs found!")
        print("💡 Make sure image and audio files have the same name (different extensions)")
        return
    
    print(f"✅ Found {len(pairs)} image-audio pairs\n")
    
    # Create temporary directory for intermediate videos
    temp_dir = Path('temp_videos')
    temp_dir.mkdir(exist_ok=True)
    
    # Create video from each pair
    video_files = []
    for image_path, audio_path, base_name in pairs:
        output_video = temp_dir / f"{base_name}.mp4"
        if create_video_from_image_audio(image_path, audio_path, output_video):
            video_files.append(output_video)
    
    if len(video_files) == 0:
        print("\n❌ No videos were created!")
        return
    
    # Sort videos by name to ensure order
    video_files.sort(key=lambda x: x.name)
    
    # Merge all videos into one file
    print(f"\n{'=' * 60}")
    final_output = Path('merged_final_video.mp4')
    if concatenate_videos(video_files, final_output):
        print(f"\n🎉 Success! Final video: {final_output}")
        
        # Ask if user wants to delete temp directory
        try:
            response = input("\n🗑️  Do you want to delete temporary videos? (y/n): ").strip().lower()
            if response == 'y':
                shutil.rmtree(temp_dir)
                print("✅ Deleted temporary directory")
        except KeyboardInterrupt:
            print("\n⚠️  Keeping temporary directory")
    else:
        print("\n❌ Error merging videos!")
        print(f"💡 Temporary videos are saved in: {temp_dir}")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Cancelled by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

