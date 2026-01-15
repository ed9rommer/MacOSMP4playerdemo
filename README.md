# Simple macOS MP4 Player

A lightweight, feature-rich MP4 video player built with Python and PyQt6.

## Features

- ✅ **Play/Pause/Stop** - Standard playback controls
- ✅ **File Browser** - Easy file selection dialog
- ✅ **Progress Bar** - Seekable timeline with current position
- ✅ **Volume Control** - Adjustable volume slider (0-100%)
- ✅ **Mute Toggle** - Quick mute/unmute button
- ✅ **Snapshot to Desktop** - Capture current frame as PNG image
- ✅ **Native macOS UI** - Clean, native-looking interface

## Requirements

- Python 3.8 or higher
- macOS (tested on macOS 10.14+)
- PyQt6

## Installation

1. **Create virtual environment (recommended):**
   ```bash
   uv venv
   ```

2. **Activate virtual environment:**
   ```bash
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   uv pip install -r requirements.txt
   ```

   Or using standard pip:
   ```bash
   pip install -r requirements.txt
   ```

4. **Make the script executable:**
   ```bash
   chmod +x mp4player.py
   ```

## Usage

### Run the player:

**With virtual environment activated:**
```bash
source .venv/bin/activate
python3 mp4player.py
```

Or directly:
```bash
./mp4player.py
```

**Note:** Make sure the virtual environment is activated, or PyQt6 won't be found.

### Controls:

1. **Open File** - Click "Open File" button to select an MP4 video
2. **Play/Pause** - Click "Play" button to start/pause playback
3. **Stop** - Click "Stop" button to stop playback
4. **Seek** - Drag the progress slider to jump to any position
5. **Volume** - Adjust volume using the volume slider
6. **Mute** - Click the 🔊 button to mute/unmute
7. **Snapshot** - Click "Snapshot" button to capture current frame to Desktop

### Snapshot Feature

Snapshots are automatically saved to your Desktop with filenames like:
- `snapshot_20241215_143022.png`

The timestamp format is: `YYYYMMDD_HHMMSS`

## Project Structure

```
mp4player/
├── mp4player.py          # Main application
├── requirements.txt      # Python dependencies
├── README.md            # This file
└── .gitignore          # Git ignore rules
```

## Troubleshooting

### "No module named 'PyQt6'"
- Install PyQt6: `uv pip install PyQt6` or `pip install PyQt6`

### Video won't play
- Ensure the MP4 file is not corrupted
- Check that the file format is supported (MP4/H.264)
- Try a different MP4 file

### Snapshot not saving
- Check that you have write permissions to Desktop
- Ensure Desktop folder exists: `~/Desktop`

### Window doesn't appear
- Check if the application is running in the background
- Look in the Dock for the application icon

## Technical Details

- **Framework**: PyQt6
- **Media Engine**: QMediaPlayer (uses system codecs)
- **Video Widget**: QVideoWidget
- **Audio Output**: QAudioOutput

## License

This is a simple utility application. Feel free to modify and use as needed.

## Future Enhancements

Possible additions:
- Fullscreen mode
- Playlist support
- Keyboard shortcuts
- Recent files menu
- Subtitle support
- Playback speed control
