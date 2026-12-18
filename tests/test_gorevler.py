"""Gerçek araca bağlanmadan rota, operatör komutları ve sınır kontrollerini sınar."""

import io
import sys
import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fatih_robotek import gps, guvenlik, uygulama
from fatih_robotek.ayarlar import HOME_NOKTASI, MAKS_IRTIFA
from fatih_robotek.gorevler import ardupilot, simplegoto
from fatih_robotek.konum import mesafe_hesapla_metre


class GorevTestleri(unittest.TestCase):
    def setUp(self):
        ekran = patch("sys.stdout", io.StringIO())
        ekran.start()
        self.addCleanup(ekran.stop)

    def test_baslaticilar(self):
        dizin = Path(__file__).resolve().parents[1] / "ROBOTEK"
        senaryolar = [
            ("Robotek_Ardupilot_Land", ardupilot, 1, 4),
            ("Robotek_Simplegoto_land", simplegoto, 1, 3),
            ("Inemezsek/bire_basarisiz_inis", ardupilot, 1, 3),
            ("Inemezsek/ikiye_basarisiz_inis", ardupilot, 2, 3),
            ("Inemezsek/uce_basarisiz_inis", ardupilot, 3, 3),
            ("Inemezsek/dorde_basarisiz_inis", ardupilot, 4, 3),
        ]
        for ad, modul, ilk, tur in senaryolar:
            with self.subTest(ad=ad), patch.object(uygulama, "calistir") as baslat:
                with patch("sys.path", sys.path.copy()):
                    runpy.run_path(str(dizin / (ad + ".py")), run_name="__main__")
                baslat.assert_called_once_with(modul.gorevi_yurut, ilk_hedef=ilk, tur_sayisi=tur)

    def test_rota(self):
        for ilk in range(1, 5):
            isimler = [p["isim"] for p in uygulama.rota(ilk)]
            self.assertEqual(isimler, [f"Hedef_{(ilk - 1 + i) % 4 + 1}" for i in range(4)])
        for ilk in (0, 5):
            with self.assertRaises(ValueError):
                uygulama.rota(ilk)

    @patch.object(ardupilot, "gorevi_hazirla", return_value=HOME_NOKTASI)
    @patch.object(ardupilot, "sureli_tus_kontrolu", side_effect=["r", "h", "h", None])
    @patch.object(ardupilot, "konuma_git_ve_land", return_value=True)
    def test_operator_tekrari(self, git, tus, hazirla):
        ardupilot.gorevi_yurut(Mock(), uygulama.rota(2)[:1])
        ziyaret = [c.args[1]["isim"] for c in git.call_args_list]
        self.assertEqual(ziyaret, ["Hedef_2", "Hedef_2", "Home", "Home"])

    @patch.object(simplegoto, "gorevi_hazirla", return_value=HOME_NOKTASI)
    @patch.object(simplegoto, "tek_hedef_gorevi", return_value=False)
    def test_basarisiz_hedef_turu_bitirir(self, git, hazirla):
        simplegoto.gorevi_yurut(Mock(), uygulama.rota(1))
        self.assertEqual(git.call_count, 1)

    @patch.object(uygulama, "b_tusu_bekle")
    @patch.object(uygulama, "connect")
    def test_kesintide_baglanti_kapanir(self, baglan, bekle):
        uygulama.calistir(Mock(side_effect=KeyboardInterrupt), ilk_hedef=1, tur_sayisi=3)
        baglan.return_value.close.assert_called_once_with()

    def test_sinir_ihlalleri(self):
        arac = Mock(ekf_ok=True, armed=True)
        arac.gps_0.fix_type = 3
        for fark, alt, mod in [(0, MAKS_IRTIFA + 1, "LAND"), (0.01, 10, "RTL")]:
            konum = SimpleNamespace(lat=HOME_NOKTASI["lat"] + fark, lon=HOME_NOKTASI["lon"], alt=alt)
            arac.location.global_relative_frame = konum
            uygun, sebep = guvenlik.failsafe_durum_kontrol(arac, HOME_NOKTASI)
            self.assertFalse(uygun)
            guvenlik.failsafe_uygula(arac, sebep)
            self.assertEqual(arac.mode.name, mod)

    def test_eksik_konum(self):
        nokta = SimpleNamespace(lat=None, lon=1)
        self.assertEqual(mesafe_hesapla_metre(nokta, nokta), float("inf"))

    @patch.object(gps.time, "sleep")
    def test_gps_ortalama(self, bekle):
        arac = Mock()
        arac.location.global_relative_frame = SimpleNamespace(lat=40, lon=30)
        self.assertEqual(gps.gps_ortalama_al(arac), (40, 30))
        self.assertEqual(bekle.call_count, gps.ORNEK_SAYISI)
