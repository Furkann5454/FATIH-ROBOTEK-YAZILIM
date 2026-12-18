import time
from dronekit import LocationGlobalRelative, VehicleMode
from fatih_robotek.ayarlar import (
    BEKLEME_BASLAT_IRTIFA,
    LAND_GECIS_IRTIFA,
    LAND_KURTARMA_IRTIFA,
    LAND_KURTARMA_MAX_DENEME,
    LAND_KURTARMA_SURESI,
    LAND_TAKILMA_IRTIFA_FARKI,
    LAND_TAKILMA_SURESI,
    YAKIN_INIS_IRTIFA,
    YERDE_KABUL_HIZ,
    YERDE_KABUL_IRTIFA,
    YERDE_ONAY_SURESI,
)
from fatih_robotek.arac import simpleGotoMavlink


def land_takilma_kurtarma(vehicle, inis_lat, inis_lon):
    print("LAND modunda alcalma durdu. Kisa GUIDED kurtarma uygulanıyor...")

    vehicle.mode = VehicleMode("GUIDED")

    guided_baslangic = time.time()

    while vehicle.mode.name != "GUIDED":
        print("GUIDED mod bekleniyor...")

        if time.time() - guided_baslangic > 5:
            print("GUIDED moda gecilemedi. Kurtarma basarisiz.")
            return False

        time.sleep(0.2)

    hedef_kurtarma = LocationGlobalRelative(
        inis_lat,
        inis_lon,
        LAND_KURTARMA_IRTIFA
    )

    kurtarma_baslangic = time.time()
    son_komut_zamani = 0

    while time.time() - kurtarma_baslangic < LAND_KURTARMA_SURESI:
        if time.time() - son_komut_zamani > 0.5:
            simpleGotoMavlink(vehicle, hedef_kurtarma, hedef_kurtarma.alt)
            son_komut_zamani = time.time()

        yukseklik = vehicle.location.global_relative_frame.alt

        print(
            f"GUIDED kurtarma | "
            f"Yukseklik: {yukseklik:.2f} m | "
            f"ARM: {vehicle.armed} | "
            f"Mod: {vehicle.mode.name}"
        )

        if not vehicle.armed:
            print("Drone DISARM oldu. Kurtarma sonlandiriliyor.")
            return True

        if yukseklik <= YERDE_KABUL_IRTIFA:
            print("GUIDED kurtarma yeterince alcaltildi. LAND moduna donuluyor...")
            break

        time.sleep(0.2)

    vehicle.mode = VehicleMode("LAND")

    land_baslangic = time.time()

    while vehicle.mode.name != "LAND":
        print("LAND mod bekleniyor...")

        if time.time() - land_baslangic > 5:
            print("LAND moda geri gecilemedi.")
            return False

        time.sleep(0.2)

    print("Kurtarma tamamlandi. LAND moduna geri donuldu.")
    return True


def land_ol(vehicle, inis_lat, inis_lon, bekleme_suresi=0, zaman_asimi=40):
    print("Inis basliyor...")

    if vehicle.mode.name != "GUIDED":
        vehicle.mode = VehicleMode("GUIDED")

        while vehicle.mode.name != "GUIDED":
            print("GUIDED mod bekleniyor...")
            time.sleep(0.5)

    if inis_lat is None or inis_lon is None:
        print("Inis icin hedef konum alinamadi.")
        return False

    print(f"Inis hedef koordinati: Lat={inis_lat:.8f}, Lon={inis_lon:.8f}")

    print("1 metreye iniliyor...")
    hedef_1m = LocationGlobalRelative(inis_lat, inis_lon, 1.0)
    simpleGotoMavlink(vehicle, hedef_1m, hedef_1m.alt)

    baslangic_zamani = time.time()

    while True:
        yukseklik = vehicle.location.global_relative_frame.alt

        print(
            f"Simple_goto inis 1m | "
            f"Yukseklik: {yukseklik:.2f} m | "
            f"ARM: {vehicle.armed} | "
            f"Mod: {vehicle.mode.name}"
        )

        if not vehicle.armed:
            print("Drone zaten DISARM durumda.")
            return True

        if yukseklik <= 1.20:
            print("1 metre bolgesine ulasildi.")
            break

        if time.time() - baslangic_zamani > zaman_asimi:
            print("1 metreye inis zaman asimina girdi.")
            break

        if vehicle.mode.name != "GUIDED":
            print("Drone GUIDED moddan cikti. Inis iptal.")
            return False

        time.sleep(0.3)

    print(f"{YAKIN_INIS_IRTIFA:.2f} metre civarinda LAND gecisi hazirlaniyor...")
    hedef_yakin = LocationGlobalRelative(inis_lat, inis_lon, YAKIN_INIS_IRTIFA)
    simpleGotoMavlink(vehicle, hedef_yakin, hedef_yakin.alt)

    ikinci_asama_baslangic = time.time()
    son_komut_zamani = time.time()

    while True:
        yukseklik = vehicle.location.global_relative_frame.alt

        print(
            f"Simple_goto inis {YAKIN_INIS_IRTIFA:.2f}m | "
            f"Yukseklik: {yukseklik:.2f} m | "
            f"ARM: {vehicle.armed} | "
            f"Mod: {vehicle.mode.name}"
        )

        if not vehicle.armed:
            print("Drone zaten DISARM durumda.")
            return True

        if yukseklik <= LAND_GECIS_IRTIFA:
            print("Drone yere yaklasti. LAND moduna geciliyor...")
            break

        if time.time() - son_komut_zamani > 1.0:
            simpleGotoMavlink(vehicle, hedef_yakin, hedef_yakin.alt)
            son_komut_zamani = time.time()

        if time.time() - ikinci_asama_baslangic > 20:
            print("Yakin inis zaman asimina girdi. LAND moduna geciliyor...")
            break

        if vehicle.mode.name != "GUIDED":
            print("Drone GUIDED moddan cikti. Inis iptal.")
            return False

        time.sleep(0.3)

    vehicle.mode = VehicleMode("LAND")

    while vehicle.mode.name != "LAND":
        print("LAND mod bekleniyor...")
        time.sleep(0.2)

    yerde_aday_baslangic = None
    bekleme_baslangic = None
    land_baslangic = time.time()
    disarm_bekleme_suresi = 0
    disarm_yazildi = False
    arm_bekleme_mesaji_yazildi = False

    son_land_yukseklik = None
    son_land_kontrol_zamani = time.time()
    land_kurtarma_deneme_sayisi = 0

    while True:
        yukseklik = vehicle.location.global_relative_frame.alt
        hiz = vehicle.groundspeed

        if hiz is None:
            hiz = 0

        print(
            f"LAND son asama | "
            f"Yukseklik: {yukseklik:.2f} m | "
            f"Hiz: {hiz:.2f} m/s | "
            f"ARM: {vehicle.armed} | "
            f"Mod: {vehicle.mode.name}"
        )

        yerde_gibi = yukseklik <= YERDE_KABUL_IRTIFA and hiz <= YERDE_KABUL_HIZ

        if (
            vehicle.armed and
            vehicle.mode.name == "LAND" and
            not yerde_gibi and
            land_kurtarma_deneme_sayisi < LAND_KURTARMA_MAX_DENEME
        ):
            if son_land_yukseklik is None:
                son_land_yukseklik = yukseklik
                son_land_kontrol_zamani = time.time()
            else:
                gecen_sure = time.time() - son_land_kontrol_zamani
                irtifa_farki = abs(son_land_yukseklik - yukseklik)

                if gecen_sure >= LAND_TAKILMA_SURESI:
                    if yukseklik > YERDE_KABUL_IRTIFA and irtifa_farki <= LAND_TAKILMA_IRTIFA_FARKI:
                        land_kurtarma_deneme_sayisi += 1

                        kurtarma_sonuc = land_takilma_kurtarma(vehicle, inis_lat, inis_lon)

                        if not kurtarma_sonuc:
                            print("LAND takilma kurtarma basarisiz.")
                            return False

                        yerde_aday_baslangic = None
                        bekleme_baslangic = None
                        arm_bekleme_mesaji_yazildi = False
                        son_land_yukseklik = vehicle.location.global_relative_frame.alt
                        son_land_kontrol_zamani = time.time()
                        land_baslangic = time.time()
                        continue

                    son_land_yukseklik = yukseklik
                    son_land_kontrol_zamani = time.time()

        if yerde_gibi:
            if yerde_aday_baslangic is None:
                yerde_aday_baslangic = time.time()
                print("Drone yerde gibi. Yerde onay suresi basladi...")

            yerde_aday_suresi = time.time() - yerde_aday_baslangic

            bekleme_baslat_sarti = (
                yerde_aday_suresi >= YERDE_ONAY_SURESI and
                (
                    yukseklik <= BEKLEME_BASLAT_IRTIFA or
                    not vehicle.armed
                )
            )

            if bekleme_baslat_sarti and bekleme_baslangic is None:
                bekleme_baslangic = time.time()
                print("Bekleme sayaci basladi.")

            if not vehicle.armed and not disarm_yazildi:
                disarm_bekleme_suresi = time.time() - yerde_aday_baslangic
                print(
                    f"Drone DISARM oldu. "
                    f"Yerde kabulden disarm'a kadar gecen sure: {disarm_bekleme_suresi:.2f} sn"
                )
                disarm_yazildi = True

            if bekleme_baslangic is not None:
                yerde_gecen_sure = time.time() - bekleme_baslangic

                if yerde_gecen_sure >= bekleme_suresi:
                    if vehicle.armed:
                        if not arm_bekleme_mesaji_yazildi:
                            print(
                                "Yerde bekleme tamamlandi ama drone hala ARM durumda. "
                                "ArduPilot otomatik DISARM bekleniyor..."
                            )
                            arm_bekleme_mesaji_yazildi = True
                    else:
                        print(
                            f"Inis ve yerde bekleme tamamlandi. "
                            f"Istenen bekleme: {bekleme_suresi:.2f} sn | "
                            f"Yerde gecen sure: {yerde_gecen_sure:.2f} sn | "
                            f"ARM: {vehicle.armed}"
                        )
                        return True

        else:
            yerde_aday_baslangic = None
            bekleme_baslangic = None
            arm_bekleme_mesaji_yazildi = False

        if time.time() - land_baslangic > zaman_asimi + bekleme_suresi + 20:
            print("LAND son asama zaman asimina girdi.")
            return False

        time.sleep(0.2)
