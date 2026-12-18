"""GPS_Al.py [adres] [baud] ile konum örneklerini toplayıp ortalamasını yazdırır."""

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from fatih_robotek.gps import main

    main()
