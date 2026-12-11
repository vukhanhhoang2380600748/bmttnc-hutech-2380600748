import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.rsa_ecc_signature import Ui_MainWindow
import requests


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # RSA signals
        self.ui.btn_rsa_gen_keys.clicked.connect(self.call_api_rsa_gen_keys)
        self.ui.btn_rsa_sign.clicked.connect(self.call_api_rsa_sign)
        self.ui.btn_rsa_verify.clicked.connect(self.call_api_rsa_verify)

        # ECC signals
        self.ui.btn_ecc_gen_keys.clicked.connect(self.call_api_ecc_gen_keys)
        self.ui.btn_ecc_sign.clicked.connect(self.call_api_ecc_sign)
        self.ui.btn_ecc_verify.clicked.connect(self.call_api_ecc_verify)

    def _show_message(self, text):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Information)
        msg.setText(text)
        msg.exec_()

    # --- RSA ---
    def call_api_rsa_gen_keys(self):
        url = "http://127.0.0.1:5000/api/rsa/generate_keys"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                self._show_message("RSA: " + data["message"])
            else:
                print("Error while calling RSA generate_keys API")
        except requests.exceptions.RequestException as e:
            print("Error: %s" % str(e))

    def call_api_rsa_sign(self):
        url = "http://127.0.0.1:5000/api/rsa/sign"
        payload = {
            "message": self.ui.txt_rsa_info.toPlainText(),
        }
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                data = response.json()
                self.ui.txt_rsa_sign.setText(data["signature"])
                self._show_message("RSA Signed Successfully")
            else:
                print("Error while calling RSA sign API")
        except requests.exceptions.RequestException as e:
            print("Error: %s" % str(e))

    def call_api_rsa_verify(self):
        url = "http://127.0.0.1:5000/api/rsa/verify"
        payload = {
            "message": self.ui.txt_rsa_info.toPlainText(),
            "signature": self.ui.txt_rsa_sign.toPlainText()
        }
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                data = response.json()
                if data["is_verified"]:
                    self._show_message("RSA Verified Successfully")
                else:
                    self._show_message("RSA Verified Fail")
            else:
                print("Error while calling RSA verify API")
        except requests.exceptions.RequestException as e:
            print("Error: %s" % str(e))

    # --- ECC ---
    def call_api_ecc_gen_keys(self):
        url = "http://127.0.0.1:5000/api/ecc/generate_keys"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                self._show_message("ECC: " + data["message"])
            else:
                print("Error while calling ECC generate_keys API")
        except requests.exceptions.RequestException as e:
            print("Error: %s" % str(e))

    def call_api_ecc_sign(self):
        url = "http://127.0.0.1:5000/api/ecc/sign"
        payload = {
            "message": self.ui.txt_ecc_info.toPlainText(),
        }
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                data = response.json()
                self.ui.txt_ecc_sign.setText(data["signature"])
                self._show_message("ECC Signed Successfully")
            else:
                print("Error while calling ECC sign API")
        except requests.exceptions.RequestException as e:
            print("Error: %s" % str(e))

    def call_api_ecc_verify(self):
        url = "http://127.0.0.1:5000/api/ecc/verify"
        payload = {
            "message": self.ui.txt_ecc_info.toPlainText(),
            "signature": self.ui.txt_ecc_sign.toPlainText()
        }
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                data = response.json()
                if data["is_verified"]:
                    self._show_message("ECC Verified Successfully")
                else:
                    self._show_message("ECC Verified Fail")
            else:
                print("Error while calling ECC verify API")
        except requests.exceptions.RequestException as e:
            print("Error: %s" % str(e))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
