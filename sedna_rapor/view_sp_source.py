import sys
sys.path.append("/home/society/Masaüstü/short/sedna_rapor")
from app import get_db

conn = get_db()
if not conn:
    print("Veritabanına bağlanılamadı!")
    exit(1)

cursor = conn.cursor()

try:
    cursor.execute("SELECT OBJECT_DEFINITION(OBJECT_ID('dbo.0101003_RoomTypeForecastAnalysis_OR'))")
    row = cursor.fetchone()
    if row and row[0]:
        with open("/home/society/.gemini/antigravity/brain/5c9f932f-347a-4839-ba96-cdd37d0fc84b/scratch/sp_source.sql", "w") as f:
            f.write(row[0])
        print("✅ BAŞARILI: Prosedür kaynak kodu sp_source.sql olarak kaydedildi.")
    else:
        print("❌ Prosedür tanımı bulunamadı.")
except Exception as e:
    print(f"Hata: {e}")

conn.close()
