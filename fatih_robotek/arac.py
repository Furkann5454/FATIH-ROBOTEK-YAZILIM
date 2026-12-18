import math
import time
from pymavlink import mavutil


def konum_hazir_mi(vehicle):
    print("GPS ve EKF kontrol ediliyor...")
    baslangic_zamani = time.time()

    while True:
        konum = vehicle.location.global_relative_frame
        gps = vehicle.gps_0

        lat_lon_var = konum.lat is not None and konum.lon is not None
        gps_fix_var = gps.fix_type is not None and gps.fix_type >= 3
        ekf_hazir = vehicle.ekf_ok

        print(
            f"GPS Fix: {gps.fix_type} | "
            f"EKF: {ekf_hazir} | "
            f"Konum: {konum.lat}, {konum.lon}"
        )

        if lat_lon_var and gps_fix_var and ekf_hazir:
            print("GPS ve EKF hazir.")
            return True

        if time.time() - baslangic_zamani > 120:
            print("GPS veya EKF hazir olmadi.")
            return False

        time.sleep(1)


def ardupilot_home_ayarla(vehicle, home_noktasi):
    home_alt = home_noktasi.get("alt", None)

    if home_alt is None:
        home_alt = vehicle.location.global_frame.alt

    if home_alt is None:
        home_alt = 0

    msg = vehicle.message_factory.command_long_encode(
        0,
        0,
        mavutil.mavlink.MAV_CMD_DO_SET_HOME,
        0,
        0,
        0,
        0,
        0,
        home_noktasi["lat"],
        home_noktasi["lon"],
        home_alt
    )

    vehicle.send_mavlink(msg)
    vehicle.flush()

    print(
        f"ArduPilot HOME ayarlandi: "
        f"{home_noktasi['lat']:.8f}, {home_noktasi['lon']:.8f}, Alt={home_alt:.2f}"
    )


def wpnav_speed_dn_ayarla(vehicle, hiz_cm_s):
    if hiz_cm_s < 10:
        hiz_cm_s = 10

    if hiz_cm_s > 500:
        hiz_cm_s = 500

    print(f"WPNAV_SPEED_DN ayarlaniyor: {hiz_cm_s} cm/s")

    msg = vehicle.message_factory.param_set_encode(
        0,
        0,
        b"WPNAV_SPEED_DN",
        float(hiz_cm_s),
        mavutil.mavlink.MAV_PARAM_TYPE_REAL32
    )

    vehicle.send_mavlink(msg)
    vehicle.flush()
    time.sleep(0.5)


def simpleGotoMavlink(vehicle, hedefKonum, irtifa):
    current_heading = vehicle.heading

    if current_heading is None:
        current_heading = 0

    heading_radians = math.radians(current_heading)

    print(f"Hedefe yoneliliyor. Mevcut yon sabiti: {current_heading} derece")

    msg = vehicle.message_factory.set_position_target_global_int_encode(
        0,
        0,
        0,
        mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
        3064,
        int(hedefKonum.lat * 1e7),
        int(hedefKonum.lon * 1e7),
        irtifa,
        0,
        0,
        0,
        0,
        0,
        0,
        heading_radians,
        0
    )

    vehicle.send_mavlink(msg)
    vehicle.flush()
