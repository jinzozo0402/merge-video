# 🎬 Automatic Video Merge Script

Automatically merge image files with corresponding audio files into videos, then merge all videos into a single file.

## 📋 Requirements

- **Python 3.6+**
- **FFmpeg** installed

### Installing FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use chocolatey:
```bash
choco install ffmpeg
```

## 🚀 Usage

### Step 1: Copy script to folder containing images and audio

Copy the `merge_video.py` file to the folder containing your image and audio files.

### Step 2: Prepare files

Make sure image and audio files have the **same name** (different extensions):

```
folder/
├── image1.jpg
├── image1.mp3
├── image2.png
├── image2.wav
├── image3.jpg
├── image3.m4a
└── merge_video.py
```

### Step 3: Run script

**Method 1: Direct Python execution**
```bash
python3 merge_video.py
```

**Method 2: Using shell script (if available)**
```bash
chmod +x merge_video.sh
./merge_video.sh
```

## 📁 Supported Formats

### Images:
- `.jpg`, `.jpeg`, `.png`, `.bmp`, `.gif`, `.webp`

### Audio:
- `.mp3`, `.wav`, `.m4a`, `.aac`, `.mp4`, `.mav`

## 📤 Output

- Script will create a `temp_videos/` directory containing intermediate videos
- Final video file: `merged_final_video.mp4` (1920x1080)
- After completion, you can choose to delete the temporary directory

## ⚙️ Features

- ✅ Automatically find and match images with audio by name
- ✅ Create videos from image + audio (scaled to 1920x1080)
- ✅ Automatically merge all videos into one file
- ✅ Error handling with clear messages
- ✅ Portable - copy to any folder and use

## 💡 Notes

- Script will automatically overwrite output file if it exists
- Videos are created at 1920x1080 quality (Full HD)
- Audio bitrate: 192k
- If no audio is found for an image, script will skip and warn

## 🐛 Troubleshooting

If you encounter errors:
1. Check FFmpeg is installed: `ffmpeg -version`
2. Ensure image and audio files have the same name
3. Check write permissions in the current folder
