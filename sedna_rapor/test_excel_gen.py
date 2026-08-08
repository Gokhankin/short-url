import sys
import datetime
import pandas as pd
import openpyxl

sys.path.append("/home/society/Masaüstü/short/sedna_rapor")
from app import get_db, style_excel_sheet

print("--- EXCEL MOTORU VE BAĞLANTI DOĞRULAMA TESTİ ---")

# 1. Veritabanına Bağlanalım
print("\n1. Adım: Sedna SQL Server veritabanına bağlanılıyor...")
conn = get_db()
if not conn:
    print("  ❌ HATA: SQL Server'a bağlanılamadı. Şifre veya bağlantı hatası!")
    exit(1)
print("  ✅ BAŞARILI: Sedna SQL Server bağlantısı kuruldu.")

try:
    cursor = conn.cursor()
    
    # 2. Test amaçlı General Forecast Prosedürünü çağıralım (3 günlük kısa bir aralık)
    start_date = datetime.datetime(2026, 6, 1)
    end_date = datetime.datetime(2026, 6, 3)
    
    print(f"\n2. Adım: Stored Procedure çalıştırılıyor ({start_date.strftime('%Y-%m-%d')} - {end_date.strftime('%Y-%m-%d')})...")
    query = "EXEC dbo.[0101001_GeneralForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, 0, 1, 0, 0, ''"
    
    cursor.execute(query, (start_date, end_date))
    columns = [col[0] for col in cursor.description]
    rows = cursor.fetchall()
    
    print(f"  ✅ BAŞARILI: {len(rows)} satır veri çekildi.")
    
    # 3. Pandas DataFrame oluşturalım
    df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
    
    # 4. Excel dosyasını oluşturalım ve openpyxl ile şıklaştıralım
    output_path = "/home/society/.gemini/antigravity/brain/5c9f932f-347a-4839-ba96-cdd37d0fc84b/scratch/test_report.xlsx"
    print(f"\n3. Adım: Excel dosyası oluşturuluyor ve biçimlendiriliyor -> {output_path}")
    
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name="General Forecast", index=False)
        workbook = writer.book
        worksheet = workbook["General Forecast"]
        # Biçimlendirme motorunu tetikleyelim
        style_excel_sheet(worksheet)
        
    print("  ✅ BAŞARILI: Excel test dosyası oluşturuldu ve kurumsal tasarımla (renkler, fontlar, sütun genişlikleri) biçimlendirildi!")
    conn.close()
    
except Exception as e:
    print(f"  ❌ HATA: İşlem sırasında hata meydana geldi: {e}")
    if 'conn' in locals() and conn:
        conn.close()
    exit(1)
