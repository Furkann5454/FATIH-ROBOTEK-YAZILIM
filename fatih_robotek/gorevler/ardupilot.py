import time
from fatih_robotek.ayarlar import (
    HEDEF_MESAFE,
    HEDEF_YUKSEKLIK,
    INIS_SONRASI_BEKLEME,
    KOMUT_BEKLEME_SURESI,
)
from fatih_robotek.operator import sureli_tus_kontrolu
from fatih_robotek.seyir import (
    Profil,
    arm_ve_takeoff,
    hedef_ustunde_stabil_ol,
    hedefe_git,
)
from fatih_robotek.inis.ardupilot import land_ol
from fatih_robotek.hazirlik import gorevi_hazirla


def konuma_git_ve_land(vehicle, nokta, home_noktasi):
    print("\n================================")
    print(f"{nokta['isim']} denemesi basliyor.")
    print("================================\n")

    if not arm_ve_takeoff(vehicle, HEDEF_YUKSEKLIK, home_noktasi, profil=Profil.ARDUPILOT):
        print(f"{nokta['isim']} icin kalkis basarisiz.")
        return False

    if not hedefe_git(
        vehicle,
        nokta["lat"],
        nokta["lon"],
        HEDEF_YUKSEKLIK,
        HEDEF_MESAFE,
        home_noktasi=home_noktasi,
        profil=Profil.ARDUPILOT,
    ):
        print(f"{nokta['isim']} konumuna gidilemedi.")
        return False

    if not hedef_ustunde_stabil_ol(
        vehicle,
        nokta["lat"],
        nokta["lon"],
        HEDEF_YUKSEKLIK,
        home_noktasi=home_noktasi,
        profil=Profil.ARDUPILOT,
    ):
        print(f"{nokta['isim']} ustunde stabil olunamadi.")
        return False

    if not land_ol(vehicle, bekleme_suresi=INIS_SONRASI_BEKLEME):
        print(f"{nokta['isim']} LAND basarisiz.")
        return False

    print(f"{nokta['isim']} LAND tamamlandi.")
    return True


def gorevi_yurut(vehicle, hedefler):
    print("Gorevler fonksiyonu basladi.")

    genel_baslangic_zamani = time.time()

    home = gorevi_hazirla(vehicle)
    if home is None:
        return

    basarili_hedef_sayisi = 0

    for hedef in hedefler:
        durum = "HEDEF"  # HEDEF -> HOME -> siradaki hedef

        while True:
            if durum == "HEDEF":
                sonuc = konuma_git_ve_land(vehicle, hedef, home)

                if not sonuc:
                    print("Hedef denemesi basarisiz oldu. Gorev durduruluyor.")
                    return

                tus = sureli_tus_kontrolu(["r", "h"], KOMUT_BEKLEME_SURESI)

                if tus == "r":
                    print(f"Operator komutu: {hedef['isim']} yanlis/eksik. Ayni hedef tekrar deneniyor.")
                    durum = "HEDEF"
                    continue

                if tus == "h":
                    print("Operator komutu: HOME'a gidiliyor.")
                    durum = "HOME"
                    continue

                print("Komut yok: normal akis geregi HOME'a gidiliyor.")
                durum = "HOME"
                continue

            if durum == "HOME":
                sonuc = konuma_git_ve_land(vehicle, home, home)

                if not sonuc:
                    print("HOME denemesi basarisiz oldu. Gorev durduruluyor.")
                    return

                tus = sureli_tus_kontrolu(["r", "h"], KOMUT_BEKLEME_SURESI)

                if tus == "h":
                    print("Operator komutu: HOME yanlis/eksik. HOME tekrar deneniyor.")
                    durum = "HOME"
                    continue

                if tus == "r":
                    print(f"Operator komutu: {hedef['isim']} tekrar deneniyor.")
                    durum = "HEDEF"
                    continue

                print("Komut yok: normal akis geregi siradaki hedefe geciliyor.")
                basarili_hedef_sayisi += 1
                print(f"Tamamlanan hedef sayisi: {basarili_hedef_sayisi}")
                break

    genel_bitis_zamani = time.time()
    toplam_gorev_suresi = genel_bitis_zamani - genel_baslangic_zamani

    print("\n================================")
    print("TUM GOREV AKISI BITTI")
    print(f"Toplam tamamlanan hedef: {basarili_hedef_sayisi}")
    print(f"Genel gorev suresi: {toplam_gorev_suresi:.2f} saniye")
    print("================================\n")
