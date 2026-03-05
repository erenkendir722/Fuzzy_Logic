"""
Fiziksel parametreler ve sistem konfigürasyonu
"""

# Fiziksel parametreler
YERCEKIMI = 9.81            # Yerçekimi ivmesi (m/s^2)
DT = 0.02                   # Zaman adımı (s)
TOP_YARICAP = 0.05          # Top yarıçapı (m)
CUBUK_YARIM_UZUNLUK = 1.0   # Çubuğun yarı uzunluğu (m)

# Sistem sınırları
KONUM_MIN = -1.0
KONUM_MAX = 1.0
HIZ_MIN = -2.0
HIZ_MAX = 2.0
ACI_MIN = -0.5
ACI_MAX = 0.5

# Aktüatör parametreleri
ZAMAN_SABITI = 0.1          # Motor zaman sabiti

# Gürültü parametreleri
OLCUM_GURULTUSU_STD_KONUM = 0.03
OLCUM_GURULTUSU_STD_HIZ = 0.1
FIZIKSEL_GURULTU_AMPLITUD = 0.01  # Daha küçük amplitüd (daha az titreşim)
FIZIKSEL_GURULTU_FREKANS = 0.01   # Daha yüksek frekans (daha hızlı titreşim)
FIZIKSEL_GURULTU_STD = 0.005      # Daha küçük rastgele gürültü

# Darbe parametreleri
DARBE_BUYUKLUGU = 0.2  # Radyan cinsinden (yaklaşık 11 derece)

# Performans kayıt parametreleri
MAX_KAYIT_UZUNLUGU = 1000   # Maksimum kayıt uzunluğu

# Başlangıç koşulları
BASLANGIC_KONUM = 0.2
BASLANGIC_HIZ = 0.0
BASLANGIC_ACI = 0.0

