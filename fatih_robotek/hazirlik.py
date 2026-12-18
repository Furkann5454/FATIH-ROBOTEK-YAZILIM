from fatih_robotek.ayarlar import HOME_NOKTASI, WPNAV_INIS_HIZI
from fatih_robotek.arac import konum_hazir_mi, wpnav_speed_dn_ayarla


def gorevi_hazirla(vehicle):
    home = HOME_NOKTASI.copy()
    if not konum_hazir_mi(vehicle):
        print("Konum hazir degil. Gorev baslatilmadi.")
        return None

    home["alt"] = vehicle.location.global_frame.alt

    if home["alt"] is None:
        print("Home global irtifasi alinamadi. Gorev baslatilmadi.")
        return None

    print(f"Home global irtifasi kaydedildi: {home['alt']:.2f} m")

    print("\nHOME NOKTASI")
    print(f"Home Lat: {home['lat']:.8f}")
    print(f"Home Lon: {home['lon']:.8f}")
    print(f"Home Alt: {home['alt']:.2f}\n")

    wpnav_speed_dn_ayarla(vehicle, WPNAV_INIS_HIZI)
    return home
