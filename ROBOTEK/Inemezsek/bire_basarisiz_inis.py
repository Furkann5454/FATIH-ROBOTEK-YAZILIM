"""Hedef_1 ile başlayan üç turluk doğrudan LAND görevi."""

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from fatih_robotek.gorevler.ardupilot import gorevi_yurut
    from fatih_robotek.uygulama import calistir

    calistir(gorevi_yurut, ilk_hedef=1, tur_sayisi=3)
