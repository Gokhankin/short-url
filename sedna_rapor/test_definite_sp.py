import sys
import datetime
import pandas as pd

sys.path.append("/home/society/Masaüstü/short/sedna_rapor")
from app import get_db

print("--- NEGATİF PARAMETRE DOĞRULAMA TESTİ ---")
conn = get_db()
if not conn:
    print("Veritabanına bağlanılamadı!")
    exit(1)

cursor = conn.cursor()

try:
    start_date = datetime.datetime(2026, 6, 1)
    end_date = datetime.datetime(2026, 6, 5)
    
    # Definite parametresini 1 yerine -1 geçiyoruz (26. parametre)
    print("\n1. Deneme: @Definite = -1, @Tentative = -1 ile çağrılıyor...")
    query = "EXEC dbo.[0101001_GeneralForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, 0, -1, -1, 0, ''"
    
    cursor.execute(query, (start_date, end_date))
    columns = [col[0] for col in cursor.description]
    rows = cursor.fetchall()
    
    print(f"✅ BAŞARILI: {len(rows)} satır veri çekildi.")
    df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
    
    print("\nİlk 5 Satır Verisi:")
    # Sadece sıfır olmayan sütunları veya ana sütunları gösterelim
    print(df[['StayDate', 'Cap', 'Sold_Room', 'Adult', 'PaidChild']].head())
    
    # Toplam satılan oda sayısına bakalım
    total_sold = df['Sold_Room'].sum()
    print(f"\nToplam Satılan Oda: {total_sold}")

except Exception as e:
    print(f"Hata: {e}")

conn.close()
