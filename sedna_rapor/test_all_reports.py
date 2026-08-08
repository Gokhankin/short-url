import sys
import datetime
import pandas as pd

sys.path.append("/home/society/Masaüstü/short/sedna_rapor")
from app import get_db

conn = get_db()
if not conn:
    print("Veritabanına bağlanılamadı!")
    exit(1)

cursor = conn.cursor()

start_date = datetime.datetime(2026, 6, 1)
end_date = datetime.datetime(2026, 6, 30)

reports_to_test = {
    # 1. Room Type Forecast
    "1. Room Type Forecast (11001)": {
        "query": "EXEC dbo.[0101003_RoomTypeForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0, 0",
        "params": (start_date, end_date)
    },
    # 2. General Forecast
    "2. General Forecast (101001)": {
        "query": "EXEC dbo.[0101001_GeneralForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0, ''",
        "params": (start_date, end_date)
    },
    # 3. Cancel Report
    "3. Cancel Report (445)": {
        "query": "EXEC dbo.[0201002_CancelReservationReport] '2015-01-01', '2030-12-31', ?, ?, '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 'Cancelled', '', '', '', '', '', 0, 0, '', 0, ''",
        "params": (start_date, end_date)
    },
    # 4. Nationality Forecast
    "4. Nationality Forecast (0101005)": {
        "query": "EXEC dbo.[0101005_NationalityForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0, ''",
        "params": (start_date, end_date)
    },
    # 5. Board Type Forecast
    "5. Board Type Forecast (0101006)": {
        "query": "EXEC dbo.[0101006_BoardTypeForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0",
        "params": (start_date, end_date)
    },
    # 6 & 7. Accommodation Analysis
    "6 & 7. Accommodation Analysis (0103901)": {
        "query": "EXEC dbo.[0103901_AccommodationAnalysis] 'This Period', '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, '', '', 0, '', 0, 0, 0, '', 0, 0, '', '', '', ''",
        "params": (start_date, end_date)
    },
    # 8. Department Revenue Tax
    "8. Department Revenue Tax (03011007)": {
        "query": "EXEC dbo.[0301007_DepartmentRevenueTaxDetailReport] 1, '', ?, 0, 0, 'EUR', ''",
        "params": (start_date,)
    }
}

print("\n--- TOPLU RAPOR ÇALIŞMA VE DOSYA DOĞRULAMA TESTLERİ ---")
for name, data in reports_to_test.items():
    print(f"\nTest Ediliyor: {name}")
    try:
        cursor.execute(data["query"], data["params"])
        rows = cursor.fetchall()
        print(f"  Result: ✅ BAŞARILI! Dönen Satır Sayısı: {len(rows)}")
        if rows:
            print(f"  Örnek İlk Satır: {list(rows[0])[:6]}")
    except Exception as e:
        print(f"  Result: ❌ HATA! Hata detayı: {e}")

conn.close()
