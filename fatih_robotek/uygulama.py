from dronekit import connect
from fatih_robotek.ayarlar import BAGLANTI_ADRESI, GOREV_NOKTALARI
from fatih_robotek.operator import b_tusu_bekle


def rota(ilk_hedef):
    """Hedefleri belirtilen noktadan başlayarak bir kez dolaş."""
    if not 1 <= ilk_hedef <= len(GOREV_NOKTALARI):
        raise ValueError("Geçersiz başlangıç hedefi")
    i = ilk_hedef - 1
    return GOREV_NOKTALARI[i:] + GOREV_NOKTALARI[:i]


def calistir(gorev, *, ilk_hedef, tur_sayisi):
    hedefler = rota(ilk_hedef)
    print("Drone baglaniyor...")
    print("Baglanti adresi:", BAGLANTI_ADRESI)

    vehicle = connect(BAGLANTI_ADRESI, wait_ready=True, timeout=60)

    print("Drone baglandi.")
    print("Mod:", vehicle.mode.name)
    print("Armed:", vehicle.armed)
    print("Konum:", vehicle.location.global_relative_frame)

    try:
        b_tusu_bekle()
        for _ in range(tur_sayisi):
            gorev(vehicle, hedefler)

    except KeyboardInterrupt:
        print("Kullanici tarafindan durduruldu.")
        print("Mevcut moda dokunulmuyor.")

    finally:
        print("Vehicle kapatiliyor...")
        vehicle.close()
