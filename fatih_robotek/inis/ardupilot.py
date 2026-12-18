import time
from dronekit import VehicleMode
from fatih_robotek.ayarlar import YERDE_KABUL_HIZ, YERDE_KABUL_IRTIFA, YERDE_ONAY_SURESI


def land_ol(vehicle, bekleme_suresi=0, zaman_asimi=90):
    print("Direkt LAND inisi basliyor...")
    print("GUIDED ile alcalma yok. Direkt LAND moduna geciliyor...")

    vehicle.mode = VehicleMode("LAND")

    land_mod_baslangic = time.time()

    while vehicle.mode.name != "LAND":
        print("LAND mod bekleniyor...")

        if time.time() - land_mod_baslangic > 5:
            print("LAND moda gecilemedi.")
            return False

        time.sleep(0.2)

    yerde_aday_baslangic = None
    bekleme_baslangic = None
    land_baslangic = time.time()
    arm_bekleme_mesaji_yazildi = False

    while True:
        yukseklik = vehicle.location.global_relative_frame.alt
        hiz = vehicle.groundspeed

        if hiz is None:
            hiz = 0

        print(
            f"LAND | "
            f"Yukseklik: {yukseklik:.2f} m | "
            f"Hiz: {hiz:.2f} m/s | "
            f"ARM: {vehicle.armed} | "
            f"Mod: {vehicle.mode.name}"
        )

        if not vehicle.armed:
            print("Drone DISARM oldu. Inis tamamlandi.")
            return True

        yerde_gibi = yukseklik <= YERDE_KABUL_IRTIFA and hiz <= YERDE_KABUL_HIZ

        if yerde_gibi:
            if yerde_aday_baslangic is None:
                yerde_aday_baslangic = time.time()
                print("Drone yerde gibi. Yerde onay suresi basladi...")

            yerde_aday_suresi = time.time() - yerde_aday_baslangic

            if yerde_aday_suresi >= YERDE_ONAY_SURESI and bekleme_baslangic is None:
                bekleme_baslangic = time.time()
                print("Bekleme sayaci basladi.")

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
                        print("Inis ve yerde bekleme tamamlandi.")
                        return True
        else:
            yerde_aday_baslangic = None
            bekleme_baslangic = None
            arm_bekleme_mesaji_yazildi = False

        if time.time() - land_baslangic > zaman_asimi + bekleme_suresi:
            print("LAND zaman asimina girdi.")
            return False

        time.sleep(0.2)
