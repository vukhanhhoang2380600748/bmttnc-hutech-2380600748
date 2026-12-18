import hashlib
import os
import sys

from Crypto.Hash import SHA3_256
from PyQt5.QtWidgets import (
    QApplication,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

# Import custom MD5 implementation from md5_hash.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from md5_hash import md5 as custom_md5


class HashDesktopWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hash Functions Demo — MD5, SHA-256, SHA-3, BLAKE2 (Lab 04 - Câu 03)")
        self.resize(740, 480)
        self._build_ui()

    def _build_ui(self):
        central = QWidget(self)
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        title = QLabel("HASH FUNCTIONS DEMO (MD5 / SHA-256 / SHA-3 / BLAKE2)")
        title.setStyleSheet("font-size: 15pt; font-weight: bold; padding: 4px;")
        layout.addWidget(title)

        layout.addWidget(QLabel("Nhập chuỗi cần băm:"))
        self.txt_input = QTextEdit()
        self.txt_input.setMaximumHeight(85)
        self.txt_input.setPlaceholderText("Ví dụ: hutech university")
        layout.addWidget(self.txt_input)

        btn_row = QHBoxLayout()
        self.btn_hash = QPushButton("Calculate All Hashes")
        self.btn_hash.clicked.connect(self.calculate_all_hashes)
        btn_row.addWidget(self.btn_hash)

        self.btn_clear = QPushButton("Clear")
        self.btn_clear.clicked.connect(self.clear_all)
        btn_row.addWidget(self.btn_clear)
        layout.addLayout(btn_row)

        form = QFormLayout()
        self.txt_md5_custom = QLineEdit()
        self.txt_md5_custom.setReadOnly(True)
        form.addRow("MD5 (Custom):", self.txt_md5_custom)

        self.txt_md5_lib = QLineEdit()
        self.txt_md5_lib.setReadOnly(True)
        form.addRow("MD5 (Library):", self.txt_md5_lib)

        self.txt_sha256 = QLineEdit()
        self.txt_sha256.setReadOnly(True)
        form.addRow("SHA-256:", self.txt_sha256)

        self.txt_sha3 = QLineEdit()
        self.txt_sha3.setReadOnly(True)
        form.addRow("SHA-3 (256):", self.txt_sha3)

        self.txt_blake2 = QTextEdit()
        self.txt_blake2.setReadOnly(True)
        self.txt_blake2.setMaximumHeight(75)
        form.addRow("BLAKE2b (64B):", self.txt_blake2)

        layout.addLayout(form)

    def calculate_all_hashes(self):
        text = self.txt_input.toPlainText()
        data = text.encode("utf-8")

        self.txt_md5_custom.setText(custom_md5(data))
        self.txt_md5_lib.setText(hashlib.md5(data).hexdigest())
        self.txt_sha256.setText(hashlib.sha256(data).hexdigest())
        self.txt_sha3.setText(SHA3_256.new(data).hexdigest())
        self.txt_blake2.setText(hashlib.blake2b(data, digest_size=64).hexdigest())

    def clear_all(self):
        self.txt_input.clear()
        self.txt_md5_custom.clear()
        self.txt_md5_lib.clear()
        self.txt_sha256.clear()
        self.txt_sha3.clear()
        self.txt_blake2.clear()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HashDesktopWindow()
    window.show()
    sys.exit(app.exec_())
