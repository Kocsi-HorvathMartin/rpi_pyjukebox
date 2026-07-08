from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget,
                             QLabel, QVBoxLayout, QGridLayout,
                             QPushButton, QStackedWidget)
from PyQt5.QtGui import QPixmap
from PyQt5.QtMultimedia import QMediaContent
from PyQt5.QtCore import Qt, QUrl

MUSIC_LIBRARY_PATH = "/media/kohomar/KINGSTON"

class AlbumPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.track_layout = QGridLayout()

    def initAlbumUI(self):
        self.track_layout.addWidget(self.icon, 0, 0, len(self.tracks), 1)
        x = 0
        for label in self.tracks:
            self.track_layout.addWidget(label[0], x, 1)
            x += 1

        self.setLayout(self.track_layout)
        self.setStyleSheet("""
            QLabel{
                font-size: 20px;
            }
        """)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setFocus()
        self.highlightSelectedTrack()

    def clearLayout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            else:
                # If it's a nested layout
                child_layout = item.layout()
                if child_layout is not None:
                    self.clearLayout(child_layout)

    def back_to_main(self):
        self.clearLayout(self.track_layout)
        self.parent_window.stack.setCurrentWidget(self.parent_window.main_page)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            print("Escape pressed")
            QApplication.quit()
        elif event.key() == Qt.Key.Key_S:
            if (self.selected_track + 1) < len(self.tracks):
                self.dehighlightSelectedTrack()
                self.selected_track += 1
                self.highlightSelectedTrack()
            else:
                self.dehighlightSelectedTrack()
                self.selected_track = 0
                self.highlightSelectedTrack()
        elif event.key() == Qt.Key.Key_W:
            if (self.selected_track - 1) >= 0:
                self.dehighlightSelectedTrack()
                self.selected_track -= 1
                self.highlightSelectedTrack()
            else:
                self.dehighlightSelectedTrack()
                self.selected_track = len(self.tracks) - 1
                self.highlightSelectedTrack()
        elif event.key() == Qt.Key.Key_E:
            selected_file = self.tracks[self.selected_track][1]  # Path object
            if selected_file.exists() and selected_file.is_file():
                url = QUrl.fromLocalFile(str(selected_file))
                media = QMediaContent(url)
                self.parent_window.audio_playlist.addMedia(media)
                print(f"Added to playlist: {selected_file.name}")

                # Auto-play if nothing is playing
                if self.parent_window.audio_player.state() != self.parent_window.audio_player.PlayingState:
                    if self.parent_window.audio_playlist.currentIndex() == -1:
                        self.parent_window.audio_playlist.setCurrentIndex(0)
                    self.parent_window.audio_player.play()
        elif event.key() == Qt.Key.Key_R:
            print("R pressed")
            self.back_to_main()
    
    def init_files(self, album):
        self.icon = QLabel()
        labels = []
        directory = Path(album)
        for file in directory.iterdir():
            if file.is_file():
                if file.name == "1.png":
                    self.icon.setPixmap(QPixmap(f"{album}/1.png"))
                    self.icon.setScaledContents(True)
                elif file.name == "1.jpg":
                    self.icon.setPixmap(QPixmap(f"{album}/1.jpg"))
                    self.icon.setScaledContents(True)
                elif file.name == "1.jpeg":
                    self.icon.setPixmap(QPixmap(f"{album}/1.jpeg"))
                    self.icon.setScaledContents(True)
                else:
                    labels.append([QLabel(file.name, self), file])
        self.icon.setFixedSize(500, 500) 
        return labels
    
    def highlightSelectedTrack(self):
        self.tracks[self.selected_track][0].setStyleSheet("background-color: navy; color: white")

    def dehighlightSelectedTrack(self):
        self.tracks[self.selected_track][0].setStyleSheet("background-color: white; color: black")

    def loadAlbum(self):
        self.selected_track = 0
        self.tracks = self.init_files(self.parent_window.album_labels[self.parent_window.selected_album][1])
        self.initAlbumUI()
