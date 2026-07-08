from pathlib import Path
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget,
                             QLabel, QVBoxLayout, QGridLayout,
                             QPushButton, QStackedWidget)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt

MUSIC_LIBRARY_PATH = "/media/kohomar/KINGSTON"

class MainPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.parent_window.album_labels = self.init_files()
        self.icon = []
        self.initUI()

    def initUI(self):
        layout = QGridLayout()
        x = 0
        for label in self.parent_window.album_labels:
            icon = QLabel()
            if os.path.exists(f"{label[1]}/1.png"):
                icon.setPixmap(QPixmap(f"{label[1]}/1.png"))
            elif os.path.exists(f"{label[1]}/1.jpg"):
                icon.setPixmap(QPixmap(f"{label[1]}/1.jpg"))
            elif os.path.exists(f"{label[1]}/1.jpeg"):
                icon.setPixmap(QPixmap(f"{label[1]}/1.jpeg"))
            icon.setScaledContents(True)
            icon.setFixedSize(150, 150)
            self.icon.append(icon)
            layout.addWidget(icon, x, 0)
            layout.addWidget(label[0], x, 1)
            x += 1

        self.setLayout(layout)
        self.setStyleSheet("""
            QLabel{
                font-size: 20px;
            }
        """)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setFocus()
        self.highlight_selected_album()

    def init_files(self):
        labels = []
        directory = Path(MUSIC_LIBRARY_PATH)
        for file in directory.iterdir():
            if file.is_dir():
                labels.append([QLabel(file.name, self), file])
        return labels

    def open_player_page(self):
        # Switch to the player page in the stacked widget
        self.parent_window.player_page.loadAlbum()
        self.parent_window.stack.setCurrentWidget(self.parent_window.player_page)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            print("Escape pressed")
            QApplication.quit()
        elif event.key() == Qt.Key.Key_S:
            if len(self.parent_window.album_labels) > self.parent_window.selected_album+1:
                self.dehighlight_selected_album()
                self.parent_window.selected_album += 1
                self.highlight_selected_album()
            else:
                self.dehighlight_selected_album()
                self.parent_window.selected_album = 0
                self.highlight_selected_album()
        elif event.key() == Qt.Key.Key_W:
            if 0 <= self.parent_window.selected_album-1:
                self.dehighlight_selected_album()
                self.parent_window.selected_album -= 1
                self.highlight_selected_album()
            else:
                self.dehighlight_selected_album()
                self.parent_window.selected_album = len(self.parent_window.album_labels)-1
                self.highlight_selected_album()
        elif event.key() == Qt.Key.Key_E:
            print("E pressed")
            self.open_player_page()

    def highlight_selected_album(self):
        self.parent_window.album_labels[self.parent_window.selected_album][0].setStyleSheet("background-color: navy; color: white")

    def dehighlight_selected_album(self):
        self.parent_window.album_labels[self.parent_window.selected_album][0].setStyleSheet("background-color: white; color: black")
