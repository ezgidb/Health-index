# Health Index

Veri merkezlerindeki **trafo**, **jeneratör** ve **kablo bağlantı noktası** ekipmanlarında izolasyon bozulmasını takip eden ve her ekipman için 0–100 arası bir **sağlık indeksi** hesaplayan servis.

> Durum: ilk sürüm (v0.1). Eşikler, ağırlıklar ve kategori sınırları **varsayımdır**; kodda `VARSAYIM` olarak işaretlenmiştir ve sahada doğrulanmalıdır.

## Teknoloji

- Python 3.11+
- FastAPI (REST API)
- SQLAlchemy + SQLite (varsayılan veritabanı)
- pytest

## Kurulum ve çalıştırma

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

API belgeleri: http://127.0.0.1:8000/docs

Veritabanı yolu `HEALTH_INDEX_DATABASE_URL` ortam değişkeniyle değiştirilebilir (varsayılan `sqlite:///./health_index.db`).

## Testler

```bash
pytest
```

## Klasör yapısı

```
app/
  main.py              FastAPI uygulaması
  config.py            Ayarlar (ortam değişkenleri)
  db.py                Veritabanı bağlantısı
  models.py            Equipment, Measurement tabloları
  schemas.py           API giriş/çıkış şemaları
  routers/equipment.py Ekipman, ölçüm ve sağlık indeksi uç noktaları
  health/
    parameters.py      Ekipman tipine göre parametreler, eşikler, ağırlıklar
    scoring.py         Sağlık indeksi hesaplama
tests/                 Birim ve API testleri
```

## API

| Yöntem | Yol | Açıklama |
|---|---|---|
| GET | `/health` | Servis durumu |
| POST | `/equipment` | Ekipman ekle (`transformer`, `generator`, `cable_joint`) |
| GET | `/equipment` | Ekipmanları listele |
| GET | `/equipment/{id}` | Ekipman detayı |
| POST | `/equipment/{id}/measurements` | Ölçüm ekle |
| GET | `/equipment/{id}/measurements` | Ölçümleri listele |
| GET | `/equipment/{id}/health` | Sağlık indeksini hesapla |

Örnek:

```bash
curl -X POST localhost:8000/equipment -H 'content-type: application/json' \
  -d '{"name": "TR-01", "type": "transformer", "location": "DC1 / Salon A"}'
curl -X POST localhost:8000/equipment/1/measurements -H 'content-type: application/json' \
  -d '{"parameter": "partial_discharge", "value": 120}'
curl localhost:8000/equipment/1/health
```

## Hesaplama yöntemi (v0.1)

1. Her parametre, "iyi" ve "kötü" eşikleri arasında doğrusal olarak 0–100 puana çevrilir.
2. Sağlık indeksi, ölçülen parametrelerin ağırlıklı ortalamasıdır. Her parametre için en son ölçüm kullanılır.
3. Ölçülmemiş parametreler hesaba katılmaz, yanıtta `missing_parameters` olarak listelenir.
4. Kategoriler: ≥80 `iyi`, ≥60 `orta`, ≥40 `zayif`, <40 `kritik`.

### İzlenen parametreler (eşikler VARSAYIM)

| Parametre | Birim | İyi | Kötü | Ağırlık | Trafo | Jeneratör | Kablo ek yeri |
|---|---|---|---|---|---|---|---|
| `insulation_resistance` | MΩ | 1000 | 100 | 3 | ✓ | ✓ | ✓ |
| `polarization_index` | – | 4.0 | 1.0 | 3 | ✓ | ✓ | |
| `tan_delta` | % | 0.5 | 2.0 | 3 | ✓ | ✓ | ✓ |
| `partial_discharge` | pC | 10 (kablo: 5) | 500 (kablo: 100) | 4 | ✓ | ✓ | ✓ |
| `dga_tdcg` | ppm | 720 | 4630 | 4 | ✓ | | |
| `oil_moisture` | ppm | 10 | 35 | 2 | ✓ | | |
| `oil_breakdown_voltage` | kV | 60 | 30 | 2 | ✓ | | |
| `hot_spot_temperature` | °C | 98 | 140 | 2 | ✓ | | |
| `winding_temperature` | °C | 105 | 155 | 2 | | ✓ | |
| `thermal_delta_t` | °C | 1 | 15 | 3 | | | ✓ |

Eşikler IEEE C57.104 (DGA), IEEE 43 (yalıtım direnci, PI), IEC 60270 (kısmi deşarj) gibi standartlardan esinlenilmiş yaklaşık değerlerdir. Gerilim seviyesine, ekipman yaşına ve üretici verisine göre ayarlanmalıdır.

## Sonraki adımlar (öneri)

- Eşiklerin ekipman bazında ayarlanabilmesi
- Zaman içindeki eğilimin (bozulma hızı) indekse katılması
- Ölçüm cihazlarından / SCADA'dan otomatik veri alımı
- Alarm ve bildirimler, basit bir pano (dashboard)
