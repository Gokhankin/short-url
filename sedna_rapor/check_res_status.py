import sys
sys.path.append("/home/society/Masaüstü/short/sedna_rapor")
from app import get_db

conn = get_db()
if not conn:
    print("Veritabanına bağlanılamadı!")
    exit(1)

cursor = conn.cursor()

# 1. 2026 Rezervasyon Durum Sayılarını Çekelim
print("\n--- 2026 Rezervasyon Durumları (Reservation Tablosu) ---")
try:
    cursor.execute("""
    SELECT Status, COUNT(*) as Count 
    FROM Reservation 
    WHERE CheckinDate >= '2026-01-01' AND CheckinDate <= '2026-12-31'
    GROUP BY Status
    """)
    rows = cursor.fetchall()
    for r in rows:
        print(f"Durum (Status): {r.Status} -> Adet: {r.Count}")
except Exception as e:
    print(f"Hata: {e}")

# 2. 2026 Günlük Detay Durum Sayılarını Çekelim
print("\n--- 2026 Günlük Detay Durumları (DailyDetail Tablosu) ---")
try:
    cursor.execute("""
    SELECT Status, COUNT(*) as Count 
    FROM DailyDetail 
    WHERE StayDate >= '2026-01-01' AND StayDate <= '2026-12-31'
    GROUP BY Status
    """)
    rows = cursor.fetchall()
    for r in rows:
        print(f"Durum (Status): {r.Status} -> Adet: {r.Count}")
except Exception as e:
    print(f"Hata: {e}")

# 3. Rezervasyon Tablosundaki Birkaç Örnek Satırı İnceleyelim
print("\n--- 2026 Örnek Rezervasyon Satırları ---")
try:
    cursor.execute("""
    SELECT TOP 5 RecId, CheckinDate, CheckOutDate, Status, VoucherNumber, AgencyRecId
    FROM Reservation
    WHERE CheckinDate >= '2026-01-01' AND Status != -1
    """)
    rows = cursor.fetchall()
    for r in rows:
        print(f"RecId: {r.RecId}, In: {r.CheckinDate}, Out: {r.CheckOutDate}, Status: {r.Status}, Voucher: {r.VoucherNumber}")
except Exception as e:
    print(f"Hata: {e}")

conn.close()
