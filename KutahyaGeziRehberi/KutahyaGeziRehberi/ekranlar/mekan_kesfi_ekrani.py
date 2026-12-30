from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QPushButton, QLabel, QMessageBox,
    QDialog, QFormLayout, QTextEdit, QDoubleSpinBox, QInputDialog
)
from PyQt5.QtCore import Qt


class MekanDialog(QDialog):
    def __init__(self, parent=None, mekan=None):
        super().__init__(parent)
        self.setWindowTitle("Mekân Düzenle" if mekan else "Yeni Mekân Ekle")
        self.resize(420, 360)
        form = QFormLayout(self)

        self.ad = QLineEdit(mekan.ad if mekan else "")
        self.ilce = QLineEdit(mekan.ilce if mekan else "")
        self.kategori = QComboBox()
        self.kategori.setEditable(True)
        self.kategori.addItems(["Tarihi", "Kültürel", "Doğal", "Gastronomi"])
        if mekan:
            self.kategori.setCurrentText(mekan.kategori)

        self.ucret = QDoubleSpinBox()
        self.ucret.setRange(0, 10000)
        self.ucret.setSuffix(" TL")
        self.ucret.setValue(mekan.giris_ucreti if mekan else 0)

        self.adres = QLineEdit(mekan.adres if mekan else "")
        self.aciklama = QTextEdit(mekan.aciklama if mekan else "")
        self.aciklama.setFixedHeight(80)

        form.addRow("Mekân Adı:", self.ad)
        form.addRow("İlçe:", self.ilce)
        form.addRow("Kategori:", self.kategori)
        form.addRow("Giriş Ücreti:", self.ucret)
        form.addRow("Adres:", self.adres)
        form.addRow("Açıklama:", self.aciklama)

        btn_satir = QHBoxLayout()
        kaydet = QPushButton("Kaydet")
        kaydet.clicked.connect(self._dogrula_ve_kabul)
        iptal = QPushButton("İptal")
        iptal.clicked.connect(self.reject)
        btn_satir.addWidget(kaydet)
        btn_satir.addWidget(iptal)
        form.addRow(btn_satir)

    def _dogrula_ve_kabul(self):
        if not self.ad.text().strip() or not self.ilce.text().strip():
            QMessageBox.warning(self, "Eksik Alan", "Mekân adı ve ilçe zorunludur.")
            return
        self.accept()

    def degerleri_al(self):
        return (
            self.ad.text().strip(),
            self.ilce.text().strip(),
            self.kategori.currentText().strip(),
            self.aciklama.toPlainText().strip(),
            self.adres.text().strip(),
            self.ucret.value(),
        )


class MekanKesfiEkrani(QWidget):
    def __init__(self, db, kullanici, not_ekle_callback=None, veri_degisti_callback=None):
        super().__init__()
        self.db = db
        self.kullanici = kullanici
        self.not_ekle_callback = not_ekle_callback
        self.veri_degisti_callback = veri_degisti_callback
        self.mekanlar = []
        self._arayuz_kur()
        self.yenile()

    def _arayuz_kur(self):
        duzen = QVBoxLayout(self)
        baslik = QLabel("Mekân Keşfi")
        baslik.setObjectName("BaslikLabel")
        baslik.setAlignment(Qt.AlignCenter)
        duzen.addWidget(baslik)

        filtre_satir = QHBoxLayout()
        self.arama_input = QLineEdit()
        self.arama_input.setPlaceholderText("Mekân ara...")
        self.arama_input.textChanged.connect(self._tabloyu_doldur)

        self.ilce_combo = QComboBox()
        self.ilce_combo.currentIndexChanged.connect(self._tabloyu_doldur)

        self.kategori_combo = QComboBox()
        self.kategori_combo.currentIndexChanged.connect(self._tabloyu_doldur)

        self.ucret_combo = QComboBox()
        self.ucret_combo.addItems(["Tümü", "Ücretsiz", "Ücretli"])
        self.ucret_combo.currentIndexChanged.connect(self._tabloyu_doldur)

        filtre_satir.addWidget(self.arama_input, 3)
        filtre_satir.addWidget(self.ilce_combo, 1)
        filtre_satir.addWidget(self.kategori_combo, 1)
        filtre_satir.addWidget(self.ucret_combo, 1)
        duzen.addLayout(filtre_satir)

        self.tablo = QTableWidget(0, 4)
        self.tablo.setHorizontalHeaderLabels(["Mekân", "İlçe", "Kategori", "Giriş Ücreti"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setSelectionBehavior(QTableWidget.SelectRows)
        self.tablo.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tablo.itemSelectionChanged.connect(self._detay_goster)
        duzen.addWidget(self.tablo)

        self.detay_label = QLabel("Detay görmek için bir mekân seçin.")
        self.detay_label.setWordWrap(True)
        self.detay_label.setStyleSheet("background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 4px; padding: 8px;")
        duzen.addWidget(self.detay_label)

        btn_satir = QHBoxLayout()
        fav_btn = QPushButton("Favorilere Ekle")
        fav_btn.clicked.connect(self._favoriye_ekle)
        rota_btn = QPushButton("Rotaya Ekle")
        rota_btn.clicked.connect(self._rotaya_ekle)
        not_btn = QPushButton("Not / Puan Ver")
        not_btn.clicked.connect(self._not_ver)
        btn_satir.addWidget(fav_btn)
        btn_satir.addWidget(rota_btn)
        btn_satir.addWidget(not_btn)
        duzen.addLayout(btn_satir)

        if self.kullanici.admin_mi():
            admin_satir = QHBoxLayout()
            admin_satir.addWidget(QLabel("Yalnızca admin:"))
            ekle_btn = QPushButton("Mekân Ekle")
            ekle_btn.clicked.connect(self._mekan_ekle)
            duzenle_btn = QPushButton("Düzenle")
            duzenle_btn.clicked.connect(self._mekan_duzenle)
            sil_btn = QPushButton("Sil")
            sil_btn.setObjectName("TehlikeBtn")
            sil_btn.clicked.connect(self._mekan_sil)
            admin_satir.addWidget(ekle_btn)
            admin_satir.addWidget(duzenle_btn)
            admin_satir.addWidget(sil_btn)
            duzen.addLayout(admin_satir)

    def yenile(self, arama_metni=None):
        if arama_metni is not None:
            self.arama_input.blockSignals(True)
            self.arama_input.setText(arama_metni)
            self.arama_input.blockSignals(False)

        self.ilce_combo.blockSignals(True)
        secili_ilce = self.ilce_combo.currentText() or "Tümü"
        self.ilce_combo.clear()
        self.ilce_combo.addItem("Tümü")
        self.ilce_combo.addItems(self.db.ilceleri_getir())
        idx = self.ilce_combo.findText(secili_ilce)
        self.ilce_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.ilce_combo.blockSignals(False)

        self.kategori_combo.blockSignals(True)
        secili_kat = self.kategori_combo.currentText() or "Tümü"
        self.kategori_combo.clear()
        self.kategori_combo.addItem("Tümü")
        self.kategori_combo.addItems(self.db.kategorileri_getir())
        idx = self.kategori_combo.findText(secili_kat)
        self.kategori_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.kategori_combo.blockSignals(False)

        self._tabloyu_doldur()

    def _tabloyu_doldur(self):
        self.mekanlar = self.db.mekanlari_getir(
            arama=self.arama_input.text(),
            ilce=self.ilce_combo.currentText() or "Tümü",
            kategori=self.kategori_combo.currentText() or "Tümü",
            ucret_durumu=self.ucret_combo.currentText(),
        )
        self.tablo.setRowCount(len(self.mekanlar))
        for satir, m in enumerate(self.mekanlar):
            self.tablo.setItem(satir, 0, QTableWidgetItem(m.ad))
            self.tablo.setItem(satir, 1, QTableWidgetItem(m.ilce))
            self.tablo.setItem(satir, 2, QTableWidgetItem(m.kategori))
            ucret_yazi = "Ücretsiz" if m.giris_ucreti == 0 else f"{m.giris_ucreti:.2f} TL"
            self.tablo.setItem(satir, 3, QTableWidgetItem(ucret_yazi))

    def _secili_mekan(self):
        satir = self.tablo.currentRow()
        if satir < 0 or satir >= len(self.mekanlar):
            return None
        return self.mekanlar[satir]

    def _detay_goster(self):
        m = self._secili_mekan()
        if not m:
            return
        self.detay_label.setText(f"<b>{m.ad}</b> ({m.ilce} / {m.kategori})<br>{m.aciklama}<br><i>Adres: {m.adres}</i>")

    def _favoriye_ekle(self):
        m = self._secili_mekan()
        if not m:
            QMessageBox.information(self, "Seçim Yok", "Lütfen bir mekân seçin.")
            return
        if self.db.favori_ekle(self.kullanici.id, m.id):
            QMessageBox.information(self, "Favori", f"'{m.ad}' favorilere eklendi.")
            if self.veri_degisti_callback:
                self.veri_degisti_callback()
        else:
            QMessageBox.information(self, "Favori", "Bu mekân zaten favorilerinizde.")

    def _rotaya_ekle(self):
        m = self._secili_mekan()
        if not m:
            QMessageBox.information(self, "Seçim Yok", "Lütfen bir mekân seçin.")
            return
        rotalar = self.db.rotalari_getir(self.kullanici.id)
        if not rotalar:
            QMessageBox.information(self, "Rota Yok", "Önce 'Gezi Rotaları' ekranından bir rota oluşturun.")
            return
        secenekler = [f"{r.id} - {r.baslik}" for r in rotalar]
        secim, ok = QInputDialog.getItem(self, "Rotaya Ekle", "Rota seçin:", secenekler, 0, False)
        if ok and secim:
            rota_id = int(secim.split(" - ")[0])
            if self.db.rota_durak_ekle(rota_id, m.id):
                QMessageBox.information(self, "Başarılı", f"'{m.ad}' rotaya eklendi.")
                if self.veri_degisti_callback:
                    self.veri_degisti_callback()
            else:
                QMessageBox.information(self, "Bilgi", "Bu mekân zaten seçili rotada yer alıyor.")

    def _not_ver(self):
        m = self._secili_mekan()
        if not m:
            QMessageBox.information(self, "Seçim Yok", "Lütfen bir mekân seçin.")
            return
        if self.not_ekle_callback:
            self.not_ekle_callback(m.id)

    def _mekan_ekle(self):
        dlg = MekanDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            self.db.mekan_ekle(*dlg.degerleri_al())
            self.yenile()
            if self.veri_degisti_callback:
                self.veri_degisti_callback()

    def _mekan_duzenle(self):
        m = self._secili_mekan()
        if not m:
            QMessageBox.information(self, "Seçim Yok", "Düzenlenecek mekânı seçin.")
            return
        dlg = MekanDialog(self, mekan=m)
        if dlg.exec_() == QDialog.Accepted:
            self.db.mekan_guncelle(m.id, *dlg.degerleri_al())
            self.yenile()
            if self.veri_degisti_callback:
                self.veri_degisti_callback()

    def _mekan_sil(self):
        m = self._secili_mekan()
        if not m:
            QMessageBox.information(self, "Seçim Yok", "Silinecek mekânı seçin.")
            return
        onay = QMessageBox.question(self, "Silme Onayı", f"'{m.ad}' kaydını silmek istiyor musunuz?")
        if onay == QMessageBox.Yes:
            self.db.mekan_sil(m.id)
            self.yenile()
            if self.veri_degisti_callback:
                self.veri_degisti_callback()
