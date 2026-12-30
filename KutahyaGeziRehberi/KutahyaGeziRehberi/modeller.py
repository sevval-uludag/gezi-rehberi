class Kullanici:
    def __init__(self, kullanici_id, ad_soyad, kullanici_adi, eposta, rol="uye"):
        self.id = kullanici_id
        self.ad_soyad = ad_soyad
        self.kullanici_adi = kullanici_adi
        self.eposta = eposta
        self.rol = rol

    def admin_mi(self):
        return self.rol == "admin"


class Mekan:
    def __init__(self, mekan_id, ad, ilce, kategori, aciklama, adres, giris_ucreti):
        self.id = mekan_id
        self.ad = ad
        self.ilce = ilce
        self.kategori = kategori
        self.aciklama = aciklama
        self.adres = adres
        self.giris_ucreti = float(giris_ucreti)


class Rota:
    def __init__(self, rota_id, kullanici_id, baslik, gun_sayisi, notlar="", duraklar=None):
        self.id = rota_id
        self.kullanici_id = kullanici_id
        self.baslik = baslik
        self.gun_sayisi = int(gun_sayisi)
        self.notlar = notlar
        self.duraklar = duraklar if duraklar is not None else []


class ZiyaretNotu:
    def __init__(self, not_id, kullanici_id, mekan_id, puan, yorum, tarih, mekan_adi=""):
        self.id = not_id
        self.kullanici_id = kullanici_id
        self.mekan_id = mekan_id
        self.puan = int(puan)
        self.yorum = yorum
        self.tarih = tarih
        self.mekan_adi = mekan_adi
