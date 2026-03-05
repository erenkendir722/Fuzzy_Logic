"""
Ana program dosyası
Top-çubuk sistemi simülasyonunu başlatır
"""

from ball_beam_system import BallBeamSystem
from fuzzy_controllers import SezgiselBulanikKontrolor, OtomatikBulanikKontrolor
from visualization import BallBeamVisualization

class KontrolorYonetici:
    """Kontrolör yönetimi için sınıf"""
    
    def __init__(self):
        self.tip = 'sezgisel'  # 'sezgisel' veya 'otomatik'
        self.sezgisel_kontrolor = SezgiselBulanikKontrolor()
        self.otomatik_kontrolor = OtomatikBulanikKontrolor()
    
    def kontrolor_func_getter(self):
        """Mevcut kontrolör tipine göre kontrolör fonksiyonunu döndürür"""
        if self.tip == 'sezgisel':
            return lambda k, h: self.sezgisel_kontrolor.hesapla(k, h)
        else:
            return lambda k, h: self.otomatik_kontrolor.hesapla(k, h)
    
    def kontrolor_tipi_getter(self):
        """Kontrolör tipini döndürür"""
        return self.tip
    
    def kontrolor_degistir(self):
        """Kontrolör tipini değiştirir"""
        if self.tip == 'sezgisel':
            self.tip = 'otomatik'
        else:
            self.tip = 'sezgisel'

# Ana program
if __name__ == "__main__":
    # Kontrolör yöneticisi oluştur
    kontrolor_yonetici = KontrolorYonetici()
    
    # Sistem oluştur
    system = BallBeamSystem()
    
    # Görselleştirme oluştur
    viz = BallBeamVisualization(
        system,
        kontrolor_yonetici.kontrolor_func_getter,
        kontrolor_yonetici.kontrolor_tipi_getter
    )
    
    # Kontrolör değiştirme butonunu güncelle
    def kontrolor_degistir_handler(event):
        print(f"Kontrolör değiştiriliyor: {kontrolor_yonetici.tip} -> ", end="")
        kontrolor_yonetici.kontrolor_degistir()
        print(kontrolor_yonetici.tip)
        # Buton metnini güncelle
        tip = kontrolor_yonetici.kontrolor_tipi_getter()
        if tip == 'sezgisel':
            viz.btn_kontrolor.label.set_text("Kontrolör: Sezgisel")
        else:
            viz.btn_kontrolor.label.set_text("Kontrolör: Otomatik")
    
    # Mevcut handler'ı kaldır ve yenisini ekle
    viz.btn_kontrolor.on_clicked(kontrolor_degistir_handler)
    
    # Simülasyonu başlat
    viz.baslat()

