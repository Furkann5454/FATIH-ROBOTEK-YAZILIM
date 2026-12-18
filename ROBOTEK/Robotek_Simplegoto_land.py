"""GUIDED ile alçalma ve LAND geçişi kullanan üç turluk görev."""

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from fatih_robotek.gorevler.simplegoto import gorevi_yurut
    from fatih_robotek.uygulama import calistir

    calistir(gorevi_yurut, ilk_hedef=1, tur_sayisi=3)
