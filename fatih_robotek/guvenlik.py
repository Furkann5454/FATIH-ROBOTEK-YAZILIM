from dronekit import LocationGlobalRelative, VehicleMode
from fatih_robotek.ayarlar import (
    MAKS_HOME_MESAFESI,
    MAKS_IRTIFA,
    RTL_KULLAN,
    WATCHDOG_AKTIF,
)
from fatih_robotek.konum import mesafe_hesapla_metre


def failsafe_durum_kontrol(vehicle, home_noktasi):
    if not WATCHDOG_AKTIF:
        return True, "Watchdog kapali"

    mevcut = vehicle.location.global_relative_frame

    if mevcut.lat is None or mevcut.lon is None:
        print("UYARI: GPS konumu yok | Goreve devam ediliyor.")
        return True, "GPS konumu yok ama devam"

    if vehicle.gps_0.fix_type is not None and vehicle.gps_0.fix_type < 3:
        print(f"UYARI: GPS fix zayif: {vehicle.gps_0.fix_type} | Goreve devam ediliyor.")

    if not vehicle.ekf_ok:
        print("UYARI: EKF sagliksiz gorunuyor | Goreve devam ediliyor.")

    if mevcut.alt > MAKS_IRTIFA:
        return False, f"Irtifa limiti asildi: {mevcut.alt:.2f} m"

    home_konum = LocationGlobalRelative(home_noktasi["lat"], home_noktasi["lon"], 0)
    home_uzaklik = mesafe_hesapla_metre(mevcut, home_konum)

    if home_uzaklik > MAKS_HOME_MESAFESI:
        return False, f"Alan disi riski: {home_uzaklik:.2f} m"

    return True, "Guvenli"


def failsafe_uygula(vehicle, sebep):
    print(f"FAILSAFE TETIKLENDI: {sebep}")

    if not vehicle.armed:
        print("Drone zaten armed degil.")
        return False

    if RTL_KULLAN and "Alan disi" in sebep:
        print("RTL moduna geciliyor...")
        vehicle.mode = VehicleMode("RTL")
        return False

    print("LAND moduna geciliyor...")
    vehicle.mode = VehicleMode("LAND")
    return False


def gorev_iptal_guvenli_mod(vehicle, sebep):
    print(f"Gorev iptal edildi: {sebep}")

    if not vehicle.armed:
        return False

    if vehicle.mode.name in ["RTL", "LAND"]:
        print(f"Drone zaten guvenli modda: {vehicle.mode.name}")
        return False

    print("Gorev durduruldu. Mevcut moda dokunulmuyor.")
    return False
