import sys
import os
from PyQt5.QtWidgets import QApplication

from veritabani import VeritabaniYoneticisi
from ornek_veri import ornek_verileri_yukle
from ekranlar.giris_ekrani import GirisEkrani
from ekranlar.ana_pencere import AnaPencere


class UygulamaKontrolcusu:
    def __init__(self, app):
        self.app = app
        self.db = VeritabaniYoneticisi()
        ornek_verileri_yukle(self.db)
        self.giris_ekrani = None
        self.ana_pencere = None
        self._stil_yukle()
        self.giris_goster()

    def _stil_yukle(self):
        stil_yolu = os.path.join(os.path.dirname(__file__), "stil.qss")
        if os.path.exists(stil_yolu):
            with open(stil_yolu, "r", encoding="utf-8") as f:
                self.app.setStyleSheet(f.read())

    def giris_goster(self):
        self.giris_ekrani = GirisEkrani(self.db)
        self.giris_ekrani.giris_basarili.connect(self.ana_pencere_goster)
        self.giris_ekrani.show()

    def ana_pencere_goster(self, kullanici):
        self.giris_ekrani.close()
        self.ana_pencere = AnaPencere(self.db, kullanici)
        self.ana_pencere.cikis_yapildi.connect(self.giris_goster)
        self.ana_pencere.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    kontrolcu = UygulamaKontrolcusu(app)
    sys.exit(app.exec_())
