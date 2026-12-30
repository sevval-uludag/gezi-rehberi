from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QFormLayout,
    QLineEdit, QPushButton, QLabel, QMessageBox
)
from PyQt5.QtCore import Qt, pyqtSignal


class GirisEkrani(QWidget):
    giris_basarili = pyqtSignal(object)

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Üye Girişli Kütahya Gezi Rehberi - Giriş")
        self.resize(780, 400)
        self._arayuz_kur()

    def _arayuz_kur(self):
        ana_duzen = QVBoxLayout(self)
        ana_duzen.setContentsMargins(24, 24, 24, 24)
        ana_duzen.setSpacing(16)

        baslik = QLabel("Kütahya Gezi Rehberi")
        baslik.setObjectName("BaslikLabel")
        baslik.setAlignment(Qt.AlignCenter)
        ana_duzen.addWidget(baslik)

        icerik = QHBoxLayout()
        icerik.setSpacing(20)

        giris_grubu = QGroupBox("Üye Girişi")
        giris_form = QFormLayout(giris_grubu)
        giris_form.setSpacing(12)

        self.giris_kadi = QLineEdit()
        self.giris_kadi.setPlaceholderText("Kullanıcı adınız")
        self.giris_sifre = QLineEdit()
        self.giris_sifre.setEchoMode(QLineEdit.Password)
        self.giris_sifre.setPlaceholderText("Parolanız")
        self.giris_sifre.returnPressed.connect(self._giris_yap)

        giris_btn = QPushButton("Giriş Yap")
        giris_btn.clicked.connect(self._giris_yap)

        giris_form.addRow("Kullanıcı Adı:", self.giris_kadi)
        giris_form.addRow("Parola:", self.giris_sifre)
        giris_form.addRow(giris_btn)

        kayit_grubu = QGroupBox("Yeni Üye Kaydı")
        kayit_form = QFormLayout(kayit_grubu)
        kayit_form.setSpacing(10)

        self.kayit_adsoyad = QLineEdit()
        self.kayit_kadi = QLineEdit()
        self.kayit_eposta = QLineEdit()
        self.kayit_sifre = QLineEdit()
        self.kayit_sifre.setEchoMode(QLineEdit.Password)

        kayit_btn = QPushButton("Kayıt Ol")
        kayit_btn.clicked.connect(self._kayit_ol)

        kayit_form.addRow("Ad Soyad:", self.kayit_adsoyad)
        kayit_form.addRow("Kullanıcı Adı:", self.kayit_kadi)
        kayit_form.addRow("E-posta:", self.kayit_eposta)
        kayit_form.addRow("Parola:", self.kayit_sifre)
        kayit_form.addRow(kayit_btn)

        icerik.addWidget(giris_grubu)
        icerik.addWidget(kayit_grubu)
        ana_duzen.addLayout(icerik)

        ipucu = QLabel("Örnek hesaplar — Admin: admin / admin123   |   Üye: sevval / 1234")
        ipucu.setAlignment(Qt.AlignCenter)
        ipucu.setStyleSheet("color: #64748B; font-size: 11px;")
        ana_duzen.addWidget(ipucu)

    def _giris_yap(self):
        kadi = self.giris_kadi.text().strip()
        sifre = self.giris_sifre.text()
        if not kadi or not sifre:
            QMessageBox.warning(self, "Eksik Alan", "Kullanıcı adı ve parola boş bırakılamaz.")
            return

        kullanici = self.db.kullanici_giris(kadi, sifre)
        if not kullanici:
            QMessageBox.warning(self, "Hatalı Giriş", "Kullanıcı adı veya parola yanlış.")
            return

        self.giris_sifre.clear()
        self.giris_basarili.emit(kullanici)

    def _kayit_ol(self):
        ad_soyad = self.kayit_adsoyad.text().strip()
        kadi = self.kayit_kadi.text().strip()
        eposta = self.kayit_eposta.text().strip()
        sifre = self.kayit_sifre.text()

        if not ad_soyad or not kadi or not eposta or not sifre:
            QMessageBox.warning(self, "Eksik Alan", "Lütfen tüm kayıt alanlarını doldurun.")
            return
        if "@" not in eposta:
            QMessageBox.warning(self, "Geçersiz E-posta", "Lütfen geçerli bir e-posta adresi girin.")
            return
        if len(sifre) < 4:
            QMessageBox.warning(self, "Zayıf Parola", "Parola en az 4 karakter olmalıdır.")
            return

        basarili, mesaj = self.db.kullanici_kayit(ad_soyad, kadi, eposta, sifre, rol="uye")
        if basarili:
            QMessageBox.information(self, "Başarılı", f"{mesaj} Şimdi giriş yapabilirsiniz.")
            self.kayit_adsoyad.clear()
            self.kayit_kadi.clear()
            self.kayit_eposta.clear()
            self.kayit_sifre.clear()
        else:
            QMessageBox.warning(self, "Hata", mesaj)
