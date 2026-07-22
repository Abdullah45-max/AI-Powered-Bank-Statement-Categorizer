import sys
from PyQt5.QtWidgets import QApplication
from gui import BankCategorizerWindow, DARK
from utils import configure_logging

if __name__ == "__main__":
    configure_logging(); app=QApplication(sys.argv); app.setStyleSheet(DARK); window=BankCategorizerWindow(); window.show(); raise SystemExit(app.exec_())
