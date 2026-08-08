import requests

print("--- HTTP POST BACKEND DOĞRULAMA TESTİ ---")
url = "http://localhost:5090/export"
data = {
    "report_id": "11001",
    "start_date": "2026-06-01",
    "end_date": "2026-06-30"
}

try:
    response = requests.post(url, data=data, timeout=10)
    print(f"Yanıt Durum Kodu (Status): {response.status_code}")
    print(f"Yanıt Mimetype: {response.headers.get('Content-Type')}")
    print(f"Content-Disposition: {response.headers.get('Content-Disposition')}")
    
    if response.status_code == 200:
        print("✅ BAŞARILI: Sunucu dosyayı başarıyla üretti ve gönderdi!")
        # Dosya boyutunu kontrol edelim
        print(f"Dosya Boyutu: {len(response.content)} bayt")
        if len(response.content) > 1000:
            print("✅ BAŞARILI: Dosya içeriği dolu!")
        else:
            print("❌ HATA: Dosya içeriği boş veya çok küçük!")
    else:
        print(f"❌ HATA: Sunucu hata döndürdü. Yanıt metni:\n{response.text[:500]}")

except Exception as e:
    print(f"❌ BAĞLANTI HATASI: Sunucuya erişilemedi: {e}")
