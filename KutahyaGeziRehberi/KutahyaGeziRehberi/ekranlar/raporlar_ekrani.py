import csv
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QHeaderView, QPushButton, QFileDialog, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt


class RaporlarEkrani(QWidget):
    def __init__(self, db, kullanici):
        super().__init__()
        self.db = db
        self.kullanici = kullanici
        self.son_istatistik = {}
        self._arayuz_kur()
        self.yenile()

    def _arayuz_kur(self):
        duzen = QVBoxLayout(self)
        baslik = QLabel("Gezi İstatistikleri ve Raporlar")
        baslik.setObjectName("BaslikLabel")
        baslik.setAlignment(Qt.AlignCenter)
        duzen.addWidget(baslik)

        ozet_satir = QHBoxLayout()
        self.oran_kart = self._kart_olustur("Genel Ziyaret Oranı", "%0")
        self.ziyaret_kart = self._kart_olustur("Ziyaret Edilen Mekân", "0 / 0")
        ozet_satir.addWidget(self.oran_kart[0])
        ozet_satir.addWidget(self.ziyaret_kart[0])
        duzen.addLayout(ozet_satir)

        self.tablo = QTableWidget(0, 4)
        self.tablo.setHorizontalHeaderLabels(["Kategori", "Toplam Mekân", "Ziyaret Edilen", "Ziyaret Oranı (%)"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setEditTriggers(QTableWidget.NoEditTriggers)
        duzen.addWidget(self.tablo)

        export_btn = QPushButton("Raporu CSV Olarak Dışa Aktar")
        export_btn.clicked.connect(self._csv_aktar)
        duzen.addWidget(export_btn)

    def _kart_olustur(self, baslik, deger):
        kart = QFrame()
        kart.setObjectName("OzetKart")
        l = QVBoxLayout(kart)
        l.addWidget(QLabel(baslik))
        d = QLabel(deger)
        d.setStyleSheet("font-size: 20px; font-weight: bold; color: #0E7C7B;")
        l.addWidget(d)
        return kart, d

    def yenile(self):
        ist = self.db.istatistikleri_getir(self.kullanici.id)
        self.son_istatistik = ist
        toplam = ist["toplam_mekan"]
        ziyaret = ist["ziyaret_edilen"]
        oran = (ziyaret / toplam * 100) if toplam > 0 else 0

        self.oran_kart[1].setText(f"%{oran:.1f}")
        self.ziyaret_kart[1].setText(f"{ziyaret} / {toplam}")

        dagilim = ist["kategori_dagilimi"]
        self.tablo.setRowCount(len(dagilim))
        for i, k in enumerate(dagilim):
            k_oran = (k["ziyaret"] / k["toplam"] * 100) if k["toplam"] > 0 else 0
            self.tablo.setItem(i, 0, QTableWidgetItem(k["kategori"]))
            self.tablo.setItem(i, 1, QTableWidgetItem(str(k["toplam"])))
            self.tablo.setItem(i, 2, QTableWidgetItem(str(k["ziyaret"])))
            self.tablo.setItem(i, 3, QTableWidgetItem(f"%{k_oran:.1f}"))

    def _csv_aktar(self):
        yol, _ = QFileDialog.getSaveFileName(self, "Raporu Kaydet", "kutahya_gezi_raporu.csv", "CSV Dosyası (*.csv)")
        if not yol:
            return
        with open(yol, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["Kategori", "Toplam Mekan", "Ziyaret Edilen", "Ziyaret Orani (%)"])
            for k in self.son_istatistik.get("kategori_dagilimi", []):
                k_oran = (k["ziyaret"] / k["toplam"] * 100) if k["toplam"] > 0 else 0
                writer.writerow([k["kategori"], k["toplam"], k["ziyaret"], f"{k_oran:.1f}"])
        QMessageBox.information(self, "Ba�ar�l�", f"Rapor ba�ar�yla kaydedildi: {yol}")

