import sys
sys.path.append("/home/society/Masaüstü/short/sedna_rapor")
from app import get_db

print("--- STORED PROCEDURE ANALİZ BETİĞİ ---")
conn = get_db()
if not conn:
    print("Veritabanına bağlanılamadı!")
    exit(1)

cursor = conn.cursor()

procedures = [
    "0101001_GeneralForecastAnalysis_OR",
    "0101003_RoomTypeForecastAnalysis_OR"
]

for sp in procedures:
    print(f"\n======================================")
    print(f"Saklı Yordam: dbo.{sp}")
    print(f"======================================")
    
    # 1. Parametre Listesini Çekelim
    try:
        sql_params = """
        SELECT 
            parameter_name = name,
            type = type_name(user_type_id),
            max_length,
            is_output
        FROM sys.parameters
        WHERE object_id = OBJECT_ID(?)
        ORDER BY parameter_id
        """
        cursor.execute(sql_params, (f"dbo.{sp}",))
        params = cursor.fetchall()
        print(f"Toplam Parametre Sayısı: {len(params)}")
        for p in params:
            print(f"  {p.parameter_name} ({p.type}, max_len: {p.max_length})")
    except Exception as e:
        print(f"Parametreler okunamadı: {e}")
        
    # 2. Tanım Metninin İlk Bölümünü Çekelim (Parametre varsayılan değerleri ve filtreler için)
    try:
        sql_def = "SELECT OBJECT_DEFINITION(OBJECT_ID(?))"
        cursor.execute(sql_def, (f"dbo.{sp}",))
        row = cursor.fetchone()
        if row and row[0]:
            definition = row[0]
            print("\nTanımlama Metni Başlangıcı (İlk 1500 karakter):")
            print(definition[:1500])
        else:
            print("\nTanımlama metni bulunamadı veya yetki yetersiz.")
    except Exception as e:
        print(f"Tanım okunamadı: {e}")

conn.close()
