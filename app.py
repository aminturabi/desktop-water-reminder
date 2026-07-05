"""
Desktop Companion - a simplified frameless, always-on-top character that lives in the
bottom-right corner of your screen, slides in with a water reminder notification, and
reacts to Yes / Snooze.

Run with:
    pip install PySide6
    python app.py
"""

import sys
import os
import signal
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame
)

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# ---------- tunables ----------
REMINDER_MINUTES = 60      # how often the reminder pops up
SNOOZE_MINUTES = 10        # how long snooze delays it
BREATH_PERIOD_MS = 2600    # idle breathing loop length


def frame(name):
    return QPixmap(os.path.join(ASSET_DIR, name))


class Companion(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)

        # ---- character sprite ----
        self.char_pixmap = frame("character.png")
        char_w, char_h = self.char_pixmap.width(), self.char_pixmap.height()

        self.char_label = QLabel(self)
        self.char_label.setPixmap(self.char_pixmap)
        self.char_label.setFixedSize(char_w, char_h)
        self.char_label.setAttribute(Qt.WA_TranslucentBackground)

        # ---- notification bubble (hidden until triggered) ----
        self.bubble = QFrame(self)
        self.bubble.setStyleSheet("""
            QFrame#bubble {
                background: #fbfcfb;
                border-radius: 16px;
                border: 1px solid rgba(28,53,44,0.12);
            }
            QLabel#headline { font-size: 14px; font-weight: 600; color: #1c352c; }
            QLabel#sub { font-size: 11px; color: #445; }
            QPushButton {
                border-radius: 10px; padding: 6px 10px; font-size: 12px; font-weight: 600;
            }
            QPushButton#yes { background: #3f7c8c; color: white; border: none; }
            QPushButton#snooze { background: transparent; color: #a98f68; border: 1.5px solid #cdb99a; }
        """)
        self.bubble.setObjectName("bubble")
        self.bubble.setFixedWidth(210)

        v = QVBoxLayout(self.bubble)
        self.headline = QLabel("Hey, drink some water! 💧")
        self.headline.setObjectName("headline")
        self.headline.setWordWrap(True)
        self.sub = QLabel("A quick glass now keeps you sharp.")
        self.sub.setObjectName("sub")
        self.sub.setWordWrap(True)
        btn_row = QHBoxLayout()
        self.yes_btn = QPushButton("Yes, drinking now")
        self.yes_btn.setObjectName("yes")
        self.snooze_btn = QPushButton("Snooze")
        self.snooze_btn.setObjectName("snooze")
        btn_row.addWidget(self.yes_btn)
        btn_row.addWidget(self.snooze_btn)
        v.addWidget(self.headline)
        v.addWidget(self.sub)
        v.addLayout(btn_row)
        self.bubble.adjustSize()
        self.bubble.hide()

        self.yes_btn.clicked.connect(self.on_yes)
        self.snooze_btn.clicked.connect(self.on_snooze)

        # overall widget size = bubble width/height + character, laid out manually
        total_w = max(char_w, self.bubble.width()) + 20
        total_h = char_h + self.bubble.sizeHint().height() + 20
        self.setFixedSize(total_w, total_h)
        self.char_label.move(total_w - char_w - 10, total_h - char_h - 5)
        self.bubble.move(total_w - self.bubble.width() - 10, 0)

        # ---- position window off-screen bottom-right, ready to slide in ----
        screen = QApplication.primaryScreen().availableGeometry()
        self.rest_pos = QPoint(screen.right() - total_w - 24, screen.bottom() - total_h - 24)
        self.hidden_pos = QPoint(screen.right() + 20, self.rest_pos.y())
        self.move(self.hidden_pos)
        self.show()

        # ---- breathing (idle bob) ----
        self._breath_phase = 0
        self.breath_timer = QTimer(self)
        self.breath_timer.timeout.connect(self._tick_breath)
        self.breath_timer.start(40)  # ~25fps bob

        # ---- reminder loop ----
        self.reminder_timer = QTimer(self)
        self.reminder_timer.setSingleShot(True)
        self.reminder_timer.timeout.connect(self.show_reminder)
        # first reminder shows soon after launch so you can see it work
        QTimer.singleShot(3000, self.show_reminder)

    # ---------------- animations ----------------

    def slide_in(self):
        anim = QPropertyAnimation(self, b"pos", self)
        anim.setDuration(700)
        anim.setStartValue(self.hidden_pos)
        anim.setEndValue(self.rest_pos)
        anim.setEasingCurve(QEasingCurve.OutBack)
        anim.start()
        self._slide_anim = anim  # keep a reference so it isn't garbage collected

    def slide_out(self, on_done=None):
        anim = QPropertyAnimation(self, b"pos", self)
        anim.setDuration(500)
        anim.setStartValue(self.pos())
        anim.setEndValue(self.hidden_pos)
        anim.setEasingCurve(QEasingCurve.InBack)
        if on_done:
            anim.finished.connect(on_done)
        anim.start()
        self._slide_anim = anim

    def _tick_breath(self):
        import math
        self._breath_phase = (self._breath_phase + 40) % BREATH_PERIOD_MS
        t = self._breath_phase / BREATH_PERIOD_MS
        offset = int(4 * math.sin(2 * math.pi * t))  # +-4px bob
        base_y = self.height() - self.char_label.height() - 5
        self.char_label.move(self.char_label.x(), base_y + offset)

    # ---------------- reminder flow ----------------

    def show_reminder(self):
        self.headline.setText("Hey, drink some water! 💧")
        self.sub.show()
        self.yes_btn.show()
        self.snooze_btn.show()
        self.bubble.adjustSize()
        self.bubble.show()
        self.slide_in()

    def on_yes(self):
        self.bubble.hide()
        self.slide_out()
        self.reminder_timer.start(REMINDER_MINUTES * 60 * 1000)

    def on_snooze(self):
        self.headline.setText(f"I will come back in {SNOOZE_MINUTES} minutes.")
        self.sub.hide()
        self.yes_btn.hide()
        self.snooze_btn.hide()
        self.bubble.adjustSize()
        QTimer.singleShot(2000, self._perform_snooze_slideout)

    def _perform_snooze_slideout(self):
        def cleanup():
            self.bubble.hide()
            self.headline.setText("Hey, drink some water! 💧")
            self.sub.show()
            self.yes_btn.show()
            self.snooze_btn.show()
            self.bubble.adjustSize()

        self.slide_out(on_done=cleanup)
        self.reminder_timer.start(SNOOZE_MINUTES * 60 * 1000)


def main():
    # Allow Ctrl+C to terminate the application immediately
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    app = QApplication(sys.argv)
    companion = Companion()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
