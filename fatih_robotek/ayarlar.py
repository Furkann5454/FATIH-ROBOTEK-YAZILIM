BAGLANTI_ADRESI = "tcp:192.168.30.3:5760"   # Gerçek drone bağlantısı

# Uçuş ayarları
HEDEF_YUKSEKLIK = 10          # Kalkış ve seyir irtifası
HEDEF_MESAFE = 1.2            # Hedefe bu mesafe altında ulaşıldı kabul edilir
INIS_SONRASI_BEKLEME = 0      # LAND sonrası yerde ekstra bekleme

STABIL_MESAFE = 1.2           # Stabil kabul için hedef mesafe eşiği
STABIL_HIZ = 0.4              # Stabil kabul için hız eşiği
STABIL_SURE = 2.0             # Şartlar bu süre sağlanırsa stabil kabul edilir

WPNAV_INIS_HIZI = 100         # WPNAV_SPEED_DN, cm/s

YERDE_KABUL_IRTIFA = 0.55
YERDE_KABUL_HIZ = 0.35
YERDE_ONAY_SURESI = 1.0

WATCHDOG_AKTIF = True
RTL_KULLAN = True
MAKS_HOME_MESAFESI = 400
MAKS_IRTIFA = 40

# LAND/DISARM sonrası kullanıcıya karar vermesi için verilecek süre.
# Bu süre içinde tuş gelmezse normal akış devam eder.
KOMUT_BEKLEME_SURESI = 5.0

HOME_NOKTASI = {
    "isim": "Home",
    "lat": 40.74403631,
    "lon": 30.33869061
}

GOREV_NOKTALARI = [
    {"isim": "Hedef_1", "lat": 40.74421326, "lon": 30.33874879},
    {"isim": "Hedef_2", "lat": 40.74434805, "lon": 30.33848807},
    {"isim": "Hedef_3", "lat": 40.74453955, "lon": 30.33866349},
    {"isim": "Hedef_4", "lat": 40.74467783, "lon": 30.33840338},
]

# SimpleGoto inişi (metre ve saniye)
YAKIN_INIS_IRTIFA = 4.50
LAND_GECIS_IRTIFA = 5.00
BEKLEME_BASLAT_IRTIFA = 0.55
LAND_TAKILMA_SURESI = 3.0
LAND_KURTARMA_IRTIFA = 0.35
LAND_KURTARMA_SURESI = 5.0
LAND_KURTARMA_MAX_DENEME = 1
LAND_TAKILMA_IRTIFA_FARKI = 0.03
