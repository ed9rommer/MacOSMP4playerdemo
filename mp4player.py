#!/usr/bin/env python3
"""
Simple macOS MP4 Player
A lightweight video player with standard controls, volume, mute, and snapshot features.
"""

import sys
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QSlider, QFileDialog, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt, QUrl, pyqtSignal, QTimer
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget
from PyQt6.QtGui import QPixmap, QIcon


class MP4Player(QMainWindow):
    """Main MP4 Player Application"""
    
    def __init__(self):
        super().__init__()
        self.media_player = None
        self.audio_output = None
        self.video_widget = None
        self.is_playing = False
        self.is_muted = False
        
        # Desktop path for snapshots
        self.desktop_path = Path.home() / "Desktop"
        
        self.init_ui()
        self.init_media_player()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("MP4 Player")
        self.setMinimumSize(800, 600)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Video widget
        self.video_widget = QVideoWidget()
        self.video_widget.setStyleSheet("background-color: black;")
        main_layout.addWidget(self.video_widget, stretch=1)
        
        # Status label
        self.status_label = QLabel("No file loaded")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.status_label)
        
        # Progress slider
        self.progress_slider = QSlider(Qt.Orientation.Horizontal)
        self.progress_slider.setMinimum(0)
        self.progress_slider.setMaximum(100)
        self.progress_slider.sliderPressed.connect(self.on_progress_pressed)
        self.progress_slider.sliderReleased.connect(self.on_progress_released)
        self.progress_slider.valueChanged.connect(self.on_progress_changed)
        main_layout.addWidget(self.progress_slider)
        
        # Control buttons layout
        controls_layout = QHBoxLayout()
        
        # File button
        self.open_button = QPushButton("Open File")
        self.open_button.clicked.connect(self.open_file)
        controls_layout.addWidget(self.open_button)
        
        # Play/Pause button
        self.play_button = QPushButton("Play")
        self.play_button.setEnabled(False)
        self.play_button.clicked.connect(self.toggle_play_pause)
        controls_layout.addWidget(self.play_button)
        
        # Stop button
        self.stop_button = QPushButton("Stop")
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.stop)
        controls_layout.addWidget(self.stop_button)
        
        # Snapshot button
        self.snapshot_button = QPushButton("Snapshot")
        self.snapshot_button.setEnabled(False)
        self.snapshot_button.clicked.connect(self.take_snapshot)
        controls_layout.addWidget(self.snapshot_button)
        
        controls_layout.addStretch()
        
        # Volume label
        volume_label = QLabel("Volume:")
        controls_layout.addWidget(volume_label)
        
        # Volume slider
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(50)  # Default 50%
        self.volume_slider.setMaximumWidth(150)
        self.volume_slider.valueChanged.connect(self.on_volume_changed)
        controls_layout.addWidget(self.volume_slider)
        
        # Mute button
        self.mute_button = QPushButton("🔊")
        self.mute_button.setMaximumWidth(50)
        self.mute_button.clicked.connect(self.toggle_mute)
        controls_layout.addWidget(self.mute_button)
        
        main_layout.addLayout(controls_layout)
        
        # Timer for updating progress
        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self.update_progress)
        self.progress_timer.start(100)  # Update every 100ms
        
    def init_media_player(self):
        """Initialize the media player"""
        self.audio_output = QAudioOutput()
        self.media_player = QMediaPlayer()
        self.media_player.setAudioOutput(self.audio_output)
        self.media_player.setVideoOutput(self.video_widget)
        
        # Connect signals
        self.media_player.mediaStatusChanged.connect(self.on_media_status_changed)
        self.media_player.playbackStateChanged.connect(self.on_playback_state_changed)
        self.media_player.errorOccurred.connect(self.on_error)
        
        # Set initial volume
        self.audio_output.setVolume(0.5)  # 50%
        
    def open_file(self):
        """Open file dialog to select MP4 file"""
        try:
            # Try Desktop first, then fallback to home directory
            desktop_path = Path.home() / "Desktop"
            initial_dir = str(desktop_path) if desktop_path.exists() else str(Path.home())
            
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Open MP4 File",
                initial_dir,
                "Video Files (*.mp4 *.MP4 *.mov *.MOV *.avi *.AVI);;All Files (*)"
            )
            
            if file_path:
                file_path_obj = Path(file_path)
                if not file_path_obj.exists():
                    QMessageBox.warning(self, "File Not Found", f"The selected file does not exist:\n{file_path}")
                    return
                if not file_path_obj.is_file():
                    QMessageBox.warning(self, "Invalid File", f"The selected path is not a file:\n{file_path}")
                    return
                self.load_file(file_path)
        except Exception as e:
            QMessageBox.critical(self, "File Open Error", f"An error occurred while opening file:\n{str(e)}")
    
    def load_file(self, file_path):
        """Load a video file"""
        try:
            # Validate file path
            file_path_obj = Path(file_path)
            if not file_path_obj.exists():
                QMessageBox.warning(self, "File Not Found", f"File does not exist:\n{file_path}")
                return
            if not file_path_obj.is_file():
                QMessageBox.warning(self, "Invalid File", f"Path is not a file:\n{file_path}")
                return
            
            # Convert to absolute path
            abs_path = str(file_path_obj.resolve())
            
            # Create URL and load
            url = QUrl.fromLocalFile(abs_path)
            self.media_player.setSource(url)
            self.status_label.setText(f"Loaded: {file_path_obj.name}")
            self.play_button.setEnabled(True)
            self.stop_button.setEnabled(True)
            self.snapshot_button.setEnabled(True)
        except Exception as e:
            QMessageBox.critical(
                self,
                "Load File Error",
                f"Failed to load file:\n{file_path}\n\nError: {str(e)}"
            )
            self.status_label.setText("Error loading file")
        
    def toggle_play_pause(self):
        """Toggle between play and pause"""
        try:
            if not self.media_player:
                return
            if self.media_player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
                self.media_player.pause()
            else:
                self.media_player.play()
        except Exception as e:
            QMessageBox.warning(self, "Playback Error", f"Unable to control playback: {str(e)}")
    
    def stop(self):
        """Stop playback"""
        try:
            if self.media_player:
                self.media_player.stop()
            self.progress_slider.setValue(0)
        except Exception as e:
            QMessageBox.warning(self, "Stop Error", f"Unable to stop playback: {str(e)}")
    
    def on_playback_state_changed(self, state):
        """Handle playback state changes"""
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.play_button.setText("Pause")
            self.is_playing = True
        else:
            self.play_button.setText("Play")
            self.is_playing = False
    
    def on_media_status_changed(self, status):
        """Handle media status changes"""
        try:
            if not self.media_player:
                return
            if status == QMediaPlayer.MediaStatus.LoadedMedia:
                duration = self.media_player.duration()
                if duration > 0:
                    self.progress_slider.setMaximum(duration)
        except Exception:
            # Silently handle status change errors
            pass
    
    def on_volume_changed(self, value):
        """Handle volume slider changes"""
        try:
            if not self.audio_output:
                return
            volume = value / 100.0  # Convert to 0.0-1.0 range
            self.audio_output.setVolume(volume)
            if not self.is_muted and self.media_player:
                self.media_player.setMuted(False)
        except Exception:
            # Silently handle volume errors
            pass
    
    def toggle_mute(self):
        """Toggle mute on/off"""
        try:
            if not self.media_player:
                return
            self.is_muted = not self.is_muted
            self.media_player.setMuted(self.is_muted)
            
            if self.is_muted:
                self.mute_button.setText("🔇")
            else:
                self.mute_button.setText("🔊")
        except Exception as e:
            QMessageBox.warning(self, "Mute Error", f"Unable to toggle mute: {str(e)}")
    
    def update_progress(self):
        """Update progress slider"""
        try:
            if not self.media_player:
                return
            duration = self.media_player.duration()
            if duration > 0:
                position = self.media_player.position()
                if position >= 0 and not self.progress_slider.isSliderDown():
                    self.progress_slider.setValue(position)
        except Exception:
            # Silently handle any errors during progress update
            pass
    
    def on_progress_pressed(self):
        """Handle progress slider press"""
        try:
            if not self.media_player:
                return
            # Pause while seeking
            if self.media_player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
                self.media_player.pause()
        except Exception:
            # Silently handle errors
            pass
    
    def on_progress_released(self):
        """Handle progress slider release"""
        try:
            if not self.media_player:
                return
            # Seek to position
            position = self.progress_slider.value()
            if position >= 0:
                self.media_player.setPosition(position)
            # Resume if it was playing
            if self.is_playing:
                self.media_player.play()
        except Exception as e:
            QMessageBox.warning(self, "Seek Error", f"Unable to seek: {str(e)}")
    
    def on_progress_changed(self, value):
        """Handle progress slider value change (while dragging)"""
        try:
            if not self.media_player:
                return
            if self.progress_slider.isSliderDown():
                position = self.progress_slider.value()
                if position >= 0:
                    self.media_player.setPosition(position)
        except Exception:
            # Silently handle seek errors during dragging
            pass
    
    def take_snapshot(self):
        """Capture current frame and save to Desktop"""
        try:
            if not self.video_widget:
                QMessageBox.warning(self, "Snapshot Failed", "Video widget not available.")
                return
            
            # Grab the video widget
            pixmap = self.video_widget.grab()
            
            if pixmap.isNull() or pixmap.width() == 0 or pixmap.height() == 0:
                QMessageBox.warning(self, "Snapshot Failed", "Unable to capture video frame. Make sure a video is loaded and playing.")
                return
            
            # Generate filename with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"snapshot_{timestamp}.png"
            file_path = self.desktop_path / filename
            
            # Ensure desktop directory exists
            self.desktop_path.mkdir(parents=True, exist_ok=True)
            
            # Save to desktop
            if pixmap.save(str(file_path), "PNG"):
                self.status_label.setText(f"Snapshot saved: {filename}")
                QMessageBox.information(
                    self,
                    "Snapshot Saved",
                    f"Snapshot saved to Desktop:\n{filename}"
                )
            else:
                QMessageBox.warning(self, "Snapshot Failed", f"Failed to save snapshot to: {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Snapshot Error", f"An error occurred while taking snapshot:\n{str(e)}")
    
    def on_error(self, error, error_string):
        """Handle media player errors"""
        QMessageBox.critical(
            self,
            "Media Player Error",
            f"An error occurred:\n{error_string}"
        )
        self.status_label.setText("Error loading media")
    
    def closeEvent(self, event):
        """Handle window close event"""
        try:
            # Stop the progress timer
            if hasattr(self, 'progress_timer') and self.progress_timer:
                self.progress_timer.stop()
            
            # Stop and cleanup media player
            if self.media_player:
                try:
                    self.media_player.stop()
                    self.media_player.setSource(QUrl())  # Clear source
                except Exception:
                    pass
            
            # Cleanup audio output
            if self.audio_output:
                try:
                    self.audio_output.setVolume(0)
                except Exception:
                    pass
        except Exception:
            pass
        
        event.accept()


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("MP4 Player")
    
    player = MP4Player()
    player.show()
    
    # Bring window to front (macOS)
    player.raise_()
    player.activateWindow()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
