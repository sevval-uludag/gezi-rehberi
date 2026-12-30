def ornek_verileri_yukle(db):
    db.kullanici_kayit("Sistem Yöneticisi", "admin", "admin@kutahyagezi.local", "admin123", rol="admin")
    db.kullanici_kayit("Şevval Uludağ", "sevval", "sevval@dpu.edu.tr", "1234", rol="uye")

    if db.mekan_sayisi() > 0:
        return

    baslangic_mekanlari = [
        ("Aizanoi Antik Kenti", "Çavdarhisar", "Tarihi",
         "Zeus Tapınağı, tiyatrosu ve dünyanın ilk borsa yapısı ile ünlü antik kent.",
         "Çavdarhisar, Kütahya", 100.0),
        ("Kütahya Kalesi", "Merkez", "Tarihi",
         "Bizans, Selçuklu ve Osmanlı dönemlerinden izler taşıyan ve şehri tepeden gören kale.",
         "Maruf Mah., Merkez", 0.0),
        ("Çinili Camii", "Merkez", "Kültürel",
         "Ressam Ahmet Yakupoğlu tarafından yaptırılan, dışı turkuaz çinilerle kaplı cami.",
         "Maltepe Mah., Merkez", 0.0),
        ("Dumlupınar Şehitliği", "Dumlupınar", "Tarihi",
         "Büyük Taarruz ve Başkomutanlık Meydan Muharebesi anısına yapılan şehitlik ve anıt.",
         "Dumlupınar, Kütahya", 0.0),
        ("Kütahya Arkeoloji Müzesi", "Merkez", "Kültürel",
         "Aizanoi ve çevresinden çıkarılan eserlerin sergilendiği müze.",
         "Ulu Cami Yanı, Merkez", 70.0),
        ("Kütahya Çini Müzesi", "Merkez", "Kültürel",
         "Germiyanoğlu dönemine ait külliyede yer alan çini sanatları müzesi.",
         "Paşam Sultan Mah., Merkez", 50.0),
        ("Frig Vadisi", "Merkez", "Doğal",
         "Kaya anıtları, peri bacaları ve yürüyüş parkurlarıyla dikkat çeken doğal alan.",
         "Sabuncupınar / Ovacık", 0.0),
        ("Gölcük Yaylası", "Simav", "Doğal",
         "Çam ormanlarıyla çevrili krater gölü ve mesire alanı.",
         "Simav, Kütahya", 0.0),
        ("Murat Dağı Termal", "Gediz", "Doğal",
         "Termal suları, doğası ve kış sporları imkanıyla bilinen dağ bölgesi.",
         "Gediz, Kütahya", 60.0),
        ("Kütahya Tarihi Konakları", "Merkez", "Gastronomi",
         "Yöresel cimcik, sıkıcık çorbası ve güveç tadabileceğiniz tarihi konaklar.",
         "Germiyan Sokağı, Merkez", 0.0),
    ]
    for mekan in baslangic_mekanlari:
        db.mekan_ekle(*mekan)
