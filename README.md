# FATİH ROBOTEK
[Görev başlatıcıları](ROBOTEK/) · [Uçuş ayarları](fatih_robotek/ayarlar.py) · [Saha ölçümleri](docs/) · [Testler](tests/)

DroneKit ve MAVLink ile dört hedef arasında uçuş, iniş ve başlangıç noktasına (HOME) dönüş görevlerini yöneten Python projesi. İki görev akışı aynı saha ayarlarını kullanır.

| Başlatıcı | İniş yöntemi | Hedef sırası | Tur |
| --- | --- | --- | --- |
| [ArduPilot LAND](ROBOTEK/Robotek_Ardupilot_Land.py) | Doğrudan LAND | 1 → 2 → 3 → 4 | 4 |
| [SimpleGoto](ROBOTEK/Robotek_Simplegoto_land.py) | GUIDED ile alçalma, ardından LAND | 1 → 2 → 3 → 4 | 3 |
| [Alternatif başlangıçlar](ROBOTEK/Inemezsek/) | Doğrudan LAND | Dosyada seçilen hedeften başlayarak dört hedef | 3 |

Her hedefin ardından araç HOME'a döner. Örneğin `uce_basarisiz_inis.py` sırasıyla 3, 4, 1 ve 2 numaralı hedefleri ziyaret eder. Alternatif başlangıç dosyaları operatör tarafından ayrı çalıştırılır.

## Kodda nereden başlamalı?

| Konu | Dosya |
| --- | --- |
| Bağlantı adresi, koordinatlar, uçuş eşikleri | [ayarlar.py](fatih_robotek/ayarlar.py) |
| Bağlantı, rota ve tur döngüsü | [uygulama.py](fatih_robotek/uygulama.py) |
| GPS ve EKF kontrolü, HOME, MAVLink komutları | [hazirlik.py](fatih_robotek/hazirlik.py) ve [arac.py](fatih_robotek/arac.py) |
| Kalkış, hedefe ulaşma ve stabilizasyon | [seyir.py](fatih_robotek/seyir.py) ve [konum.py](fatih_robotek/konum.py) |
| İrtifa ve mesafe kontrolleri, RTL ve LAND kararları | [guvenlik.py](fatih_robotek/guvenlik.py) |
| Hedef sırası ve operatör komutları | [gorevler/](fatih_robotek/gorevler/) ve [operator.py](fatih_robotek/operator.py) |
| İniş yöntemleri | [inis/](fatih_robotek/inis/) |
| GPS örnekleme | [GPS başlatıcısı](GPS_Alma/GPS_Al.py) ve [gps.py](fatih_robotek/gps.py) |

Eski denemeler [Yedekler/](Yedekler/) klasöründe, saha ölçümleri [docs/saha_konumlar.txt](docs/saha_konumlar.txt) dosyasındadır. Aktif görevler koordinatları doğrudan `ayarlar.py` dosyasından okur.

## Yerel kontrol

Klavye girişi için POSIX terminali gerekir. Depo kökünde, DroneKit ile uyumlu bir Python ortamında aşağıdaki komutlarla bağımlılıkları kurup araç bağlantısı açmadan testleri çalıştırabilirsiniz.

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

## Çalıştırmadan önce

- Başlatıcılar varsayılan olarak gerçek araç adresine bağlanır. Bağlantı adresini, HOME ve hedef koordinatlarını kontrol edin. Önce bir simülatörde doğrulayın.
- Başlatıcıyı tek başına kopyalamayın. Yanında depo dizin yapısı ve `fatih_robotek/` paketi bulunmalıdır.
- Bağlantı kurulduktan sonra `b` görevi başlatır. Doğrudan LAND akışında inişten sonraki beş saniye içinde `r` aynı hedefi, `h` HOME'u tekrar seçer.
- Mevcut davranışta bir tur başarısız olsa bile dış döngü sonraki turu başlatabilir. Ctrl+C bağlantıyı kapatır ve uçuş modunu değiştirmez.
- GPS koordinatı eksikse ArduPilot seyir döngüsü yeni ölçümü bekler. SimpleGoto aynı bekleme kontrolünü içermez. İki profilin kalkış sırasında DISARM kontrolleri de farklıdır.
