from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QSpinBox,
    QPushButton, QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QInputDialog
)
from PyQt5.QtCore import Qt


class RotaEkrani(QWidget):
    def __init__(self, db, kullanici):
        super().__init__()
        self.db = db
        self.kullanici = kullanici
        self.rotalar = []
        self.aktif_duraklar = []
        self._arayuz_kur()
        self.yenile()

    def _arayuz_kur(self):
        duzen = QVBoxLayout(self)
        baslik = QLabel("Gezi Rotalarım")
        baslik.setObjectName("BaslikLabel")
        baslik.setAlignment(Qt.AlignCenter)
        duzen.addWidget(baslik)

        ust_satir = QHBoxLayout()
        ust_satir.addWidget(QLabel("Kayıtlı Rota:"))
        self.rota_combo = QComboBox()
        self.rota_combo.currentIndexChanged.connect(self._rota_secildi)
        rota_sil_btn = QPushButton("Rotayı Sil")
        rota_sil_btn.setObjectName("TehlikeBtn")
        rota_sil_btn.clicked.connect(self._rota_sil)
        ust_satir.addWidget(self.rota_combo, 1)
        ust_satir.addWidget(rota_sil_btn)
        duzen.addLayout(ust_satir)

        form_satir = QHBoxLayout()
        form_satir.addWidget(QLabel("Rota Başlığı:"))
        self.baslik_input = QLineEdit()
        self.baslik_input.setPlaceholderText("Örn. Hafta sonu gezisi")
        form_satir.addWidget(self.baslik_input, 2)
        form_satir.addWidget(QLabel("Gün Sayısı:"))
        self.gun_spin = QSpinBox()
        self.gun_spin.setRange(1, 30)
        form_satir.addWidget(self.gun_spin)
        yeni_btn = QPushButton("Yeni Rota")
        yeni_btn.clicked.connect(self._yeni_rota)
        form_satir.addWidget(yeni_btn)
        duzen.addLayout(form_satir)

        self.tablo = QTableWidget(0, 3)
        self.tablo.setHorizontalHeaderLabels(["Sıra", "Durak", "İlçe"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setSelectionBehavior(QTableWidget.SelectRows)
        self.tablo.setEditTriggers(QTableWidget.NoEditTriggers)
        duzen.addWidget(self.tablo)

        btn_satir = QHBoxLayout()
        durak_ekle_btn = QPushButton("Durak Ekle")
        durak_ekle_btn.clicked.connect(self._durak_ekle)
        yukari_btn = QPushButton("Yukarı Taşı")
        yukari_btn.clicked.connect(self._yukari_tasi)
        asagi_btn = QPushButton("Aşağı Taşı")
        asagi_btn.clicked.connect(self._asagi_tasi)
        cikar_btn = QPushButton("Durağı Çıkar")
        cikar_btn.clicked.connect(self._duragi_cikar)
        btn_satir.addWidget(durak_ekle_btn)
        btn_satir.addWidget(yukari_btn)
        btn_satir.addWidget(asagi_btn)
        btn_satir.addWidget(cikar_btn)
        duzen.addLayout(btn_satir)

        not_satir = QHBoxLayout()
        not_satir.addWidget(QLabel("Notlar:"))
        self.notlar_input = QLineEdit()
        not_satir.addWidget(self.notlar_input)
        duzen.addLayout(not_satir)

        kaydet_btn = QPushButton("Rotayı Kaydet")
        kaydet_btn.clicked.connect(self._rotayi_kaydet)
        duzen.addWidget(kaydet_btn)

    def yenile(self):
        self.rotalar = self.db.rotalari_getir(self.kullanici.id)
        self.rota_combo.blockSignals(True)
        self.rota_combo.clear()
        for r in self.rotalar:
            self.rota_combo.addItem(f"{r.baslik} ({r.gun_sayisi} gün)", r.id)
        self.rota_combo.blockSignals(False)
        if self.rotalar:
            self.rota_combo.setCurrentIndex(0)
            self._rota_secildi()
        else:
            self.baslik_input.clear()
            self.gun_spin.setValue(1)
            self.notlar_input.clear()
            self.aktif_duraklar = []
            self._tabloyu_ciz()

    def _aktif_rota(self):
        idx = self.rota_combo.currentIndex()
        if 0 <= idx < len(self.rotalar):
            return self.rotalar[idx]
        return None

    def _rota_secildi(self):
        rota = self._aktif_rota()
        if not rota:
            return
        self.baslik_input.setText(rota.baslik)
        self.gun_spin.setValue(rota.gun_sayisi)
        self.notlar_input.setText(rota.notlar or "")
        self.aktif_duraklar = self.db.rota_duraklarini_getir(rota.id)
        self._tabloyu_ciz()

    def _tabloyu_ciz(self):
        self.tablo.setRowCount(len(self.aktif_duraklar))
        for i, d in enumerate(self.aktif_duraklar):
            self.tablo.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.tablo.setItem(i, 1, QTableWidgetItem(d["ad"]))
            self.tablo.setItem(i, 2, QTableWidgetItem(d["ilce"]))

    def _yeni_rota(self):
        baslik = self.baslik_input.text().strip() or "Yeni Gezi Rotası"
        self.db.rota_olustur(self.kullanici.id, baslik, self.gun_spin.value(), self.notlar_input.text())
        self.yenile()
        QMessageBox.information(self, "Başarılı", "Yeni rota oluşturuldu.")

    def _rota_sil(self):
        rota = self._aktif_rota()
        if not rota:
            return
        if QMessageBox.question(self, "Onay", f"'{rota.baslik}' rotasını silmek istiyor musunuz?") == QMessageBox.Yes:
            self.db.rota_sil(rota.id)
            self.yenile()

    def _durak_ekle(self):
        rota = self._aktif_rota()
        if not rota:
            QMessageBox.information(self, "Rota Yok", "Önce 'Yeni Rota' butonuna tıklayın.")
            return
        mekanlar = self.db.mekanlari_getir()
        secenekler = [f"{m.id} - {m.ad} ({m.ilce})" for m in mekanlar]
        secim, ok = QInputDialog.getItem(self, "Durak Ekle", "Eklenecek mekân:", secenekler, 0, False)
        if ok and secim:
            mekan_id = int(secim.split(" - ")[0])
            if any(d["id"] == mekan_id for d in self.aktif_duraklar):
                QMessageBox.information(self, "Bilgi", "Bu durak zaten rotada.")
                return
            secilen = next(m for m in mekanlar if m.id == mekan_id)
            self.aktif_duraklar.append({"id": secilen.id, "ad": secilen.ad, "ilce": secilen.ilce})
            self._tabloyu_ciz()

    def _yukari_tasi(self):
        satir = self.tablo.currentRow()
        if satir > 0:
            self.aktif_duraklar[satir - 1], self.aktif_duraklar[satir] = self.aktif_duraklar[satir], self.aktif_duraklar[satir - 1]
            self._tabloyu_ciz()
            self.tablo.selectRow(satir - 1)

    def _asagi_tasi(self):
        satir = self.tablo.currentRow()
        if 0 <= satir < len(self.aktif_duraklar) - 1:
            self.aktif_duraklar[satir + 1], self.aktif_duraklar[satir] = self.aktif_duraklar[satir], self.aktif_duraklar[satir + 1]
            self._tabloyu_ciz()
            self.tablo.selectRow(satir + 1)

    def _duragi_cikar(self):
        satir = self.tablo.currentRow()
        if 0 <= satir < len(self.aktif_duraklar):
            self.aktif_duraklar.pop(satir)
            self._tabloyu_ciz()

    def _rotayi_kaydet(self):
        rota = self._aktif_rota()
        if not rota:
            QMessageBox.information(self, "Rota Yok", "Önce bir rota oluşturun.")
            return
        baslik = self.baslik_input.text().strip()
        if not baslik:
            QMessageBox.warning(self, "Eksik Alan", "Rota başlığı boş olamaz.")
            return
        self.db.rota_guncelle(rota.id, baslik, self.gun_spin.value(), self.notlar_input.text())
        self.db.rota_duraklari_kaydet(rota.id, [d["id"] for d in self.aktif_duraklar])
        self.yenile()
        QMessageBox.information(self, "Kaydedildi", "Rota ve durak sırası güncellendi.")
