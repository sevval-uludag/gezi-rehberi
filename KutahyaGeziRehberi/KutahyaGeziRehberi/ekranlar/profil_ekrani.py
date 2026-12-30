from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QFormLayout, QLineEdit,
    QLabel, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt


class ProfilEkrani(QWidget):
    def __init__(self, db, kullanici):
        super().__init__()
        self.db = db
        self.kullanici = kullanici
        self._arayuz_kur()

    def _arayuz_kur(self):
        duzen = QVBoxLayout(self)
        baslik = QLabel("Profilim")
        baslik.setObjectName("BaslikLabel")
        baslik.setAlignment(Qt.AlignCenter)
        duzen.addWidget(baslik)

        bilgi_grubu = QGroupBox("Hesap Bilgileri")
        bilgi_form = QFormLayout(bilgi_grubu)
        self.ad_input = QLineEdit(self.kullanici.ad_soyad)
        self.kadi_label = QLabel(self.kullanici.kullanici_adi)
        self.eposta_input = QLineEdit(self.kullanici.eposta)
        self.rol_label = QLabel("Yönetici (admin)" if self.kullanici.admin_mi() else "Üye (standart)")

        kaydet_btn = QPushButton("Bilgileri Güncelle")
        kaydet_btn.clicked.connect(self._bilgi_guncelle)

        bilgi_form.addRow("Kullanıcı Adı:", self.kadi_label)
        bilgi_form.addRow("Rol:", self.rol_label)
        bilgi_form.addRow("Ad Soyad:", self.ad_input)
        bilgi_form.addRow("E-posta:", self.eposta_input)
        bilgi_form.addRow(kaydet_btn)
        duzen.addWidget(bilgi_grubu)

        sifre_grubu = QGroupBox("Şifre Değiştir")
        sifre_form = QFormLayout(sifre_grubu)
        self.eski_sifre = QLineEdit()
        self.eski_sifre.setEchoMode(QLineEdit.Password)
        self.yeni_sifre = QLineEdit()
        self.yeni_sifre.setEchoMode(QLineEdit.Password)
        sifre_btn = QPushButton("Şifreyi Güncelle")
        sifre_btn.clicked.connect(self._sifre_guncelle)

        sifre_form.addRow("Mevcut Şifre:", self.eski_sifre)
        sifre_form.addRow("Yeni Şifre:", self.yeni_sifre)
        sifre_form.addRow(sifre_btn)
        duzen.addWidget(sifre_grubu)
        duzen.addStretch()

    def _bilgi_guncelle(self):
        ad = self.ad_input.text().strip()
        eposta = self.eposta_input.text().strip()
        if not ad or "@" not in eposta:
            QMessageBox.warning(self, "Hatalı Bilgi", "Geçerli ad soyad ve e-posta girin.")
            return
        self.db.kullanici_bilgi_guncelle(self.kullanici.id, ad, eposta)
        self.kullanici.ad_soyad = ad
        self.kullanici.eposta = eposta
        QMessageBox.information(self, "Başarılı", "Profil bilgileriniz güncellendi.")

    def _sifre_guncelle(self):
        if len(self.yeni_sifre.text()) < 4:
            QMessageBox.warning(self, "Zayıf Şifre", "Yeni şifre en az 4 karakter olmalıdır.")
            return
        ok, mesaj = self.db.sifre_degistir(self.kullanici.id, self.eski_sifre.text(), self.yeni_sifre.text())
        if ok:
            self.eski_sifre.clear()
            self.yeni_sifre.clear()
            QMessageBox.information(self, "Başarılı", mesaj)
        else:
            QMessageBox.warning(self, "Hata", mesaj)
