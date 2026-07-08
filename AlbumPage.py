from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget,
                             QLabel, QVBoxLayout, QGridLayout,
                             QPushButton, QStackedWidget, QScrollArea)
from PyQt5.QtGui import QPixmap
from PyQt5.QtMultimedia import QMediaContent
from PyQt5.QtCore import Qt, QUrl

MUSIC_LIBRARY_PATH = "/media/kohomar/KINGSTON"

class AlbumPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        
        # Main layout for the entire page widget
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Setup Scroll Area
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.main_layout.addWidget(self.scroll_area)
        
        # Container widget that will hold the tracks layout
        self.container_widget = QWidget()
        self.track_layout = QGridLayout(self.container_widget)
        self.scroll_area.setWidget(self.container_widget)

    def initAlbumUI(self):
        self.track_layout.addWidget(self.icon, 0, 0, len(self.tracks), 1)
        x = 0
        for label in self.tracks:
            self.track_layout.addWidget(label[0], x, 1)
            x += 1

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
            selected_file = self.tracks[self.selected_track][1]
            if selected_file.exists() and selected_file.is_file():
                url = QUrl.fromLocalFile(str(selected_file))
                media = QMediaContent(url)
                self.parent_window.audio_playlist.addMedia(media)
                print(f"Added to playlist: {selected_file.name}")

                # --- ADD THIS LINE TO UPDATE THE QUEUE BAR IMMEDIATELY ---
                self.parent_window.update_queue_preview()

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
                if file.suffix.lower() in ['.jpg', '.png', '.jpeg']:
                    self.icon.setPixmap(QPixmap(f"{album}/{file.name}"))
                    self.icon.setScaledContents(True)
                else:
                    labels.append([QLabel(file.name, self), file])
        self.icon.setFixedSize(500, 500) 
        return labels
    
    def highlightSelectedTrack(self):
        selected_label = self.tracks[self.selected_track][0]
        selected_label.setStyleSheet("background-color: navy; color: white")
        # Automatically scroll the track view when navigating via keyboard
        self.scroll_area.ensureWidgetVisible(selected_label)

    def dehighlightSelectedTrack(self):
        self.tracks[self.selected_track][0].setStyleSheet("background-color: white; color: black")

    def loadAlbum(self):
        self.selected_track = 0
        self.tracks = self.init_files(self.parent_window.album_labels[self.parent_window.selected_album][1])
        self.initAlbumUI()