import time
from fatih_robotek.ayarlar import HEDEF_MESAFE, HEDEF_YUKSEKLIK, INIS_SONRASI_BEKLEME
from fatih_robotek.guvenlik import gorev_iptal_guvenli_mod
from fatih_robotek.seyir import (
    Profil,
    arm_ve_takeoff,
    hedef_ustunde_stabil_ol,
    hedefe_git,
)
from fatih_robotek.inis.simplegoto import land_ol
from fatih_robotek.hazirlik import gorevi_hazirla


def tek_hedef_gorevi(vehicle, hedef, home_noktasi):
    baslangic_zamani = time.time()

    hedef_isim = hedef["isim"]
    hedef_lat = hedef["lat"]
    hedef_lon = hedef["lon"]

    home_lat = home_noktasi["lat"]
    home_lon = home_noktasi["lon"]

    print("\n================================")
    print(f"{hedef_isim} gorevi basliyor.")
    print("================================\n")

    if not arm_ve_takeoff(vehicle, HEDEF_YUKSEKLIK, home_noktasi, profil=Profil.SIMPLEGOTO):
        return gorev_iptal_guvenli_mod(vehicle, "Kalkis basarisiz")

    if not hedefe_git(
        vehicle,
        hedef_lat,
        hedef_lon,
        HEDEF_YUKSEKLIK,
        HEDEF_MESAFE,
        home_noktasi=home_noktasi,
        profil=Profil.SIMPLEGOTO,
    ):
        return gorev_iptal_guvenli_mod(vehicle, "Hedefe gidilemedi")

    if not hedef_ustunde_stabil_ol(
        vehicle,
        hedef_lat,
        hedef_lon,
        HEDEF_YUKSEKLIK,
        home_noktasi=home_noktasi,
        profil=Profil.SIMPLEGOTO,
    ):
        return gorev_iptal_guvenli_mod(vehicle, "Hedef ustunde stabil olunamadi")

    inis_sonuc = land_ol(
        vehicle,
        hedef_lat,
        hedef_lon,
        bekleme_suresi=INIS_SONRASI_BEKLEME
    )

    if not inis_sonuc:
        print("Hedefte inis basarisiz.")
        return False

    if not arm_ve_takeoff(vehicle, HEDEF_YUKSEKLIK, home_noktasi, profil=Profil.SIMPLEGOTO):
        return gorev_iptal_guvenli_mod(vehicle, "Hedeften tekrar kalkis basarisiz")

    if not hedefe_git(
        vehicle,
        home_lat,
        home_lon,
        HEDEF_YUKSEKLIK,
        HEDEF_MESAFE,
        home_noktasi=home_noktasi,
        profil=Profil.SIMPLEGOTO,
    ):
        return gorev_iptal_guvenli_mod(vehicle, "Home noktasina donulemedi")

    if not hedef_ustunde_stabil_ol(
        vehicle,
        home_lat,
        home_lon,
        HEDEF_YUKSEKLIK,
        home_noktasi=home_noktasi,
        profil=Profil.SIMPLEGOTO,
    ):
        return gorev_iptal_guvenli_mod(vehicle, "Home ustunde stabil olunamadi")

    inis_sonuc = land_ol(
        vehicle,
        home_lat,
        home_lon,
        bekleme_suresi=0
    )

    if not inis_sonuc:
        print("Home inisi basarisiz.")
        return False

    bitis_zamani = time.time()
    gorev_suresi = bitis_zamani - baslangic_zamani

    print(f"{hedef_isim} gorevi tamamlandi.")
    print(f"Gorev {gorev_suresi:.2f} saniye surdu.")

    return True


def gorevi_yurut(vehicle, hedefler):
    print("Gorevler fonksiyonu basladi.")

    genel_baslangic_zamani = time.time()

    home = gorevi_hazirla(vehicle)
    if home is None:
        return

    basarili_gorev_sayisi = 0

    for hedef in hedefler:
        sonuc = tek_hedef_gorevi(vehicle, hedef, home)

        if sonuc:
            basarili_gorev_sayisi += 1
            print(f"Basarili gorev sayisi: {basarili_gorev_sayisi}")
        else:
            print("Bir hedef gorevi basarisiz oldu. Gorev dongusu durduruluyor.")
            break

    genel_bitis_zamani = time.time()
    toplam_gorev_suresi = genel_bitis_zamani - genel_baslangic_zamani

    print("\n================================")
    print("TUM GOREV AKISI BITTI")
    print(f"Toplam basarili hedef: {basarili_gorev_sayisi}")
    print(f"Genel gorev suresi: {toplam_gorev_suresi:.2f} saniye")
    print("================================\n")
