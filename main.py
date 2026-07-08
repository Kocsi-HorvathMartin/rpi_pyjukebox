import sys
from pathlib import Path
from MainPage import MainPage
from AlbumPage import AlbumPage
from PyQt5.QtWidgets import (QApplication,
                             QMainWindow,
                             QStackedWidget,
                             QLabel,
                             QWidget,
                             QVBoxLayout,
                             QHBoxLayout,
                             QProgressBar)
from PyQt5.QtMultimedia import QMediaPlayer, QMediaPlaylist
from PyQt5.QtCore import Qt

# ----------------- Main Window -----------------
class MainWindow(QMainWindow):
    def __init__(self, width, height):
        super().__init__()
        self.setWindowTitle("Music Player")
        self.setGeometry(0, 0, width, height)
        self.showFullScreen()

        self.selected_album = 0
        self.album_labels = []
        
        # Central Container Widget
        container = QWidget()
        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(10, 10, 10, 10)
        self.setCentralWidget(container)

        # Create stacked widget
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        # Create bottom playback bar split into 4:1 sections
        self.init_bottom_bar(main_layout)

        # Initialize player audio logic
        self.initPlayer()

        # Create pages
        self.main_page = MainPage(parent=self)
        self.player_page = AlbumPage(parent=self)

        # Add pages to stack
        self.stack.addWidget(self.main_page)
        self.stack.addWidget(self.player_page)

        # Show main page first
        self.stack.setCurrentWidget(self.main_page)

        # Manage Layout stretches between pages (90%) and bottom bar (10%)
        main_layout.setStretch(0, 9)
        main_layout.setStretch(1, 1)
    
    def init_bottom_bar(self, parent_layout):
        """Creates a permanent status bar at the bottom split in a 4:1 ratio"""
        self.bar_widget = QWidget()
        self.bar_widget.setStyleSheet("""
            QWidget {
                background-color: #222;
                color: white;
                border-top: 2px solid #444;
            }
            QLabel {
                font-size: 14px;
                font-weight: bold;
            }
            QProgressBar {
                border: 1px solid #666;
                background-color: #444;
                text-align: center;
                height: 15px;
            }
            QProgressBar::chunk {
                background-color: navy;
            }
        """)
        
        # Master horizontal layout for the bottom bar
        master_bar_layout = QHBoxLayout(self.bar_widget)
        master_bar_layout.setContentsMargins(5, 5, 5, 5)

        # =================================================================
        # LEFT SECTION (Ratio 4): Now Playing info and Progress
        # =================================================================
        left_container = QWidget()
        left_layout = QHBoxLayout(left_container)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        self.now_playing_label = QLabel("Not Playing")
        left_layout.addWidget(self.now_playing_label, 2)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("00:00 / 00:00")
        left_layout.addWidget(self.progress_bar, 3)

        # =================================================================
        # RIGHT SECTION (Ratio 1): Up Next / Queue info
        # =================================================================
        right_container = QWidget()
        right_container.setStyleSheet("border-left: 1px solid #555; padding-left: 5px;")
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(5, 0, 0, 0)
        
        queue_title = QLabel("Up Next:")
        queue_title.setStyleSheet("color: #aaa; font-size: 11px;")
        right_layout.addWidget(queue_title)
        
        self.queue_preview_label = QLabel("No tracks in queue")
        self.queue_preview_label.setStyleSheet("font-size: 12px; font-weight: normal;")
        self.queue_preview_label.setWordWrap(True)
        right_layout.addWidget(self.queue_preview_label)

        # Add components to master layout with specified 4:1 window weight distribution
        master_bar_layout.addWidget(left_container, 4)
        master_bar_layout.addWidget(right_container, 1)
        
        parent_layout.addWidget(self.bar_widget)

    def initPlayer(self):
        self.audio_playlist = QMediaPlaylist()
        self.audio_player = QMediaPlayer()
        self.audio_player.setPlaylist(self.audio_playlist)
        self.audio_playlist.setPlaybackMode(QMediaPlaylist.Sequential)
        
        # Connect player signals
        self.audio_playlist.currentMediaChanged.connect(self.autoPlay)
        self.audio_player.positionChanged.connect(self.update_position)
        self.audio_player.durationChanged.connect(self.update_duration)
        
        self.audio_player.mediaStatusChanged.connect(self.checkStatus)
        self.audio_playlist.currentIndexChanged.connect(self.checkEnd)

    def update_queue_preview(self):
        """Reads upcoming files from QMediaPlaylist and updates queue label"""
        current_idx = self.audio_playlist.currentIndex()
        total_count = self.audio_playlist.mediaCount()
        
        upcoming_tracks = []
        # Pull the next 2 tracks following the active index position
        for i in range(current_idx + 1, min(current_idx + 3, total_count)):
            media = self.audio_playlist.media(i)
            if media:
                filename = Path(media.canonicalUrl().toLocalFile()).name
                upcoming_tracks.append(filename)
                
        if upcoming_tracks:
            # Display comma-separated names of the next items
            self.queue_preview_label.setText(", ".join(upcoming_tracks))
        else:
            self.queue_preview_label.setText("End of Playlist")

    def autoPlay(self, media):
        """Play automatically when playlist changes and update UI readouts"""
        if media is not None:
            track_name = Path(media.canonicalUrl().toLocalFile()).name
            self.now_playing_label.setText(f"Playing: {track_name}")
            self.audio_player.play()
        else:
            self.now_playing_label.setText("Not Playing")
            
        # Refresh the layout queue box content whenever a new track starts
        self.update_queue_preview()
            
    def update_position(self, position):
        """Updates the progress bar current location"""
        self.progress_bar.setValue(position)
        self.progress_bar.setFormat(f"{self.format_time(position)} / {self.format_time(self.progress_bar.maximum())}")

    def update_duration(self, duration):
        """Updates the progress bar maximum limit based on song length"""
        self.progress_bar.setMaximum(duration)

    def format_time(self, ms):
        """Helper to format milliseconds to MM:SS"""
        s = round(ms / 1000)
        m, s = divmod(s, 60)
        return f"{m:02d}:{s:02d}"
    
    def checkEnd(self, index):
        if index == -1:  # No more items
            print("Playlist finished!")
            self.now_playing_label.setText("Finished Playing")
            self.queue_preview_label.setText("Empty")
            self.progress_bar.setValue(0)
    
    def checkStatus(self, status):
        if status == QMediaPlayer.EndOfMedia:
            print("Media ended")

def main():
    app = QApplication(sys.argv)
    screen = app.primaryScreen().size()
    window = MainWindow(screen.width(), screen.height())
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()