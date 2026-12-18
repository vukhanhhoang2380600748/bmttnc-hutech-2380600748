import os
import sys
import threading

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import dh
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import (
    QApplication,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

KEY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server_public_key.pem")


class DHKeyPairWindow(QMainWindow):
    server_generated = pyqtSignal(str, str)
    client_derived = pyqtSignal(str, str, str)
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Diffie-Hellman Key Exchange (Lab 04 - Câu 02)")
        self.resize(780, 560)

        self.server_private_key = None

        self._build_ui()
        self.server_generated.connect(self._on_server_generated)
        self.client_derived.connect(self._on_client_derived)
        self.error_occurred.connect(self._on_error)

    def _build_ui(self):
        central = QWidget(self)
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        title = QLabel("DIFFIE-HELLMAN KEY PAIR EXCHANGE")
        title.setStyleSheet("font-size: 16pt; font-weight: bold; padding: 4px;")
        layout.addWidget(title)

        # Server group
        grp_server = QGroupBox("1. Server — Generate DH Parameters & Public Key")
        s_layout = QVBoxLayout(grp_server)
        s_btn_row = QHBoxLayout()
        self.btn_gen_server = QPushButton("Generate Server Key Pair (2048-bit)")
        self.btn_gen_server.clicked.connect(self.generate_server_keys)
        s_btn_row.addWidget(self.btn_gen_server)

        self.btn_load_server = QPushButton("Load Existing server_public_key.pem")
        self.btn_load_server.clicked.connect(self.load_existing_server_key)
        s_btn_row.addWidget(self.btn_load_server)
        s_layout.addLayout(s_btn_row)

        self.txt_server_pub = QTextEdit()
        self.txt_server_pub.setReadOnly(True)
        self.txt_server_pub.setPlaceholderText("Server Public Key (PEM) sẽ hiển thị ở đây...")
        s_layout.addWidget(self.txt_server_pub)
        layout.addWidget(grp_server)

        # Client group
        grp_client = QGroupBox("2. Client — Derive Shared Secret")
        c_layout = QVBoxLayout(grp_client)
        self.btn_derive = QPushButton("Generate Client Key & Derive Shared Secret")
        self.btn_derive.clicked.connect(self.derive_client_secret)
        c_layout.addWidget(self.btn_derive)

        c_layout.addWidget(QLabel("Client Public Key (PEM):"))
        self.txt_client_pub = QTextEdit()
        self.txt_client_pub.setReadOnly(True)
        self.txt_client_pub.setMaximumHeight(110)
        c_layout.addWidget(self.txt_client_pub)

        c_layout.addWidget(QLabel("Derived Shared Secret (Hex):"))
        self.txt_shared_secret = QTextEdit()
        self.txt_shared_secret.setReadOnly(True)
        self.txt_shared_secret.setMaximumHeight(110)
        c_layout.addWidget(self.txt_shared_secret)
        layout.addWidget(grp_client)

        self.lbl_status = QLabel("Status: Ready")
        self.lbl_status.setStyleSheet("font-weight: bold; color: #333;")
        layout.addWidget(self.lbl_status)

    def generate_server_keys(self):
        self.btn_gen_server.setEnabled(False)
        self.lbl_status.setText("Status: Generating 2048-bit DH parameters (có thể mất 10-30 giây)...")

        def worker():
            try:
                parameters = dh.generate_parameters(generator=2, key_size=2048)
                private_key = parameters.generate_private_key()
                public_key = private_key.public_key()
                pem_bytes = public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo,
                )
                with open(KEY_FILE, "wb") as f:
                    f.write(pem_bytes)
                self.server_private_key = private_key
                self.server_generated.emit(pem_bytes.decode("utf-8"), f"Saved {KEY_FILE}")
            except Exception as e:
                self.error_occurred.emit(str(e))

        threading.Thread(target=worker, daemon=True).start()

    def load_existing_server_key(self):
        if not os.path.exists(KEY_FILE):
            QMessageBox.warning(self, "Not Found", f"Không tìm thấy file {KEY_FILE}. Hãy tạo khóa Server trước.")
            return
        with open(KEY_FILE, "rb") as f:
            pem_text = f.read().decode("utf-8")
        self.txt_server_pub.setText(pem_text)
        self.lbl_status.setText(f"Status: Loaded {KEY_FILE}")

    def derive_client_secret(self):
        if not os.path.exists(KEY_FILE):
            QMessageBox.warning(self, "Missing Key", "Chưa có server_public_key.pem. Hãy bấm Generate Server Key Pair trước.")
            return

        self.btn_derive.setEnabled(False)
        self.lbl_status.setText("Status: Generating client key & computing shared secret...")

        def worker():
            try:
                with open(KEY_FILE, "rb") as f:
                    server_public_key = serialization.load_pem_public_key(f.read())

                parameters = server_public_key.parameters()
                client_private_key = parameters.generate_private_key()
                client_public_key = client_private_key.public_key()

                client_pub_pem = client_public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo,
                ).decode("utf-8")

                shared_secret = client_private_key.exchange(server_public_key).hex()

                verify_note = "Derived Shared Secret thành công!"
                if self.server_private_key is not None:
                    server_shared = self.server_private_key.exchange(client_public_key).hex()
                    if server_shared == shared_secret:
                        verify_note = "Derived Shared Secret thành công! (Khớp 100% giữa Server & Client)"

                self.client_derived.emit(client_pub_pem, shared_secret, verify_note)
            except Exception as e:
                self.error_occurred.emit(str(e))

        threading.Thread(target=worker, daemon=True).start()

    def _on_server_generated(self, pem_text, status_msg):
        self.txt_server_pub.setText(pem_text)
        self.lbl_status.setText(f"Status: {status_msg}")
        self.btn_gen_server.setEnabled(True)
        QMessageBox.information(self, "Success", "Server DH Key Pair generated and saved!")

    def _on_client_derived(self, client_pub_pem, shared_hex, status_msg):
        self.txt_client_pub.setText(client_pub_pem)
        self.txt_shared_secret.setText(shared_hex)
        self.lbl_status.setText(f"Status: {status_msg}")
        self.btn_derive.setEnabled(True)
        QMessageBox.information(self, "Success", status_msg)

    def _on_error(self, err):
        self.btn_gen_server.setEnabled(True)
        self.btn_derive.setEnabled(True)
        self.lbl_status.setText(f"Status: Error - {err}")
        QMessageBox.critical(self, "Error", err)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DHKeyPairWindow()
    window.show()
    sys.exit(app.exec_())
