import sqlite3
import hashlib
from modeller import Kullanici, Mekan, Rota, ZiyaretNotu


class VeritabaniYoneticisi:
    def __init__(self, db_yolu="kutahya_gezi.db"):
        self.db_yolu = db_yolu
        self.baglan_ve_tablolari_olustur()

    def _baglanti(self):
        conn = sqlite3.connect(self.db_yolu)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @staticmethod
    def sifre_hashle(sifre):
        return hashlib.sha256(sifre.encode("utf-8")).hexdigest()

    def baglan_ve_tablolari_olustur(self):
        with self._baglanti() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS kullanicilar (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ad_soyad TEXT NOT NULL,
                    kullanici_adi TEXT UNIQUE NOT NULL,
                    eposta TEXT NOT NULL,
                    sifre_hash TEXT NOT NULL,
                    rol TEXT NOT NULL DEFAULT 'uye'
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS mekanlar (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ad TEXT NOT NULL,
                    ilce TEXT NOT NULL,
                    kategori TEXT NOT NULL,
                    aciklama TEXT,
                    adres TEXT,
                    giris_ucreti REAL NOT NULL DEFAULT 0
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS rotalar (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kullanici_id INTEGER NOT NULL,
                    baslik TEXT NOT NULL,
                    gun_sayisi INTEGER NOT NULL DEFAULT 1,
                    notlar TEXT,
                    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS rota_mekanlari (
                    rota_id INTEGER NOT NULL,
                    mekan_id INTEGER NOT NULL,
                    sira_no INTEGER NOT NULL,
                    PRIMARY KEY (rota_id, mekan_id),
                    FOREIGN KEY (rota_id) REFERENCES rotalar(id) ON DELETE CASCADE,
                    FOREIGN KEY (mekan_id) REFERENCES mekanlar(id) ON DELETE CASCADE
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS ziyaret_notlari (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kullanici_id INTEGER NOT NULL,
                    mekan_id INTEGER NOT NULL,
                    puan INTEGER NOT NULL,
                    yorum TEXT,
                    tarih TEXT NOT NULL,
                    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
                    FOREIGN KEY (mekan_id) REFERENCES mekanlar(id) ON DELETE CASCADE
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS favoriler (
                    kullanici_id INTEGER NOT NULL,
                    mekan_id INTEGER NOT NULL,
                    PRIMARY KEY (kullanici_id, mekan_id),
                    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
                    FOREIGN KEY (mekan_id) REFERENCES mekanlar(id) ON DELETE CASCADE
                )
            """)
            conn.commit()

    def kullanici_kayit(self, ad_soyad, kullanici_adi, eposta, sifre, rol="uye"):
        sifre_hash = self.sifre_hashle(sifre)
        try:
            with self._baglanti() as conn:
                conn.execute(
                    "INSERT INTO kullanicilar (ad_soyad, kullanici_adi, eposta, sifre_hash, rol) VALUES (?, ?, ?, ?, ?)",
                    (ad_soyad.strip(), kullanici_adi.strip(), eposta.strip(), sifre_hash, rol),
                )
                conn.commit()
            return True, "Kayıt başarılı."
        except sqlite3.IntegrityError:
            return False, "Bu kullanıcı adı zaten kayıtlı."

    def kullanici_giris(self, kullanici_adi, sifre):
        sifre_hash = self.sifre_hashle(sifre)
        with self._baglanti() as conn:
            row = conn.execute(
                "SELECT id, ad_soyad, kullanici_adi, eposta, rol FROM kullanicilar WHERE kullanici_adi = ? AND sifre_hash = ?",
                (kullanici_adi.strip(), sifre_hash),
            ).fetchone()
            if row:
                return Kullanici(row["id"], row["ad_soyad"], row["kullanici_adi"], row["eposta"], row["rol"])
            return None

    def kullanici_bilgi_guncelle(self, kullanici_id, ad_soyad, eposta):
        with self._baglanti() as conn:
            conn.execute(
                "UPDATE kullanicilar SET ad_soyad = ?, eposta = ? WHERE id = ?",
                (ad_soyad.strip(), eposta.strip(), kullanici_id),
            )
            conn.commit()

    def sifre_degistir(self, kullanici_id, eski_sifre, yeni_sifre):
        eski_hash = self.sifre_hashle(eski_sifre)
        yeni_hash = self.sifre_hashle(yeni_sifre)
        with self._baglanti() as conn:
            row = conn.execute(
                "SELECT id FROM kullanicilar WHERE id = ? AND sifre_hash = ?",
                (kullanici_id, eski_hash),
            ).fetchone()
            if not row:
                return False, "Mevcut şifreniz hatalı."
            conn.execute(
                "UPDATE kullanicilar SET sifre_hash = ? WHERE id = ?",
                (yeni_hash, kullanici_id),
            )
            conn.commit()
            return True, "Şifre başarıyla güncellendi."

    def mekan_sayisi(self):
        with self._baglanti() as conn:
            return conn.execute("SELECT COUNT(*) FROM mekanlar").fetchone()[0]

    def mekan_ekle(self, ad, ilce, kategori, aciklama, adres, giris_ucreti):
        with self._baglanti() as conn:
            conn.execute(
                "INSERT INTO mekanlar (ad, ilce, kategori, aciklama, adres, giris_ucreti) VALUES (?, ?, ?, ?, ?, ?)",
                (ad.strip(), ilce.strip(), kategori.strip(), aciklama.strip(), adres.strip(), float(giris_ucreti)),
            )
            conn.commit()

    def mekan_guncelle(self, mekan_id, ad, ilce, kategori, aciklama, adres, giris_ucreti):
        with self._baglanti() as conn:
            conn.execute(
                """UPDATE mekanlar
                   SET ad = ?, ilce = ?, kategori = ?, aciklama = ?, adres = ?, giris_ucreti = ?
                   WHERE id = ?""",
                (ad.strip(), ilce.strip(), kategori.strip(), aciklama.strip(), adres.strip(), float(giris_ucreti), mekan_id),
            )
            conn.commit()

    def mekan_sil(self, mekan_id):
        with self._baglanti() as conn:
            conn.execute("DELETE FROM mekanlar WHERE id = ?", (mekan_id,))
            conn.commit()

    def mekanlari_getir(self, arama="", ilce="Tümü", kategori="Tümü", ucret_durumu="Tümü"):
        sorgu = "SELECT * FROM mekanlar WHERE 1=1"
        parametreler = []
        if arama.strip():
            sorgu += " AND ad LIKE ?"
            parametreler.append(f"%{arama.strip()}%")
        if ilce != "Tümü":
            sorgu += " AND ilce = ?"
            parametreler.append(ilce)
        if kategori != "Tümü":
            sorgu += " AND kategori = ?"
            parametreler.append(kategori)
        if ucret_durumu == "Ücretli":
            sorgu += " AND giris_ucreti > 0"
        elif ucret_durumu == "Ücretsiz":
            sorgu += " AND giris_ucreti = 0"
        sorgu += " ORDER BY ad ASC"

        with self._baglanti() as conn:
            rows = conn.execute(sorgu, parametreler).fetchall()
            return [
                Mekan(r["id"], r["ad"], r["ilce"], r["kategori"], r["aciklama"], r["adres"], r["giris_ucreti"])
                for r in rows
            ]

    def ilceleri_getir(self):
        with self._baglanti() as conn:
            return [r[0] for r in conn.execute("SELECT DISTINCT ilce FROM mekanlar ORDER BY ilce").fetchall()]

    def kategorileri_getir(self):
        with self._baglanti() as conn:
            return [r[0] for r in conn.execute("SELECT DISTINCT kategori FROM mekanlar ORDER BY kategori").fetchall()]

    def favori_ekle(self, kullanici_id, mekan_id):
        try:
            with self._baglanti() as conn:
                conn.execute(
                    "INSERT INTO favoriler (kullanici_id, mekan_id) VALUES (?, ?)",
                    (kullanici_id, mekan_id),
                )
                conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def favori_cikar(self, kullanici_id, mekan_id):
        with self._baglanti() as conn:
            conn.execute(
                "DELETE FROM favoriler WHERE kullanici_id = ? AND mekan_id = ?",
                (kullanici_id, mekan_id),
            )
            conn.commit()

    def favorileri_getir(self, kullanici_id):
        with self._baglanti() as conn:
            rows = conn.execute(
                """SELECT m.* FROM mekanlar m
                   INNER JOIN favoriler f ON f.mekan_id = m.id
                   WHERE f.kullanici_id = ?
                   ORDER BY m.ad ASC""",
                (kullanici_id,),
            ).fetchall()
            return [
                Mekan(r["id"], r["ad"], r["ilce"], r["kategori"], r["aciklama"], r["adres"], r["giris_ucreti"])
                for r in rows
            ]

    def rota_olustur(self, kullanici_id, baslik, gun_sayisi, notlar=""):
        with self._baglanti() as conn:
            cur = conn.execute(
                "INSERT INTO rotalar (kullanici_id, baslik, gun_sayisi, notlar) VALUES (?, ?, ?, ?)",
                (kullanici_id, baslik.strip(), int(gun_sayisi), notlar.strip()),
            )
            conn.commit()
            return cur.lastrowid

    def rota_guncelle(self, rota_id, baslik, gun_sayisi, notlar):
        with self._baglanti() as conn:
            conn.execute(
                "UPDATE rotalar SET baslik = ?, gun_sayisi = ?, notlar = ? WHERE id = ?",
                (baslik.strip(), int(gun_sayisi), notlar.strip(), rota_id),
            )
            conn.commit()

    def rota_sil(self, rota_id):
        with self._baglanti() as conn:
            conn.execute("DELETE FROM rotalar WHERE id = ?", (rota_id,))
            conn.commit()

    def rotalari_getir(self, kullanici_id):
        with self._baglanti() as conn:
            rows = conn.execute(
                "SELECT * FROM rotalar WHERE kullanici_id = ? ORDER BY id DESC",
                (kullanici_id,),
            ).fetchall()
            return [Rota(r["id"], r["kullanici_id"], r["baslik"], r["gun_sayisi"], r["notlar"]) for r in rows]

    def rota_duraklarini_getir(self, rota_id):
        with self._baglanti() as conn:
            rows = conn.execute(
                """SELECT m.id, m.ad, m.ilce, m.kategori, m.giris_ucreti, rm.sira_no
                   FROM rota_mekanlari rm
                   INNER JOIN mekanlar m ON m.id = rm.mekan_id
                   WHERE rm.rota_id = ?
                   ORDER BY rm.sira_no ASC""",
                (rota_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def rota_durak_ekle(self, rota_id, mekan_id):
        with self._baglanti() as conn:
            mevcut = conn.execute(
                "SELECT 1 FROM rota_mekanlari WHERE rota_id = ? AND mekan_id = ?",
                (rota_id, mekan_id),
            ).fetchone()
            if mevcut:
                return False
            max_sira = conn.execute(
                "SELECT COALESCE(MAX(sira_no), 0) FROM rota_mekanlari WHERE rota_id = ?",
                (rota_id,),
            ).fetchone()[0]
            conn.execute(
                "INSERT INTO rota_mekanlari (rota_id, mekan_id, sira_no) VALUES (?, ?, ?)",
                (rota_id, mekan_id, max_sira + 1),
            )
            conn.commit()
            return True

    def rota_duraklari_kaydet(self, rota_id, mekan_id_listesi):
        with self._baglanti() as conn:
            conn.execute("DELETE FROM rota_mekanlari WHERE rota_id = ?", (rota_id,))
            for sira, mekan_id in enumerate(mekan_id_listesi, start=1):
                conn.execute(
                    "INSERT INTO rota_mekanlari (rota_id, mekan_id, sira_no) VALUES (?, ?, ?)",
                    (rota_id, mekan_id, sira),
                )
            conn.commit()

    def ziyaret_notu_ekle(self, kullanici_id, mekan_id, puan, yorum, tarih):
        with self._baglanti() as conn:
            conn.execute(
                "INSERT INTO ziyaret_notlari (kullanici_id, mekan_id, puan, yorum, tarih) VALUES (?, ?, ?, ?, ?)",
                (kullanici_id, mekan_id, int(puan), yorum.strip(), tarih),
            )
            conn.commit()

    def ziyaret_notu_guncelle(self, not_id, puan, yorum, tarih):
        with self._baglanti() as conn:
            conn.execute(
                "UPDATE ziyaret_notlari SET puan = ?, yorum = ?, tarih = ? WHERE id = ?",
                (int(puan), yorum.strip(), tarih, not_id),
            )
            conn.commit()

    def ziyaret_notu_sil(self, not_id):
        with self._baglanti() as conn:
            conn.execute("DELETE FROM ziyaret_notlari WHERE id = ?", (not_id,))
            conn.commit()

    def ziyaret_notlarini_getir(self, kullanici_id):
        with self._baglanti() as conn:
            rows = conn.execute(
                """SELECT z.*, m.ad AS mekan_adi
                   FROM ziyaret_notlari z
                   INNER JOIN mekanlar m ON m.id = z.mekan_id
                   WHERE z.kullanici_id = ?
                   ORDER BY z.tarih DESC, z.id DESC""",
                (kullanici_id,),
            ).fetchall()
            return [
                ZiyaretNotu(r["id"], r["kullanici_id"], r["mekan_id"], r["puan"], r["yorum"], r["tarih"], r["mekan_adi"])
                for r in rows
            ]

    def istatistikleri_getir(self, kullanici_id):
        with self._baglanti() as conn:
            toplam_mekan = conn.execute("SELECT COUNT(*) FROM mekanlar").fetchone()[0]
            ziyaret_edilen = conn.execute(
                "SELECT COUNT(DISTINCT mekan_id) FROM ziyaret_notlari WHERE kullanici_id = ?",
                (kullanici_id,),
            ).fetchone()[0]
            favori_sayisi = conn.execute(
                "SELECT COUNT(*) FROM favoriler WHERE kullanici_id = ?",
                (kullanici_id,),
            ).fetchone()[0]
            rota_sayisi = conn.execute(
                "SELECT COUNT(*) FROM rotalar WHERE kullanici_id = ?",
                (kullanici_id,),
            ).fetchone()[0]
            kategori_dagilimi = conn.execute(
                """SELECT m.kategori,
                          COUNT(DISTINCT m.id) AS toplam,
                          COUNT(DISTINCT z.mekan_id) AS ziyaret
                   FROM mekanlar m
                   LEFT JOIN ziyaret_notlari z ON z.mekan_id = m.id AND z.kullanici_id = ?
                   GROUP BY m.kategori
                   ORDER BY m.kategori ASC""",
                (kullanici_id,),
            ).fetchall()
            return {
                "toplam_mekan": toplam_mekan,
                "ziyaret_edilen": ziyaret_edilen,
                "favori_sayisi": favori_sayisi,
                "rota_sayisi": rota_sayisi,
                "kategori_dagilimi": [dict(r) for r in kategori_dagilimi],
            }
