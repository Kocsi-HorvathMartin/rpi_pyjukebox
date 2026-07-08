import sys
from pathlib import Path
from MainPage import MainPage
from AlbumPage import AlbumPage
from PyQt5.QtWidgets import (QApplication,
                             QMainWindow,
                             QStackedWidget,
                             QLabel,
                             )
from PyQt5.QtMultimedia import QMediaPlayer, QMediaPlaylist

# ----------------- Main Window -----------------
class MainWindow(QMainWindow):
    def __init__(self, width, height):
        super().__init__()
        self.setWindowTitle("Music Player")
        self.setGeometry(0, 0, width, height)
        self.showFullScreen()

        self.selected_album = 0
        self.album_labels = []
        self.initPlayer()

        # Create stacked widget
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Create pages
        self.main_page = MainPage(parent=self)
        self.player_page = AlbumPage(parent=self)

        # Add pages to stack
        self.stack.addWidget(self.main_page)
        self.stack.addWidget(self.player_page)

        # Show main page first
        self.stack.setCurrentWidget(self.main_page)
    
    def initPlayer(self):
        self.audio_playlist = QMediaPlaylist()
        self.audio_player = QMediaPlayer()
        self.audio_player.setPlaylist(self.audio_playlist)
        self.audio_playlist.setPlaybackMode(QMediaPlaylist.Sequential)
        self.audio_playlist.currentMediaChanged.connect(self.autoPlay)
        self.audio_player.mediaStatusChanged.connect(self.checkStatus)
        self.audio_playlist.currentIndexChanged.connect(self.checkEnd)

    def autoPlay(self, media):
        """Play automatically when playlist changes"""
        if media is not None and self.audio_player.state() != QMediaPlayer.PlayingState:
            self.audio_player.play()
    
    def checkEnd(self, index):
        if index == -1:  # No more items
            print("Playlist finished!")
    
    def checkStatus(self, status):
        """Optional: restart or log media status"""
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