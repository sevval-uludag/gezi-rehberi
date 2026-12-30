from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFrame,
    QLabel, QPushButton, QStackedWidget, QLineEdit, QButtonGroup
)
from PyQt5.QtCore import pyqtSignal

from ekranlar.mekan_kesfi_ekrani import MekanKesfiEkrani
from ekranlar.rota_ekrani import RotaEkrani
from ekranlar.favoriler_butce_ekrani import FavorilerButceEkrani
from ekranlar.ziyaret_notlari_ekrani import ZiyaretNotlariEkrani
from ekranlar.profil_ekrani import ProfilEkrani
from ekranlar.raporlar_ekrani import RaporlarEkrani


class AnaPencere(QMainWindow):
    cikis_yapildi = pyqtSignal()

    def __init__(self, db, kullanici):
        super().__init__()
        self.db = db
        self.kullanici = kullanici
        self.setWindowTitle(f"Üye Girişli Kütahya Gezi Rehberi — {kullanici.ad_soyad}")
        self.resize(1100, 680)
        self._arayuz_kur()

    def _arayuz_kur(self):
        merkez = QWidget()
        self.setCentralWidget(merkez)
        ana_duzen = QHBoxLayout(merkez)
        ana_duzen.setContentsMargins(0, 0, 0, 0)
        ana_duzen.setSpacing(0)

        yan_menu = QFrame()
        yan_menu.setObjectName("YanMenu")
        menu_duzen = QVBoxLayout(yan_menu)
        menu_duzen.setContentsMargins(12, 20, 12, 20)
        menu_duzen.setSpacing(6)

        logo = QLabel("Kütahya\nGezi Rehberi")
        logo.setStyleSheet("font-size: 18px; font-weight: bold; color: #FFFFFF; padding-bottom: 8px;")
        menu_duzen.addWidget(logo)

        rol_yazi = "Admin" if self.kullanici.admin_mi() else "Üye"
        kullanici_lbl = QLabel(f"{self.kullanici.ad_soyad}\n({rol_yazi})")
        kullanici_lbl.setStyleSheet("color: #99F6E4; font-size: 12px; padding-bottom: 12px;")
        menu_duzen.addWidget(kullanici_lbl)

        self.menu_grup = QButtonGroup(self)
        self.menu_grup.setExclusive(True)
        menuler = [
            ("Ana Sayfa", 0),
            ("Mekân Keşfi", 1),
            ("Gezi Rotaları", 2),
            ("Favoriler ve Bütçe", 3),
            ("Ziyaret Notları", 4),
            ("Profil", 5),
            ("Raporlar", 6),
        ]
        for metin, idx in menuler:
            btn = QPushButton(metin)
            btn.setObjectName("MenuBtn")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, i=idx: self._ekran_degistir(i))
            self.menu_grup.addButton(btn, idx)
            menu_duzen.addWidget(btn)
        self.menu_grup.button(0).setChecked(True)

        menu_duzen.addStretch()
        cikis_btn = QPushButton("Çıkış Yap")
        cikis_btn.setObjectName("MenuBtn")
        cikis_btn.clicked.connect(self._cikis_yap)
        menu_duzen.addWidget(cikis_btn)
        ana_duzen.addWidget(yan_menu)

        self.yigin = QStackedWidget()
        self.ozet_ekrani = self._ozet_sayfasi_olustur()
        self.mekan_ekrani = MekanKesfiEkrani(
            self.db,
            self.kullanici,
            not_ekle_callback=self._nota_yonlendir,
            veri_degisti_callback=self._ozet_guncelle,
        )
        self.rota_ekrani = RotaEkrani(self.db, self.kullanici)
        self.favori_ekrani = FavorilerButceEkrani(self.db, self.kullanici)
        self.not_ekrani = ZiyaretNotlariEkrani(self.db, self.kullanici)
        self.profil_ekrani = ProfilEkrani(self.db, self.kullanici)
        self.rapor_ekrani = RaporlarEkrani(self.db, self.kullanici)

        for w in [
            self.ozet_ekrani,
            self.mekan_ekrani,
            self.rota_ekrani,
            self.favori_ekrani,
            self.not_ekrani,
            self.profil_ekrani,
            self.rapor_ekrani,
        ]:
            self.yigin.addWidget(w)

        ana_duzen.addWidget(self.yigin)
        self._ozet_guncelle()

    def _ozet_sayfasi_olustur(self):
        sayfa = QWidget()
        duzen = QVBoxLayout(sayfa)
        duzen.setContentsMargins(24, 24, 24, 24)
        duzen.setSpacing(16)

        baslik = QLabel(f"Hoş geldin, {self.kullanici.ad_soyad}!")
        baslik.setObjectName("BaslikLabel")
        duzen.addWidget(baslik)

        arama_satir = QHBoxLayout()
        self.hizli_arama = QLineEdit()
        self.hizli_arama.setPlaceholderText("Kütahya'da mekân ara (örn. Aizanoi, Çinili Camii)...")
        self.hizli_arama.returnPressed.connect(self._hizli_ara)
        ara_btn = QPushButton("Mekânlarda Ara")
        ara_btn.clicked.connect(self._hizli_ara)
        arama_satir.addWidget(self.hizli_arama)
        arama_satir.addWidget(ara_btn)
        duzen.addLayout(arama_satir)

        kart_satir = QHBoxLayout()
        self.k_toplam = self._kart("Toplam Mekân", "0")
        self.k_ziyaret = self._kart("Ziyaret Edilen", "0")
        self.k_favori = self._kart("Favorilerim", "0")
        self.k_rota = self._kart("Rotalarım", "0")
        for k in [self.k_toplam, self.k_ziyaret, self.k_favori, self.k_rota]:
            kart_satir.addWidget(k[0])
        duzen.addLayout(kart_satir)

        duzen.addStretch()
        return sayfa

    def _kart(self, baslik, deger):
        f = QFrame()
        f.setObjectName("OzetKart")
        l = QVBoxLayout(f)
        l.addWidget(QLabel(baslik))
        d = QLabel(deger)
        d.setStyleSheet("font-size: 24px; font-weight: bold; color: #0E7C7B;")
        l.addWidget(d)
        return f, d

    def _ozet_guncelle(self):
        ist = self.db.istatistikleri_getir(self.kullanici.id)
        self.k_toplam[1].setText(str(ist["toplam_mekan"]))
        self.k_ziyaret[1].setText(str(ist["ziyaret_edilen"]))
        self.k_favori[1].setText(str(ist["favori_sayisi"]))
        self.k_rota[1].setText(str(ist["rota_sayisi"]))

    def _hizli_ara(self):
        metin = self.hizli_arama.text().strip()
        self._ekran_degistir(1)
        self.menu_grup.button(1).setChecked(True)
        self.mekan_ekrani.yenile(arama_metni=metin)

    def _nota_yonlendir(self, mekan_id):
        self._ekran_degistir(4)
        self.menu_grup.button(4).setChecked(True)
        self.not_ekrani.yenile(secilecek_mekan_id=mekan_id)

    def _ekran_degistir(self, index):
        self.yigin.setCurrentIndex(index)
        if index == 0:
            self._ozet_guncelle()
        elif index == 1:
            self.mekan_ekrani.yenile()
        elif index == 2:
            self.rota_ekrani.yenile()
        elif index == 3:
            self.favori_ekrani.yenile()
        elif index == 4:
            self.not_ekrani.yenile()
        elif index == 6:
            self.rapor_ekrani.yenile()

    def _cikis_yap(self):
        self.cikis_yapildi.emit()
        self.close()
