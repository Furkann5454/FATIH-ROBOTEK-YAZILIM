import math


def mesafe_hesapla_metre(konum1, konum2, *, gps_kontrol=True):
    if gps_kontrol and (konum1.lat is None or konum1.lon is None or konum2.lat is None or konum2.lon is None):
        return float("inf")

    dlat = konum2.lat - konum1.lat
    dlon = konum2.lon - konum1.lon
    ortalama_lat = math.radians((konum1.lat + konum2.lat) / 2)

    metre_lat = dlat * 111320
    metre_lon = dlon * 111320 * math.cos(ortalama_lat)

    return math.sqrt(metre_lat ** 2 + metre_lon ** 2)
