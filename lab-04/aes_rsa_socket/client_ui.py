import os
import socket
import sys
import threading

from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Util.Padding import pad, unpad
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message.encode("utf-8"), AES.block_size))
    return cipher.iv + ciphertext


def decrypt_message(key, encrypted_message):
    iv = encrypted_message[:AES.block_size]
    ciphertext = encrypted_message[AES.block_size:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_message = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return decrypted_message.decode("utf-8")


class AESRSAChatWindow(QMainWindow):
    message_received = pyqtSignal(str)
    status_changed = pyqtSignal(str, bool)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("AES + RSA Secure Socket Chat (Lab 04 - Câu 01)")
        self.resize(620, 480)

        self.client_socket = None
        self.aes_key = None
        self.connected = False

        self._build_ui()
        self.message_received.connect(self._append_log)
        self.status_changed.connect(self._on_status_changed)

    def _build_ui(self):
        central = QWidget(self)
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        title = QLabel("AES + RSA SECURE SOCKET CHAT")
        title.setStyleSheet("font-size: 16pt; font-weight: bold; padding: 4px;")
        layout.addWidget(title)

        conn_row = QHBoxLayout()
        conn_row.addWidget(QLabel("Host:"))
        self.txt_host = QLineEdit("localhost")
        conn_row.addWidget(self.txt_host)
        conn_row.addWidget(QLabel("Port:"))
        self.txt_port = QLineEdit("12345")
        self.txt_port.setFixedWidth(80)
        conn_row.addWidget(self.txt_port)

        self.btn_connect = QPushButton("Connect")
        self.btn_connect.clicked.connect(self.connect_to_server)
        conn_row.addWidget(self.btn_connect)

        self.btn_disconnect = QPushButton("Disconnect")
        self.btn_disconnect.setEnabled(False)
        self.btn_disconnect.clicked.connect(self.disconnect_from_server)
        conn_row.addWidget(self.btn_disconnect)
        layout.addLayout(conn_row)

        self.lbl_status = QLabel("Status: Disconnected")
        self.lbl_status.setStyleSheet("color: #666; font-weight: bold;")
        layout.addWidget(self.lbl_status)

        self.txt_chat = QTextEdit()
        self.txt_chat.setReadOnly(True)
        layout.addWidget(self.txt_chat)

        send_row = QHBoxLayout()
        self.txt_message = QLineEdit()
        self.txt_message.setPlaceholderText("Nhập tin nhắn cần gửi (nhấn Enter hoặc Send)...")
        self.txt_message.returnPressed.connect(self.send_message)
        send_row.addWidget(self.txt_message)

        self.btn_send = QPushButton("Send")
        self.btn_send.setEnabled(False)
        self.btn_send.clicked.connect(self.send_message)
        send_row.addWidget(self.btn_send)
        layout.addLayout(send_row)

    def _append_log(self, text):
        self.txt_chat.append(text)

    def _on_status_changed(self, status_text, is_connected):
        self.connected = is_connected
        self.lbl_status.setText(f"Status: {status_text}")
        self.btn_connect.setEnabled(not is_connected)
        self.btn_disconnect.setEnabled(is_connected)
        self.btn_send.setEnabled(is_connected)

    def connect_to_server(self):
        host = self.txt_host.text().strip()
        try:
            port = int(self.txt_port.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Error", "Port phải là số nguyên.")
            return

        self.btn_connect.setEnabled(False)
        self.lbl_status.setText("Status: Connecting & exchanging RSA/AES keys...")

        def worker():
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((host, port))

                client_key = RSA.generate(2048)
                _server_public_key = RSA.import_key(sock.recv(2048))
                sock.send(client_key.publickey().export_key(format="PEM"))

                encrypted_aes_key = sock.recv(2048)
                cipher_rsa = PKCS1_OAEP.new(client_key)
                aes_key = cipher_rsa.decrypt(encrypted_aes_key)

                self.client_socket = sock
                self.aes_key = aes_key
                self.status_changed.emit(f"Connected ({host}:{port}) | AES key: {aes_key.hex()[:12]}...", True)
                self.message_received.emit(f"[System] Connected securely to {host}:{port}")

                while True:
                    encrypted_message = sock.recv(1024)
                    if not encrypted_message:
                        break
                    decrypted = decrypt_message(aes_key, encrypted_message)
                    self.message_received.emit(f"Received: {decrypted}")
            except Exception as e:
                if self.connected or self.client_socket is None:
                    self.message_received.emit(f"[System] Connection closed/error: {e}")
            finally:
                self._cleanup_socket()
                self.status_changed.emit("Disconnected", False)

        threading.Thread(target=worker, daemon=True).start()

    def send_message(self):
        if not self.connected or not self.client_socket or not self.aes_key:
            return
        message = self.txt_message.text().strip()
        if not message:
            return
        try:
            encrypted = encrypt_message(self.aes_key, message)
            self.client_socket.send(encrypted)
            self._append_log(f"You: {message}")
            self.txt_message.clear()
            if message == "exit":
                self.disconnect_from_server()
        except OSError as e:
            QMessageBox.warning(self, "Send Error", str(e))

    def _cleanup_socket(self):
        sock = self.client_socket
        self.client_socket = None
        self.aes_key = None
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass

    def disconnect_from_server(self):
        self._cleanup_socket()
        self._on_status_changed("Disconnected", False)

    def closeEvent(self, event):
        self._cleanup_socket()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AESRSAChatWindow()
    window.show()
    sys.exit(app.exec_())
