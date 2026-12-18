import time
from dronekit import LocationGlobalRelative, VehicleMode
from enum import Enum
from fatih_robotek.ayarlar import STABIL_HIZ, STABIL_MESAFE, STABIL_SURE
from fatih_robotek.arac import ardupilot_home_ayarla, simpleGotoMavlink
from fatih_robotek.guvenlik import failsafe_durum_kontrol, failsafe_uygula
from fatih_robotek.konum import mesafe_hesapla_metre


class Profil(Enum):
    ARDUPILOT = "ardupilot"
    SIMPLEGOTO = "simplegoto"


def arm_ve_takeoff(vehicle, hedef_yukseklik, home_noktasi=None, *, profil):
    print(f"{hedef_yukseklik} metre kalkis komutu geldi. Drone ARM ediliyor...")

    vehicle.mode = VehicleMode("GUIDED")

    while vehicle.mode.name != "GUIDED":
        print("GUIDED mod bekleniyor...")
        time.sleep(1)

    if home_noktasi is not None:
        ardupilot_home_ayarla(vehicle, home_noktasi)
        time.sleep(0.5)

    if not vehicle.armed:
        if profil is Profil.ARDUPILOT:
            # LAND sonrası uçuş kontrolcüsünün hazır olmasını bekle.
            time.sleep(1.0)

        while not vehicle.is_armable:
            print("Drone henuz ARM edilemez.")
            time.sleep(1)

        vehicle.armed = True
        arm_baslangic_zamani = time.time()

        while not vehicle.armed:
            print("ARM olmasi bekleniyor...")

            if time.time() - arm_baslangic_zamani > 30:
                print("ARM zaman asimina girdi. Drone ARM edilemedi.")
                return False

            time.sleep(1)

        print("ARM edildi.")
    else:
        print("Drone zaten ARM durumda. Tekrar ARM edilmeyecek.")

    print("Mod:", vehicle.mode.name)
    print("Armed:", vehicle.armed)
    print("Konum:", vehicle.location.global_relative_frame)

    print(f"{hedef_yukseklik} metreye kalkis basliyor...")
    vehicle.simple_takeoff(hedef_yukseklik)

    baslangic_zamani = time.time()

    while True:
        yukseklik = vehicle.location.global_relative_frame.alt

        print(
            f"Anlik yukseklik: {yukseklik:.2f} m | "
            f"Mod: {vehicle.mode.name} | "
            f"ARM: {vehicle.armed}"
        )

        if profil is Profil.ARDUPILOT and not vehicle.armed:
            print("Takeoff sirasinda drone DISARM oldu.")
            return False

        if yukseklik >= hedef_yukseklik * 0.90:
            print("Hedef yukseklige yeterince ulasildi...")
            return True

        if time.time() - baslangic_zamani > 30:
            if yukseklik >= hedef_yukseklik * 0.75:
                print("Drone hedef yukseklige yeterince yaklasti. Goreve devam ediliyor...")
                return True

            print("Takeoff zaman asimina girdi. Drone hedef yukseklige ulasamadi.")
            return False

        time.sleep(1)


def hedefe_git(vehicle, hedef_lat, hedef_lon, hedef_yukseklik, hedef_mesafe=1.0, zaman_asimi=60, home_noktasi=None, *, profil):
    print("Hedefe gitme komutu geldi...")

    if vehicle.mode.name != "GUIDED":
        print("Drone GUIDED moda aliniyor...")
        vehicle.mode = VehicleMode("GUIDED")

        while vehicle.mode.name != "GUIDED":
            print("GUIDED mod bekleniyor...")
            time.sleep(1)

    hedef_konum = LocationGlobalRelative(hedef_lat, hedef_lon, hedef_yukseklik)

    print(f"Hedef konum: Lat={hedef_lat}, Lon={hedef_lon}, Alt={hedef_yukseklik}")

    simpleGotoMavlink(vehicle, hedef_konum, hedef_konum.alt)

    baslangic_zamani = time.time()
    son_komut_zamani = time.time()

    while True:
        mevcut_konum = vehicle.location.global_relative_frame

        if profil is Profil.ARDUPILOT and (mevcut_konum.lat is None or mevcut_konum.lon is None):
            print("UYARI: Hedefe giderken GPS konumu yok. Sonraki olcum bekleniyor.")
            time.sleep(1)
            continue

        kalan_mesafe = mesafe_hesapla_metre(
            mevcut_konum, hedef_konum, gps_kontrol=profil is Profil.ARDUPILOT
        )

        if home_noktasi is not None:
            guvenli_mi, sebep = failsafe_durum_kontrol(vehicle, home_noktasi)
            if not guvenli_mi:
                return failsafe_uygula(vehicle, sebep)

        if time.time() - son_komut_zamani > 2.0:
            simpleGotoMavlink(vehicle, hedef_konum, hedef_konum.alt)
            son_komut_zamani = time.time()

        print(
            f"Kalan mesafe: {kalan_mesafe:.2f} m | "
            f"Konum: {mevcut_konum.lat:.8f}, {mevcut_konum.lon:.8f} | "
            f"Yukseklik: {mevcut_konum.alt:.2f} m | "
            f"Mod: {vehicle.mode.name}"
        )

        if kalan_mesafe <= hedef_mesafe:
            print("Hedef konuma ulasildi.")
            return True

        if time.time() - baslangic_zamani > zaman_asimi:
            print("Hedefe gitme zaman asimina girdi.")
            return False

        if vehicle.mode.name != "GUIDED":
            print("Drone GUIDED moddan cikti. Gorev iptal.")
            return False

        time.sleep(1)


def hedef_ustunde_stabil_ol(vehicle, hedef_lat, hedef_lon, hedef_yukseklik, home_noktasi=None, *, profil):
    print("Hedef ustunde stabilizasyon basladi...")

    hedef_konum = LocationGlobalRelative(hedef_lat, hedef_lon, hedef_yukseklik)
    simpleGotoMavlink(vehicle, hedef_konum, hedef_konum.alt)

    stabil_baslangic = None
    baslangic_zamani = time.time()

    while True:
        mevcut_konum = vehicle.location.global_relative_frame

        if profil is Profil.ARDUPILOT and (mevcut_konum.lat is None or mevcut_konum.lon is None):
            print("UYARI: Stabilizasyonda GPS konumu yok. Sonraki olcum bekleniyor.")
            time.sleep(0.5)
            continue

        kalan_mesafe = mesafe_hesapla_metre(
            mevcut_konum, hedef_konum, gps_kontrol=profil is Profil.ARDUPILOT
        )

        if home_noktasi is not None:
            guvenli_mi, sebep = failsafe_durum_kontrol(vehicle, home_noktasi)
            if not guvenli_mi:
                return failsafe_uygula(vehicle, sebep)

        anlik_hiz = vehicle.groundspeed
        if anlik_hiz is None:
            anlik_hiz = 99

        print(
            f"Stabil kontrol | "
            f"Mesafe: {kalan_mesafe:.2f} m | "
            f"Hiz: {anlik_hiz:.2f} m/s"
        )

        if kalan_mesafe <= STABIL_MESAFE and anlik_hiz <= STABIL_HIZ:
            if stabil_baslangic is None:
                stabil_baslangic = time.time()

            if time.time() - stabil_baslangic >= STABIL_SURE:
                print("Drone hedef ustunde stabil.")
                return True
        else:
            stabil_baslangic = None
            simpleGotoMavlink(vehicle, hedef_konum, hedef_konum.alt)

        if time.time() - baslangic_zamani > 30:
            print("Stabilizasyon zaman asimina girdi.")
            return False

        if vehicle.mode.name != "GUIDED":
            print("Drone GUIDED moddan cikti. Stabilizasyon iptal.")
            return False

        time.sleep(0.5)
