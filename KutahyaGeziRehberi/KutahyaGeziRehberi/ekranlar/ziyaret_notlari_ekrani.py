from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSpinBox,
    QDateEdit, QTextEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QGroupBox, QFormLayout, QMessageBox
)
from PyQt5.QtCore import Qt, QDate


class ZiyaretNotlariEkrani(QWidget):
    def __init__(self, db, kullanici):
        super().__init__()
        self.db = db
        self.kullanici = kullanici
        self.notlar = []
        self.secili_not_id = None
        self._arayuz_kur()
        self.yenile()

    def _arayuz_kur(self):
        duzen = QVBoxLayout(self)
        baslik = QLabel("Ziyaret Notları ve Gezi Geçmişim")
        baslik.setObjectName("BaslikLabel")
        baslik.setAlignment(Qt.AlignCenter)
        duzen.addWidget(baslik)

        grup = QGroupBox("Not / Puan Ekle veya Düzenle")
        form = QFormLayout(grup)

        self.mekan_combo = QComboBox()
        self.puan_spin = QSpinBox()
        self.puan_spin.setRange(1, 5)
        self.puan_spin.setValue(5)
        self.tarih_edit = QDateEdit()
        self.tarih_edit.setCalendarPopup(True)
        self.tarih_edit.setDate(QDate.currentDate())
        self.yorum_edit = QTextEdit()
        self.yorum_edit.setFixedHeight(70)

        form.addRow("Mekân:", self.mekan_combo)
        form.addRow("Puan (1-5):", self.puan_spin)
        form.addRow("Ziyaret Tarihi:", self.tarih_edit)
        form.addRow("Yorum:", self.yorum_edit)

        btn_satir = QHBoxLayout()
        kaydet_btn = QPushButton("Notu Kaydet")
        kaydet_btn.clicked.connect(self._kaydet)
        temizle_btn = QPushButton("Formu Temizle")
        temizle_btn.clicked.connect(self._form_temizle)
        sil_btn = QPushButton("Seçili Notu Sil")
        sil_btn.setObjectName("TehlikeBtn")
        sil_btn.clicked.connect(self._sil)
        btn_satir.addWidget(kaydet_btn)
        btn_satir.addWidget(temizle_btn)
        btn_satir.addWidget(sil_btn)
        form.addRow(btn_satir)
        duzen.addWidget(grup)

        self.tablo = QTableWidget(0, 4)
        self.tablo.setHorizontalHeaderLabels(["Mekân", "Puan", "Tarih", "Yorum"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setSelectionBehavior(QTableWidget.SelectRows)
        self.tablo.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tablo.itemSelectionChanged.connect(self._satir_secildi)
        duzen.addWidget(self.tablo)

    def yenile(self, secilecek_mekan_id=None):
        mekanlar = self.db.mekanlari_getir()
        self.mekan_combo.clear()
        for m in mekanlar:
            self.mekan_combo.addItem(f"{m.ad} ({m.ilce})", m.id)
        if secilecek_mekan_id is not None:
            idx = self.mekan_combo.findData(secilecek_mekan_id)
            if idx >= 0:
                self.mekan_combo.setCurrentIndex(idx)

        self.notlar = self.db.ziyaret_notlarini_getir(self.kullanici.id)
        self.tablo.setRowCount(len(self.notlar))
        for i, n in enumerate(self.notlar):
            self.tablo.setItem(i, 0, QTableWidgetItem(n.mekan_adi))
            self.tablo.setItem(i, 1, QTableWidgetItem("★" * n.puan))
            self.tablo.setItem(i, 2, QTableWidgetItem(n.tarih))
            self.tablo.setItem(i, 3, QTableWidgetItem(n.yorum))

    def _satir_secildi(self):
        satir = self.tablo.currentRow()
        if 0 <= satir < len(self.notlar):
            n = self.notlar[satir]
            self.secili_not_id = n.id
            idx = self.mekan_combo.findData(n.mekan_id)
            if idx >= 0:
                self.mekan_combo.setCurrentIndex(idx)
            self.puan_spin.setValue(n.puan)
            self.tarih_edit.setDate(QDate.fromString(n.tarih, "yyyy-MM-dd"))
            self.yorum_edit.setPlainText(n.yorum)

    def _form_temizle(self):
        self.secili_not_id = None
        self.puan_spin.setValue(5)
        self.tarih_edit.setDate(QDate.currentDate())
        self.yorum_edit.clear()
        self.tablo.clearSelection()

    def _kaydet(self):
        mekan_id = self.mekan_combo.currentData()
        if mekan_id is None:
            return
        tarih = self.tarih_edit.date().toString("yyyy-MM-dd")
        yorum = self.yorum_edit.toPlainText().strip()
        if self.secili_not_id is None:
            self.db.ziyaret_notu_ekle(self.kullanici.id, mekan_id, self.puan_spin.value(), yorum, tarih)
            QMessageBox.information(self, "Kaydedildi", "Ziyaret notu eklendi.")
        else:
            self.db.ziyaret_notu_guncelle(self.secili_not_id, self.puan_spin.value(), yorum, tarih)
            QMessageBox.information(self, "Güncellendi", "Ziyaret notu güncellendi.")
        self._form_temizle()
        self.yenile()

    def _sil(self):
        if self.secili_not_id is None:
            QMessageBox.information(self, "Seçim Yok", "Silmek için tablodan bir not seçin.")
            return
        self.db.ziyaret_notu_sil(self.secili_not_id)
        self._form_temizle()
        self.yenile()
