from pathlib import Path
import sys
import chess
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QFileDialog, QGridLayout, QHBoxLayout,
    QLabel, QMainWindow, QMessageBox, QPushButton, QVBoxLayout, QWidget)
from replay import load_game

SYMBOLS = dict(zip("KQRBNPkqrbnp", "♔♕♖♗♘♙♚♛♜♝♞♟"))


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Просмотр шахматных партий PGN")
        self.replay = None
        self.step = 0
        root = QWidget()
        layout = QVBoxLayout(root)
        open_button = QPushButton("Открыть PGN")
        open_button.clicked.connect(self.open_file)
        layout.addWidget(open_button)
        self.title = QLabel()
        self.title.setWordWrap(True)
        self.title.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.title)
        grid = QGridLayout()
        grid.setSpacing(0)
        self.cells = []
        for row in range(8):
            for col in range(8):
                square = QLabel("")
                square.setAlignment(Qt.AlignmentFlag.AlignCenter)
                square.setFixedSize(52, 52)
                square.setFont(QFont("DejaVu Sans", 28))
                square.setStyleSheet("color:#172126;background:" + ("#f0d9b5" if (row+col)%2==0 else "#b58863"))
                square.setToolTip(chess.square_name(chess.square(col, 7-row)))
                self.cells.append(square)
                grid.addWidget(square, row, col)
        layout.addLayout(grid)
        self.info = QLabel()
        layout.addWidget(self.info)
        buttons = QHBoxLayout()
        self.control = []
        for label, jump in (("В начало", -5001), ("Назад", -1), ("Вперёд", 1), ("В конец", 5001)):
            button = QPushButton(label)
            button.clicked.connect(lambda checked=False, delta=jump: self.advance(delta))
            buttons.addWidget(button)
            self.control.append(button)
        layout.addLayout(buttons)
        self.shortcut_left = QShortcut(QKeySequence("Left"), self)
        self.shortcut_right = QShortcut(QKeySequence("Right"), self)
        self.shortcut_left.activated.connect(lambda: self.advance(-1))
        self.shortcut_right.activated.connect(lambda: self.advance(1))
        self.setCentralWidget(root)

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выбрать партию", "", "PGN (*.pgn)")
        if path:
            self.load(Path(path))

    def load(self, path):
        try:
            if path.stat().st_size > 1_000_000:
                raise ValueError("Файл больше 1 МБ.")
            with path.open(encoding="utf-8-sig") as file:
                record = load_game(file)
        except (OSError, UnicodeError, ValueError) as exc:
            QMessageBox.warning(self, "Не удалось открыть партию", str(exc))
            return
        self.replay = record
        self.step = 0
        self.title.setText(f"{record.white} — {record.black} ({record.result})")
        self.refresh()

    def advance(self, delta):
        if self.replay:
            self.step = max(0, min(len(self.replay.moves), self.step + delta))
            self.refresh()

    def refresh(self):
        board = chess.Board(self.replay.positions[self.step])
        for i, cell in enumerate(self.cells):
            piece = board.piece_at(chess.square(i % 8, 7 - i // 8))
            cell.setText(SYMBOLS[piece.symbol()] if piece else "")
        last = self.replay.moves[self.step-1] if self.step else "начальная позиция"
        self.info.setText(f"Полуход {self.step} из {len(self.replay.moves)}: {last}")
        for index, button in enumerate(self.control):
            button.setEnabled(self.step > 0 if index < 2 else self.step < len(self.replay.moves))


if __name__ == "__main__":
    app = QApplication(sys.argv[:1])
    window = Window()
    window.load(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "examples" / "sample.pgn")
    window.show()
    sys.exit(app.exec())
