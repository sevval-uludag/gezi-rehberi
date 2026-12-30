from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QHeaderView, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt


class FavorilerButceEkrani(QWidget):
    def __init__(self, db, kullanici):
        super().__init__()
        self.db = db
        self.kullanici = kullanici
        self.favoriler = []
        self._arayuz_kur()
        self.yenile()

    def _arayuz_kur(self):
        duzen = QVBoxLayout(self)
        baslik = QLabel("Favorilerim ve Tahmini Bütçe")
        baslik.setObjectName("BaslikLabel")
        baslik.setAlignment(Qt.AlignCenter)
        duzen.addWidget(baslik)

        self.tablo = QTableWidget(0, 4)
        self.tablo.setHorizontalHeaderLabels(["Seç", "Mekân", "İlçe", "Giriş Ücreti"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tablo.itemChanged.connect(self._butce_hesapla)
        duzen.addWidget(self.tablo)

        ozet_satir = QHBoxLayout()
        self.secili_label = QLabel("Seçili mekân: 0")
        self.toplam_label = QLabel("Tahmini giriş ücreti toplamı: 0.00 TL")
        self.toplam_label.setObjectName("AltBaslikLabel")
        ozet_satir.addWidget(self.secili_label)
        ozet_satir.addStretch()
        ozet_satir.addWidget(self.toplam_label)
        duzen.addLayout(ozet_satir)

        btn_satir = QHBoxLayout()
        hesapla_btn = QPushButton("Bütçeyi Hesapla")
        hesapla_btn.clicked.connect(self._butce_hesapla)
        cikar_btn = QPushButton("Favorilerden Çıkar")
        cikar_btn.setObjectName("TehlikeBtn")
        cikar_btn.clicked.connect(self._favoriden_cikar)
        btn_satir.addWidget(hesapla_btn)
        btn_satir.addWidget(cikar_btn)
        duzen.addLayout(btn_satir)

    def yenile(self):
        self.tablo.blockSignals(True)
        self.favoriler = self.db.favorileri_getir(self.kullanici.id)
        self.tablo.setRowCount(len(self.favoriler))
        for i, m in enumerate(self.favoriler):
            sec_item = QTableWidgetItem()
            sec_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            sec_item.setCheckState(Qt.Checked)
            self.tablo.setItem(i, 0, sec_item)
            self.tablo.setItem(i, 1, QTableWidgetItem(m.ad))
            self.tablo.setItem(i, 2, QTableWidgetItem(m.ilce))
            ucret_yazi = "Ücretsiz" if m.giris_ucreti == 0 else f"{m.giris_ucreti:.2f} TL"
            self.tablo.setItem(i, 3, QTableWidgetItem(ucret_yazi))
        self.tablo.blockSignals(False)
        self._butce_hesapla()

    def _butce_hesapla(self):
        toplam = 0.0
        secili = 0
        for i, m in enumerate(self.favoriler):
            item = self.tablo.item(i, 0)
            if item and item.checkState() == Qt.Checked:
                secili += 1
                toplam += m.giris_ucreti
        self.secili_label.setText(f"Seçili mekân: {secili}")
        self.toplam_label.setText(f"Tahmini giriş ücreti toplamı: {toplam:.2f} TL")

    def _favoriden_cikar(self):
        satir = self.tablo.currentRow()
        if satir < 0 or satir >= len(self.favoriler):
            QMessageBox.information(self, "Seçim Yok", "Lütfen listeden bir mekân seçin.")
            return
        m = self.favoriler[satir]
        self.db.favori_cikar(self.kullanici.id, m.id)
        self.yenile()
