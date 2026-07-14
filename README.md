# E-Commerce Data Pipeline

Kaggle'daki [Online Retail](https://www.kaggle.com/datasets/vijayuv/onlineretail) veri setini alan, temizleyip PostgreSQL'e yükleyen ve SQL ile satış analiz tabloları oluşturan uçtan uca bir ETL pipeline.

Ham veri ~542K satırdan oluşuyor; iade kayıtları, boş `CustomerID`/`Description` değerleri ve hatalı fiyat/miktar satırları içeriyor. Pipeline bunları filtreleyip `orders` tablosuna, oradan da günlük/aylık/ülke bazlı ve ürün bazlı hazır analiz tablolarına dönüştürüyor.

## Mimari

```
Kaggle CSV (data/raw/data.csv)
        │
        ▼
clean_data.py  ──►  data/processed/orders_clean.csv
        │
        ▼
load_to_postgres.py  ──►  PostgreSQL: orders tablosu
        │
        ▼
create_tables.py (create_analytics_tables.sql)
        │
        ▼
daily_sales / country_sales / top_products / monthly_sales
```

`run_pipeline.py` yukarıdaki üç Python adımını sırayla çalıştırır.

## Kurulum

```bash
git clone https://github.com/ydalki/ecommerce-data-pipeline.git
cd ecommerce-data-pipeline

python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env           # gerekirse DB bilgilerini değiştirin
```

### Veri Setini İndirme

Ham veri repoya dahil edilmemiştir (büyük CSV dosyaları git için uygun değil). Kaggle'dan [Online Retail](https://www.kaggle.com/datasets/vijayuv/onlineretail) veri setini indirip `data/raw/data.csv` olarak kaydedin.

### PostgreSQL'i Başlatma

```bash
docker compose up -d
docker ps                                             # container ayakta mı kontrol et
docker exec -it ecommerce_postgres psql -U user -d ecommerce   # bağlan
```

## Pipeline'ı Çalıştırma

```bash
python scripts/run_pipeline.py
```

Bu komut sırayla şunları çalıştırır ve herhangi bir adım başarısız olursa hemen durur:

```
python scripts/clean_data.py
python scripts/load_to_postgres.py
python scripts/create_tables.py
```

Her adımın kendi hata kontrolü var (eksik dosya, kolon uyuşmazlığı, DB bağlantı hatası vb.) ve loglar timestamp ile basılır.

## Veri Temizleme Mantığı

`scripts/clean_data.py` içindeki `transform()` fonksiyonu ham veriye şu kuralları uygular:

| Kural | Neden |
|---|---|
| `CustomerID` boş olan satırlar çıkarılır | Müşteriye bağlanamayan satış analiz için kullanışsız |
| `Description` boş olan satırlar çıkarılır | Ürün bazlı raporlarda anlamsız kayıt oluşturuyor |
| `Quantity <= 0` çıkarılır | Negatif miktar veri setinde iade/iptal işlemlerini temsil ediyor, satış değil |
| `UnitPrice <= 0` çıkarılır | Sıfır/negatif fiyat veri girişi hatası |
| `InvoiceDate` parse edilemeyen satırlar çıkarılır | Zaman bazlı tablolar (`daily_sales`, `monthly_sales`) tarih gerektiriyor |
| Kolonlar `snake_case`'e çevrilir | PostgreSQL kolon isimlendirme konvansiyonu |

Gerçek veri setinde bu kurallar satırların **%26'sını** filtreliyor (541.909 → 397.884), çoğunlukla iade kayıtları ve `CustomerID` eksik misafir alışverişleri yüzünden.

`transform()` fonksiyonu dosya I/O'sundan ayrı tutuldu ki `tests/test_clean_data.py` içinde gerçek dosya olmadan test edilebilsin.

## Testler

```bash
pytest tests/ -v
```

Testler `transform()` fonksiyonunun her filtreleme kuralını (eksik değer, negatif miktar/fiyat, geçersiz tarih), kolon dönüşümünü ve `total_amount` hesaplamasını küçük bir örnek DataFrame üzerinde doğruluyor.

## Oluşturulan Analiz Tabloları

| Tablo | İçerik |
|---|---|
| `orders` | Temizlenmiş ham satış verisi |
| `daily_sales` | Günlük sipariş sayısı, adet, ciro |
| `country_sales` | Ülke bazlı ciro (yüksekten düşüğe) |
| `top_products` | En çok ciro getiren ürünler |
| `monthly_sales` | Aylık sipariş sayısı, adet, ciro |

Örnek sorgular:

```sql
SELECT COUNT(*) FROM orders;
SELECT * FROM daily_sales ORDER BY order_date DESC LIMIT 5;
SELECT * FROM top_products LIMIT 5;
```

## Bilinen Sınırlamalar / Geliştirme Fikirleri

- Pipeline tam yeniden çalıştırma (full refresh) yapıyor; `orders` tablosu her seferinde `replace` ediliyor. Artımlı (incremental) yükleme yok.
- Orkestrasyon yok — pipeline manuel veya cron ile tetikleniyor. İleride Airflow/Prefect ile zamanlanabilir.
- Veri kalitesi kontrolleri (Great Expectations gibi) eklenerek beklenmeyen şema değişiklikleri erken yakalanabilir.

## Kullanılan Teknolojiler

Python · Pandas · PostgreSQL · SQLAlchemy · Docker · pytest

## Lisans

MIT — bkz. [LICENSE](LICENSE).
